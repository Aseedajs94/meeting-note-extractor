# Backend Service - Handles all processing logic separate from UI
import os
import io
import tempfile
import requests
from typing import Dict, List, Optional, Callable
from datetime import datetime

# Configure FFmpeg path BEFORE importing pydub
ffmpeg_path = None
try:
    import imageio_ffmpeg
    ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()
    ffmpeg_dir = os.path.dirname(ffmpeg_path)

    # Add to PATH before pydub imports
    os.environ["PATH"] = ffmpeg_dir + os.pathsep + os.environ.get("PATH", "")
    os.environ["IMAGEIO_FFMPEG_EXE"] = ffmpeg_path

    # Also try to monkey-patch pydub
    import pydub.utils as pydub_utils
    original_which = pydub_utils.which

    def custom_which(name):
        if 'ffmpeg' in name.lower() or 'ffprobe' in name.lower():
            return ffmpeg_path
        return original_which(name)

    pydub_utils.which = custom_which
except ImportError as e:
    print(f"Warning: Could not configure FFmpeg: {e}")
    pass

try:
    import yt_dlp
except ImportError:
    yt_dlp = None

try:
    from pydub import AudioSegment
    # Configure pydub to use imageio-ffmpeg for both ffmpeg and ffprobe
    if ffmpeg_path:
        AudioSegment.converter = ffmpeg_path
        AudioSegment.ffmpeg = ffmpeg_path
        AudioSegment.ffprobe = ffmpeg_path  # Use ffmpeg as ffprobe
except (ImportError, ModuleNotFoundError):
    AudioSegment = None

try:
    import pyaudio
    import wave
except ImportError:
    pyaudio = None
    wave = None
import threading
import time

from audio_processor import AudioProcessor
from meeting_analyzer import MeetingAnalyzer
from export_manager import ExportManager
from config import config

