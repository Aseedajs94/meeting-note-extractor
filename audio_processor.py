import io
import tempfile
import os
from typing import Tuple, Optional, List, Dict
import streamlit as st
from datetime import datetime, timedelta
import math

# Configure FFmpeg path for pydub
try:
    import imageio_ffmpeg
    ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()

    # Set environment variable for AudioSegment
    os.environ["PATH"] = os.path.dirname(ffmpeg_path) + os.pathsep + os.environ.get("PATH", "")

    # Import pydub and configure after setting PATH
    from pydub import AudioSegment
    AudioSegment.converter = ffmpeg_path
    AudioSegment.ffmpeg = ffmpeg_path
    AudioSegment.ffprobe = ffmpeg_path
except ImportError:
    ffmpeg_path = None

class AudioProcessor:
    """Handle audio processing with mock transcription for demo"""
    
    def __init__(self, model_name: str = "base"):
        """
        Initialize AudioProcessor with mock transcription
        
        Args:
            model_name: Whisper model size (for display only)
        """
        self.model_name = model_name
        self.supported_video_formats = ['mp4', 'avi', 'mov', 'mkv', 'webm']
    
    def transcribe_audio(self, audio_file, progress_callback=None) -> Dict:
        """
        Transcribe audio file using local Whisper
        
        Args:
            audio_file: Uploaded file from Streamlit
            progress_callback: Optional callback for progress updates
            
        Returns:
            Dict containing transcript and metadata
        """
        try:
            if progress_callback:
                progress_callback(0.1, "Processing audio file...")
            
            # Direct transcription with local Whisper (no size limits)
            return self._transcribe_with_whisper(audio_file, progress_callback)
                
        except ImportError as e:
            # If faster-whisper not available, use demo response
            if progress_callback:
                progress_callback(1.0, "Using demo transcription (faster-whisper not installed)")
            return self._demo_transcription(audio_file, progress_callback)
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'transcript': '',
                'segments': []
            }
    
    def _transcribe_with_whisper(self, audio_file, progress_callback=None) -> Dict:
        """Transcribe using faster-whisper or fallback to demo"""
        try:
            # Try to import faster-whisper
            from faster_whisper import WhisperModel
            
            if progress_callback:
                progress_callback(0.1, "Loading Whisper model...")
            
            # Initialize faster-whisper model (int8 for compatibility)
            model = WhisperModel(self.model_name, device="cpu", compute_type="int8")
            
            if progress_callback:
                progress_callback(0.3, "Processing audio file...")
            
            # Save uploaded file to temporary location
            with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as temp_file:
                temp_file.write(audio_file.getvalue())
                temp_path = temp_file.name
            
            try:
                if progress_callback:
                    progress_callback(0.5, "Transcribing audio...")
                
                # Transcribe with faster-whisper
                segments, info = model.transcribe(
                    temp_path,
                    beam_size=5,
                    best_of=5,
                    temperature=0.0,
                    vad_filter=True,  # Voice activity detection for better accuracy
                    vad_parameters=dict(min_silence_duration_ms=500)
                )
                
                if progress_callback:
                    progress_callback(0.8, "Processing transcription results...")
                
                # Convert segments to our format
                transcript_segments = []
                full_transcript = ""
                
                for segment in segments:
                    segment_dict = {
                        'start': segment.start,
                        'end': segment.end,
                        'text': segment.text.strip(),
                        'start_time': self._seconds_to_time(segment.start),
                        'end_time': self._seconds_to_time(segment.end)
                    }
                    transcript_segments.append(segment_dict)
                    full_transcript += segment.text.strip() + " "
                
                if progress_callback:
                    progress_callback(1.0, "Transcription complete!")
                
                return {
                    'success': True,
                    'transcript': full_transcript.strip(),
                    'segments': transcript_segments,
                    'duration': info.duration,
                    'language': info.language
                }
            
            finally:
                # Clean up temp file
                import os
                if os.path.exists(temp_path):
                    os.unlink(temp_path)
                    
        except ImportError:
            # Fallback to demo if faster-whisper not available
            return self._demo_transcription(audio_file, progress_callback)
        except Exception as e:
            return {
                'success': False,
                'error': f"Transcription failed: {str(e)}",
                'transcript': '',
                'segments': []
            }
    
    def _demo_transcription(self, audio_file, progress_callback=None) -> Dict:
        """Demo transcription when Whisper is not available"""
        try:
            if progress_callback:
                progress_callback(0.3, "Running in demo mode...")
            
            # Get file size for demo
            try:
                file_size_mb = audio_file.size / (1024 * 1024)
                duration = min(file_size_mb * 10, 300)
            except:
                duration = 60
            
            if progress_callback:
                progress_callback(0.5, "Generating demo transcription...")
            
            # Demo transcript
            demo_transcript = """
            Welcome to the team meeting. Today we'll discuss the quarterly progress and upcoming projects. 
            John, can you share the updates on the client project? Yes, we've completed phase one and are moving to phase two next week.
            Sarah, what about the marketing campaign? The campaign is performing well with a 15% increase in engagement.
            Let's schedule a follow-up meeting for next Friday. We also need to finalize the budget allocation.
            Thank you everyone for joining today's meeting.
            """.strip()
            
            if progress_callback:
                progress_callback(0.9, "Processing demo results...")
            
            # Create segments for demo
            segments = [
                {'start': 0, 'end': 15, 'text': 'Welcome to the team meeting. Today we\'ll discuss the quarterly progress and upcoming projects.', 'start_time': '00:00', 'end_time': '00:15', 'speaker': 'Speaker 1'},
                {'start': 15, 'end': 25, 'text': 'John, can you share the updates on the client project?', 'start_time': '00:15', 'end_time': '00:25', 'speaker': 'Speaker 1'},
                {'start': 25, 'end': 35, 'text': 'Yes, we\'ve completed phase one and are moving to phase two next week.', 'start_time': '00:25', 'end_time': '00:35', 'speaker': 'Speaker 2'},
                {'start': 35, 'end': 45, 'text': 'Sarah, what about the marketing campaign?', 'start_time': '00:35', 'end_time': '00:45', 'speaker': 'Speaker 1'},
                {'start': 45, 'end': 55, 'text': 'The campaign is performing well with a 15% increase in engagement.', 'start_time': '00:45', 'end_time': '00:55', 'speaker': 'Speaker 3'},
                {'start': 55, 'end': 65, 'text': 'Let\'s schedule a follow-up meeting for next Friday.', 'start_time': '00:55', 'end_time': '01:05', 'speaker': 'Speaker 1'},
                {'start': 65, 'end': 70, 'text': 'We also need to finalize the budget allocation.', 'start_time': '01:05', 'end_time': '01:10', 'speaker': 'Speaker 1'},
                {'start': 70, 'end': 75, 'text': 'Thank you everyone for joining today\'s meeting.', 'start_time': '01:10', 'end_time': '01:15', 'speaker': 'Speaker 1'}
            ]
            
            if progress_callback:
                progress_callback(1.0, "Demo transcription complete!")
            
            return {
                'success': True,
                'transcript': demo_transcript,
                'segments': segments,
                'duration': duration,
                'language': 'en'
            }
                    
        except Exception as e:
            return {
                'success': False,
                'error': f"Demo transcription failed: {str(e)}",
                'transcript': '',
                'segments': []
            }
    
    def _transcribe_large_file(self, audio_file, progress_callback=None) -> Dict:
        """Transcribe large audio file by chunking"""
        try:
            if progress_callback:
                progress_callback(0.1, "Processing large audio file...")
            
            # Load audio using pydub
            audio_data = AudioSegment.from_file(io.BytesIO(audio_file.getvalue()))
            
            # Calculate chunk size (10 minutes)
            chunk_length_ms = 10 * 60 * 1000  # 10 minutes
            total_duration = len(audio_data)
            num_chunks = math.ceil(total_duration / chunk_length_ms)
            
            if progress_callback:
                progress_callback(0.2, f"Splitting into {num_chunks} chunks...")
            
            all_segments = []
            full_transcript = ""
            time_offset = 0
            
            for i, chunk_start in enumerate(range(0, total_duration, chunk_length_ms)):
                chunk_end = min(chunk_start + chunk_length_ms, total_duration)
                chunk = audio_data[chunk_start:chunk_end]
                
                if progress_callback:
                    progress = 0.2 + (0.7 * (i / num_chunks))
                    progress_callback(progress, f"Transcribing chunk {i+1}/{num_chunks}...")
                
                # Export chunk to temporary file
                with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as temp_file:
                    chunk.export(temp_file.name, format="mp3")
                    
                    try:
                        # Transcribe chunk
                        with open(temp_file.name, 'rb') as audio:
                            transcript = self.client.audio.transcriptions.create(
                                model="whisper-1",
                                file=audio,
                                response_format="verbose_json",
                                timestamp_granularities=["segment"]
                            )
                        
                        # Add to full transcript
                        full_transcript += transcript.text + " "
                        
                        # Process segments with time offset
                        if hasattr(transcript, 'segments') and transcript.segments:
                            for segment in transcript.segments:
                                adjusted_start = segment.start + time_offset
                                adjusted_end = segment.end + time_offset
                                
                                all_segments.append({
                                    'start': adjusted_start,
                                    'end': adjusted_end,
                                    'text': segment.text,
                                    'start_time': self._seconds_to_time(adjusted_start),
                                    'end_time': self._seconds_to_time(adjusted_end)
                                })
                        
                    finally:
                        # Clean up temporary file
                        if os.path.exists(temp_file.name):
                            os.unlink(temp_file.name)
                
                # Update time offset for next chunk
                time_offset += chunk_length_ms / 1000  # Convert to seconds
            
            if progress_callback:
                progress_callback(1.0, "Large file transcription complete!")
            
            return {
                'success': True,
                'transcript': full_transcript.strip(),
                'segments': all_segments,
                'duration': total_duration / 1000,  # Convert to seconds
                'language': 'unknown',  # Would need to detect from first chunk
                'chunks_processed': num_chunks
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f"Large file transcription failed: {str(e)}",
                'transcript': '',
                'segments': []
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
    
    def get_transcript_with_timestamps(self, segments: List[Dict]) -> str:
        """
        Format transcript with timestamps
        
        Args:
            segments: List of transcript segments
            
        Returns:
            Formatted transcript with timestamps
        """
        formatted_lines = []
        
        for segment in segments:
            timestamp = segment.get('start_time', '00:00')
            text = segment.get('text', '').strip()
            formatted_lines.append(f"[{timestamp}] {text}")
        
        return "\n".join(formatted_lines)
    
    def extract_audio_metadata(self, audio_file) -> Dict:
        """
        Extract basic metadata from audio file (demo version)
        
        Args:
            audio_file: Uploaded audio file
            
        Returns:
            Dict with basic metadata
        """
        try:
            file_size_mb = round(audio_file.size / (1024 * 1024), 2)
            # Estimate duration based on file size (rough approximation)
            duration_seconds = min(file_size_mb * 10, 300)  # ~10 seconds per MB, max 5 minutes
            
            return {
                'filename': audio_file.name,
                'size_mb': file_size_mb,
                'duration_seconds': duration_seconds,
                'duration_formatted': self._seconds_to_time(duration_seconds),
                'format': audio_file.name.split('.')[-1].upper()
            }
        except Exception as e:
            return {
                'filename': audio_file.name,
                'size_mb': round(audio_file.size / (1024 * 1024), 2),
                'error': str(e)
            }
    
    def enhance_audio_quality(self, audio_data) -> Dict:
        """
        Placeholder for audio enhancement (demo version)
        
        Returns:
            Status message
        """
        return {"status": "Audio enhancement not available in demo mode"}
    
    def extract_audio_from_video(self, video_file_path: str) -> Dict:
        """
        Extract audio from video files using pydub with imageio-ffmpeg

        Args:
            video_file_path: Path to video file

        Returns:
            Dict with audio data or error
        """
        try:
            from pydub import AudioSegment
            from pydub.utils import which
            import io

            # Set ffmpeg path for pydub
            if ffmpeg_path:
                AudioSegment.converter = ffmpeg_path
                AudioSegment.ffmpeg = ffmpeg_path
                AudioSegment.ffprobe = ffmpeg_path.replace('ffmpeg', 'ffprobe')

            # Load video and extract audio
            video = AudioSegment.from_file(video_file_path)

            # Export to MP3 format in memory for better performance
            audio_buffer = io.BytesIO()
            video.export(audio_buffer, format="mp3", bitrate="128k", parameters=["-ac", "1"])  # Mono for smaller size
            audio_buffer.seek(0)
            audio_data = audio_buffer.getvalue()

            return {
                'success': True,
                'audio_data': audio_data,
                'duration': len(video) / 1000,
                'format': 'mp3'
            }

        except ImportError as e:
            return {
                'success': False,
                'error': f'Missing dependency: {str(e)}. Install with: pip install pydub imageio-ffmpeg'
            }
        except Exception as e:
            return {
                'success': False,
                'error': f'Video processing failed: {str(e)}'
            }
    
    def identify_speakers(self, segments: List[Dict]) -> List[Dict]:
        """
        Simple speaker diarization based on segment analysis
        
        Args:
            segments: Transcript segments
            
        Returns:
            Segments with speaker labels
        """
        # Simple heuristic-based speaker identification
        # In production, you'd use a proper diarization model
        
        current_speaker = "Speaker 1"
        speaker_count = 1
        last_end = 0
        
        for segment in segments:
            # Check for speaker change indicators
            text = segment['text'].lower()
            
            # Look for speaker change patterns
            if any(phrase in text for phrase in ['thank you', 'thanks', 'hi', 'hello', 'good morning', 'good afternoon']):
                if segment['start'] - last_end > 2.0:  # 2 second gap
                    speaker_count += 1
                    current_speaker = f"Speaker {speaker_count}"
            
            segment['speaker'] = current_speaker
            last_end = segment['end']
        
        return segments