class MeetingBackendService:
    """
    Backend service that handles all meeting processing logic.
    Separated from UI for better architecture and testability.
    """
    
    def __init__(self):
        """Initialize the backend service with required components"""
        self.audio_processor = AudioProcessor(config.whisper_model)
        self.meeting_analyzer = MeetingAnalyzer(config.ollama_base_url)
        self.export_manager = ExportManager()
        
        # Recording state for live recording feature
        self.is_recording = False
        self.recorded_frames = []
        self.recording_thread = None
    
    # 1. URL DOWNLOAD SUPPORT
    def download_from_url(self, url: str, progress_callback: Optional[Callable] = None) -> Dict:
        """
        Download audio from YouTube, Zoom, or direct URLs
        
        Args:
            url: URL to download from (YouTube, direct audio link, etc.)
            progress_callback: Function to call with progress updates
            
        Returns:
            Dict with success status and audio data or error message
        """
        if not yt_dlp:
            return {
                'success': False,
                'error': 'yt-dlp not installed. Run: pip install yt-dlp'
            }
        
        try:
            if progress_callback:
                progress_callback(0.1, "Checking URL...")
            
            # Configure yt-dlp (no format spec = auto select)
            ydl_opts = {
                'outtmpl': '%(title)s.%(ext)s',
                'noplaylist': True,
                'quiet': True,
            }
            
            if progress_callback:
                progress_callback(0.2, "Starting download...")
            
            # Create temporary directory for download
            with tempfile.TemporaryDirectory() as temp_dir:
                ydl_opts['outtmpl'] = os.path.join(temp_dir, '%(title)s.%(ext)s')
                
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    # Extract info first
                    info = ydl.extract_info(url, download=False)
                    title = info.get('title', 'Downloaded Audio')
                    
                    if progress_callback:
                        progress_callback(0.4, f"Downloading: {title[:50]}...")
                    
                    # Download the audio
                    ydl.download([url])
                    
                    if progress_callback:
                        progress_callback(0.8, "Processing downloaded file...")
                    
                    # Find the downloaded file (accept any audio format)
                    for file in os.listdir(temp_dir):
                        if file.endswith(('.mp3', '.m4a', '.webm', '.mp4', '.opus', '.ogg', '.wav', '.aac')):
                            file_path = os.path.join(temp_dir, file)
                            
                            # Read file into memory
                            with open(file_path, 'rb') as f:
                                audio_data = f.read()

                            # Get actual format from file extension
                            actual_format = file.split('.')[-1]

                            if progress_callback:
                                progress_callback(1.0, "Download complete!")

                            return {
                                'success': True,
                                'audio_data': audio_data,
                                'title': title,
                                'format': actual_format
                            }
            
            return {
                'success': False,
                'error': 'No audio file found after download'
            }
            
        except FileNotFoundError:
            return {
                'success': False,
                'error': 'FFmpeg not found. Install FFmpeg to download YouTube videos. Download from: https://ffmpeg.org/download.html'
            }
        except Exception as e:
            error_msg = str(e)
            if 'ffmpeg' in error_msg.lower() or 'avconv' in error_msg.lower():
                return {
                    'success': False,
                    'error': 'FFmpeg not found. Install FFmpeg to download YouTube videos.'
                }
            return {
                'success': False,
                'error': f"Download failed: {error_msg}"
            }
    
    # 2. VIDEO FILE PROCESSING
    def extract_audio_from_video(self, video_file_path: str, progress_callback: Optional[Callable] = None) -> Dict:
        """
        Extract audio from video files (MP4, AVI, MOV, etc.) using moviepy

        Args:
            video_file_path: Path to video file
            progress_callback: Function to call with progress updates

        Returns:
            Dict with success status and audio data or error message
        """
        try:
            from moviepy.video.io.VideoFileClip import VideoFileClip

            if progress_callback:
                progress_callback(0.1, "Loading video file...")

            # Load video using moviepy (uses imageio-ffmpeg)
            video = VideoFileClip(video_file_path)

            if progress_callback:
                progress_callback(0.4, "Extracting audio...")

            # Extract audio
            audio = video.audio

            if not audio:
                video.close()
                return {
                    'success': False,
                    'error': 'No audio track found in video'
                }

            if progress_callback:
                progress_callback(0.6, "Converting to MP3...")

            # Write audio to temporary file then read into memory
            with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as temp_audio:
                temp_audio_path = temp_audio.name

            try:
                # Export audio as MP3
                audio.write_audiofile(
                    temp_audio_path,
                    codec='libmp3lame',
                    bitrate='128k',
                    verbose=False,
                    logger=None
                )

                # Read into memory
                with open(temp_audio_path, 'rb') as f:
                    audio_data = f.read()

                duration = video.duration

            finally:
                # Cleanup
                video.close()
                if os.path.exists(temp_audio_path):
                    os.unlink(temp_audio_path)

            if progress_callback:
                progress_callback(1.0, "Audio extraction complete!")

            return {
                'success': True,
                'audio_data': audio_data,
                'duration': duration,
                'format': 'mp3'
            }

        except ImportError:
            return {
                'success': False,
                'error': 'moviepy not installed. Install with: pip install moviepy'
            }
        except Exception as e:
            return {
                'success': False,
                'error': f"Video processing failed: {str(e)}"
            }
    
    # 3. BATCH PROCESSING
    def process_multiple_files(self, file_list: List, progress_callback: Optional[Callable] = None) -> List[Dict]:
        """
        Process multiple audio files at once
        
        Args:
            file_list: List of file objects or paths
            progress_callback: Function to call with progress updates
            
        Returns:
            List of processing results for each file
        """
        results = []
        total_files = len(file_list)
        
        for i, file_item in enumerate(file_list):
            try:
                if progress_callback:
                    progress_callback(
                        i / total_files, 
                        f"Processing file {i+1}/{total_files}: {getattr(file_item, 'name', 'Unknown')}"
                    )
                
                # Process individual file
                result = self.process_single_file(file_item)
                result['file_index'] = i
                result['file_name'] = getattr(file_item, 'name', f'File_{i+1}')
                results.append(result)
                
            except Exception as e:
                results.append({
                    'success': False,
                    'error': str(e),
                    'file_index': i,
                    'file_name': getattr(file_item, 'name', f'File_{i+1}')
                })
        
        if progress_callback:
            progress_callback(1.0, f"Batch processing complete! Processed {total_files} files.")
        
        return results
    
    def process_single_file(self, file_item) -> Dict:
        """Process a single file and return results"""
        try:
            # Transcribe audio
            transcript_result = self.audio_processor.transcribe_audio(file_item)
            
            if not transcript_result.get('success'):
                return {
                    'success': False,
                    'error': f"Transcription failed: {transcript_result.get('error')}"
                }
            
            # Analyze meeting
            analysis_result = self.meeting_analyzer.analyze_meeting(
                transcript_result['transcript']
            )
            
            return {
                'success': True,
                'transcript': transcript_result,
                'analysis': analysis_result,
                'processed_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    # 4. LIVE RECORDING
    def start_recording(self, progress_callback: Optional[Callable] = None) -> Dict:
        if not pyaudio:
            return {
                'success': False,
                'error': 'pyaudio not installed for live recording'
            }
        """
        Start recording audio directly from microphone
        
        Args:
            progress_callback: Function to call with recording updates
            
        Returns:
            Dict with success status or error message
        """
        try:
            if self.is_recording:
                return {
                    'success': False,
                    'error': 'Recording already in progress'
                }
            
            # Audio recording parameters
            self.chunk = 1024
            self.format = pyaudio.paInt16
            self.channels = 1
            self.rate = 44100
            
            # Initialize PyAudio
            self.audio = pyaudio.PyAudio()
            
            # Open audio stream
            self.stream = self.audio.open(
                format=self.format,
                channels=self.channels,
                rate=self.rate,
                input=True,
                frames_per_buffer=self.chunk
            )
            
            self.is_recording = True
            self.recorded_frames = []
            self.recording_start_time = time.time()
            
            # Start recording in separate thread
            self.recording_thread = threading.Thread(target=self._record_audio, args=(progress_callback,))
            self.recording_thread.start()
            
            return {
                'success': True,
                'message': 'Recording started'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f"Failed to start recording: {str(e)}"
            }
    
    def _record_audio(self, progress_callback: Optional[Callable] = None):
        """Internal method to handle audio recording"""
        while self.is_recording:
            try:
                data = self.stream.read(self.chunk)
                self.recorded_frames.append(data)
                
                # Update progress every second
                if progress_callback and len(self.recorded_frames) % (self.rate // self.chunk) == 0:
                    duration = time.time() - self.recording_start_time
                    progress_callback(0.5, f"Recording... {int(duration)}s")
                    
            except Exception as e:
                print(f"Recording error: {e}")
                break
    
    def stop_recording(self) -> Dict:
        """
        Stop recording and return audio data
        
        Returns:
            Dict with success status and audio data or error message
        """
        try:
            if not self.is_recording:
                return {
                    'success': False,
                    'error': 'No recording in progress'
                }
            
            # Stop recording
            self.is_recording = False
            
            # Wait for recording thread to finish
            if self.recording_thread:
                self.recording_thread.join()
            
            # Close audio stream
            self.stream.stop_stream()
            self.stream.close()
            self.audio.terminate()
            
            # Convert recorded frames to audio file
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_file:
                wf = wave.open(temp_file.name, 'wb')
                wf.setnchannels(self.channels)
                wf.setsampwidth(self.audio.get_sample_size(self.format))
                wf.setframerate(self.rate)
                wf.writeframes(b''.join(self.recorded_frames))
                wf.close()
                
                # Read the file back into memory
                with open(temp_file.name, 'rb') as f:
                    audio_data = f.read()
                
                # Clean up temp file
                os.unlink(temp_file.name)
            
            recording_duration = time.time() - self.recording_start_time
            
            return {
                'success': True,
                'audio_data': audio_data,
                'duration': recording_duration,
                'format': 'wav',
                'message': f'Recording complete: {int(recording_duration)}s'
            }
            
        except Exception as e:
            self.is_recording = False  # Ensure recording is stopped
            return {
                'success': False,
                'error': f"Failed to stop recording: {str(e)}"
            }
    
    # 5. AUDIO CHUNKING (Enhanced version)
    def process_large_file(self, audio_file, max_chunk_size_mb: int = 20, progress_callback: Optional[Callable] = None) -> Dict:
        """
        Process large audio files by splitting into chunks
        
        Args:
            audio_file: Audio file object
            max_chunk_size_mb: Maximum size per chunk in MB
            progress_callback: Function to call with progress updates
            
        Returns:
            Dict with combined results from all chunks
        """
        try:
            if progress_callback:
                progress_callback(0.1, "Analyzing file size...")
            
            # Check if file needs chunking
            file_size_mb = audio_file.size / (1024 * 1024)
            
            if file_size_mb <= max_chunk_size_mb:
                # File is small enough, process normally
                return self.audio_processor.transcribe_audio(audio_file, progress_callback)
            
            if progress_callback:
                progress_callback(0.2, f"Large file detected ({file_size_mb:.1f}MB). Splitting into chunks...")
            
            # Load audio file
            audio_data = AudioSegment.from_file(io.BytesIO(audio_file.getvalue()))
            
            # Calculate chunk duration based on file size
            total_duration_ms = len(audio_data)
            num_chunks = int(file_size_mb / max_chunk_size_mb) + 1
            chunk_duration_ms = total_duration_ms // num_chunks
            
            if progress_callback:
                progress_callback(0.3, f"Processing {num_chunks} chunks...")
            
            # Process each chunk
            all_segments = []
            full_transcript = ""
            time_offset = 0
            
            for i in range(num_chunks):
                start_ms = i * chunk_duration_ms
                end_ms = min((i + 1) * chunk_duration_ms, total_duration_ms)
                
                # Extract chunk
                chunk = audio_data[start_ms:end_ms]
                
                # Convert chunk to file-like object
                chunk_buffer = io.BytesIO()
                chunk.export(chunk_buffer, format="mp3")
                chunk_buffer.seek(0)
                chunk_buffer.name = f"chunk_{i}.mp3"
                chunk_buffer.size = len(chunk_buffer.getvalue())
                
                if progress_callback:
                    chunk_progress = 0.3 + (0.6 * i / num_chunks)
                    progress_callback(chunk_progress, f"Processing chunk {i+1}/{num_chunks}...")
                
                # Transcribe chunk
                chunk_result = self.audio_processor.transcribe_audio(chunk_buffer)
                
                if chunk_result.get('success'):
                    full_transcript += chunk_result['transcript'] + " "
                    
                    # Adjust segment timestamps
                    if chunk_result.get('segments'):
                        for segment in chunk_result['segments']:
                            segment['start'] += time_offset
                            segment['end'] += time_offset
                            # Update time strings
                            segment['start_time'] = self._seconds_to_time(segment['start'])
                            segment['end_time'] = self._seconds_to_time(segment['end'])
                            all_segments.append(segment)
                
                # Update time offset for next chunk
                time_offset += chunk_duration_ms / 1000
            
            if progress_callback:
                progress_callback(1.0, "Chunk processing complete!")
            
            return {
                'success': True,
                'transcript': full_transcript.strip(),
                'segments': all_segments,
                'duration': total_duration_ms / 1000,
                'chunks_processed': num_chunks,
                'language': 'en'  # Would need to detect from first chunk
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f"Large file processing failed: {str(e)}"
            }
    
    def _seconds_to_time(self, seconds: float) -> str:
        """Convert seconds to HH:MM:SS format"""
        total_seconds = int(seconds)
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        seconds = total_seconds % 60
        
        if hours > 0:
            return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
        else:
            return f"{minutes:02d}:{seconds:02d}"
    
    # UTILITY METHODS
    def get_status(self) -> Dict:
        """Get current service status"""
        return {
            'recording': self.is_recording,
            'recording_duration': time.time() - self.recording_start_time if self.is_recording else 0,
            'ollama_status': self._check_ollama_status(),
            'whisper_model': config.whisper_model
        }
    
    def _check_ollama_status(self) -> bool:
        """Check if Ollama is running"""
        try:
            response = requests.get(f"{config.ollama_base_url}/api/tags", timeout=2)
            return response.status_code == 200
        except:
            return False
    
    def create_file_from_data(self, audio_data: bytes, filename: str = None) -> object:
        """Create a file-like object from audio data for processing"""
        file_obj = io.BytesIO(audio_data)
        file_obj.name = filename or f"audio_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp3"
        file_obj.size = len(audio_data)
        return file_obj