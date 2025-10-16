# Meeting Notes Extractor - Complete Code Documentation

## Table of Contents
1. [Architecture Overview](#architecture-overview)
2. [UI Layer (app.py) - Complete Code Explanation](#ui-layer-apppy---complete-code-explanation)
3. [Backend Service (backend_service.py) - Complete Code Explanation](#backend-service-backend_servicepy---complete-code-explanation)
4. [Audio Processor (audio_processor.py) - Complete Code Explanation](#audio-processor-audio_processorpy---complete-code-explanation)
5. [Meeting Analyzer (meeting_analyzer.py) - Complete Code Explanation](#meeting-analyzer-meeting_analyzerpy---complete-code-explanation)
6. [Export Manager (export_manager.py) - Complete Code Explanation](#export-manager-export_managerpy---complete-code-explanation)
7. [Configuration (config.py) - Complete Code Explanation](#configuration-configpy---complete-code-explanation)
8. [Data Flow & Component Interaction](#data-flow--component-interaction)
9. [Performance Optimizations](#performance-optimizations)
10. [Error Handling Strategy](#error-handling-strategy)

---

## Architecture Overview

### System Design Pattern
```
┌─────────────────────────────────────────────────────────────────┐
│                           UI LAYER                              │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │                 app.py                                  │    │
│  │  - Streamlit interface                                  │    │
│  │  - User input handling                                  │    │
│  │  - Progress display                                     │    │
│  │  - Results visualization                                │    │
│  └─────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────┘
                               │
                              │ API Calls
                               │
┌─────────────────────────────────────────────────────────────────┐
│                       BACKEND LAYER                             │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │              backend_service.py                         │    │
│  │  - Orchestrates all processing                          │    │
│  │  - Manages different input sources                      │    │
│  │  - Handles batch operations                             │    │
│  └─────────────────────────────────────────────────────────┘    │
│                               │                                 │
│       ┌───────────────────────┼───────────────────────┐         │
│       │                       │                       │         │
│  ┌────▼────┐           ┌──────▼──────┐       ┌───────▼──────┐   │
│  │audio_   │           │meeting_     │       │export_       │   │
│  │processor│           │analyzer     │       │manager       │   │
│  │.py      │           │.py          │       │.py           │   │
│  └─────────┘           └─────────────┘       └──────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

### Key Design Principles
1. **Separation of Concerns** - UI and business logic completely separated
2. **Single Responsibility** - Each module has one clear purpose
3. **Loose Coupling** - Components interact through well-defined interfaces
4. **High Cohesion** - Related functionality grouped together

---

## UI Layer (app.py) - Complete Code Explanation

### Main Application Structure

```python
def main():
    """Main application with focused features"""
    # Page configuration
    st.set_page_config(
        page_title="Meeting Notes Extractor",
        page_icon="📝",
        layout="wide"
    )
    
    # Initialize backend service
    if 'backend' not in st.session_state:
        st.session_state.backend = MeetingBackendService()
    
    # Initialize session state
    init_session_state()
    
    # Header
    st.title("📝 Meeting Notes Extractor")
    st.markdown("**Extract Discussion Summary, Transcript & Action Plans from Audio/Video**")
    
    # Sidebar with settings
    render_sidebar()
    
    # Main interface
    if not st.session_state.processing_complete:
        render_input_options()
    else:
        display_results()
```

**Explanation:**
- **Page Configuration**: Sets up Streamlit page with wide layout for better UX
- **Backend Initialization**: Creates single instance of backend service in session state
- **State Management**: Initializes all UI state variables
- **Conditional Rendering**: Shows input interface or results based on processing state

### Session State Management

```python
def init_session_state():
    """Initialize session state variables"""
    defaults = {
        'processing_complete': False,      # Flag for processing status
        'analysis_result': None,           # Stores AI analysis results
        'transcript_result': None,         # Stores transcription results
        'source_info': None               # Stores metadata about input source
    }
    
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value
```

**Explanation:**
- **Persistent State**: Uses Streamlit's session state to maintain data across reruns
- **Default Values**: Initializes all necessary variables with appropriate defaults
- **Conditional Initialization**: Only sets values if they don't already exist

### Sidebar Interface

```python
def render_sidebar():
    """Sidebar with essential settings"""
    with st.sidebar:
        st.header("⚙️ Settings")
        
        # AI Status Check
        backend_status = st.session_state.backend.get_status()
        if backend_status['ollama_status']:
            st.success("✅ AI Ready")
        else:
            st.warning("⚠️ AI Offline - Demo Mode")
        
        # Performance Settings
        st.subheader("🚀 Performance")
        quality = st.selectbox(
            "Processing Speed",
            ["⚡ Fast", "⚖️ Balanced", "🎯 Accurate"],
            index=1,
            help="Fast = Quick processing | Accurate = Best quality"
        )
        
        # Map user-friendly names to technical model names
        model_map = {
            "⚡ Fast": "base",
            "⚖️ Balanced": "small", 
            "🎯 Accurate": "medium"
        }
        config.whisper_model = model_map[quality]
```

**Explanation:**
- **Status Display**: Shows real-time AI service availability
- **User-Friendly Options**: Maps technical model names to understandable choices
- **Dynamic Configuration**: Updates model selection based on user preference
- **Performance Guidance**: Helps users choose appropriate speed/quality trade-off

### Input Interface - Three Column Layout

```python
def render_input_options():
    """Main input interface with 3 core options"""
    st.subheader("📤 Choose Input Method")
    
    # Three columns for input methods
    col1, col2, col3 = st.columns(3)
    
    with col1:
        # File Upload Column
        st.markdown("### 📁 Upload Files")
        uploaded_files = st.file_uploader(
            "Choose files",
            type=['mp3', 'wav', 'm4a', 'mp4', 'avi', 'mov', 'webm'],
            accept_multiple_files=True,
            help="Supports multiple audio/video formats"
        )
        
    with col2:
        # YouTube URL Column
        st.markdown("### 🔗 YouTube URL")
        youtube_url = st.text_input(
            "YouTube URL",
            placeholder="https://youtube.com/watch?v=...",
            help="Paste YouTube video URL here"
        )
        
    with col3:
        # Live Recording Column
        st.markdown("### 🎤 Live Recording")
        # Recording interface logic...
```

**Explanation:**
- **Three-Column Layout**: Organizes input methods visually
- **Multiple Input Types**: Supports files, URLs, and live recording
- **Format Validation**: Restricts file types to supported formats
- **User Guidance**: Provides helpful placeholders and tooltips

### File Processing Logic

```python
def process_files(uploaded_files):
    """Process uploaded audio/video files"""
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    try:
        total_files = len(uploaded_files)
        
        if total_files == 1:
            # Single file processing
            file = uploaded_files[0]
            st.session_state.source_info = {"type": "file", "name": file.name}
            
            # Check if video or audio
            if file.name.lower().endswith(('.mp4', '.avi', '.mov', '.webm')):
                # Video processing pathway
                status_text.text("📹 Extracting audio from video...")
                # ... video processing logic
            else:
                # Audio processing pathway
                audio_file = file
                status_text.text("🎵 Processing audio file...")
            
            # Call backend service
            result = st.session_state.backend.process_single_file(audio_file)
            
            if result['success']:
                # Store results in session state
                st.session_state.transcript_result = result['transcript']
                st.session_state.analysis_result = result['analysis']
                st.session_state.processing_complete = True
                st.rerun()  # Refresh to show results
        
        else:
            # Batch processing for multiple files
            # ... batch processing logic
```

**Explanation:**
- **Progress Tracking**: Real-time progress bar and status updates
- **File Type Detection**: Automatically detects audio vs video files
- **Source Tracking**: Records metadata about input source for later use
- **Error Handling**: Try-catch blocks for robust error management
- **State Updates**: Properly updates session state and triggers UI refresh

### Results Display System

```python
def display_results():
    """Display analysis results with focus on core features"""
    
    # Check for batch vs single results
    if hasattr(st.session_state, 'batch_results') and st.session_state.batch_results:
        display_batch_results()
        return
    
    # Single result display
    analysis = st.session_state.analysis_result
    transcript = st.session_state.transcript_result
    source_info = st.session_state.source_info
    
    # Header with source information
    st.success("✅ Analysis Complete!")
    if source_info:
        if source_info['type'] == 'file':
            st.info(f"📁 Source: {source_info['name']}")
        elif source_info['type'] == 'youtube':
            st.info(f"🔗 Source: YouTube Video")
        elif source_info['type'] == 'recording':
            st.info(f"🎤 Source: Live Recording")
    
    # Core Features in Tabs
    tab1, tab2, tab3, tab4 = st.tabs([
        "📋 Discussion Summary", 
        "📝 Full Transcript", 
        "✅ Action Plan", 
        "📥 Export"
    ])
    
    with tab1:
        render_discussion_summary(analysis)
    with tab2:
        render_full_transcript(transcript)
    with tab3:
        render_action_plan(analysis)
    with tab4:
        render_export_options(analysis, transcript)
```

**Explanation:**
- **Conditional Display**: Different views for single vs batch results
- **Source Context**: Shows user where the data came from
- **Tabbed Interface**: Organizes results into logical sections
- **Modular Rendering**: Each tab handled by separate function for maintainability

---

## Backend Service (backend_service.py) - Complete Code Explanation

### Service Architecture

```python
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
```

**Explanation:**
- **Component Orchestration**: Manages all processing components
- **State Management**: Maintains recording state across operations
- **Threading Support**: Handles live recording in separate thread
- **Dependency Injection**: Uses configuration for component initialization

### URL Download Implementation

```python
def download_from_url(self, url: str, progress_callback: Optional[Callable] = None) -> Dict:
    """
    Download audio from YouTube, Zoom, or direct URLs
    
    Args:
        url: URL to download from (YouTube, direct audio link, etc.)
        progress_callback: Function to call with progress updates
        
    Returns:
        Dict with success status and audio data or error message
    """
    try:
        if progress_callback:
            progress_callback(0.1, "Checking URL...")
        
        # Configure yt-dlp options for optimal performance
        ydl_opts = {
            'format': 'bestaudio/best',           # Get best audio quality
            'outtmpl': '%(title)s.%(ext)s',      # Output filename template
            'noplaylist': True,                   # Download single video only
            'extractaudio': True,                 # Extract audio from video
            'audioformat': 'mp3',                # Convert to MP3
            'audioquality': '192K',              # Set quality
        }
        
        # Create temporary directory for download
        with tempfile.TemporaryDirectory() as temp_dir:
            ydl_opts['outtmpl'] = os.path.join(temp_dir, '%(title)s.%(ext)s')
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                # Extract video information first
                info = ydl.extract_info(url, download=False)
                title = info.get('title', 'Downloaded Audio')
                
                if progress_callback:
                    progress_callback(0.4, f"Downloading: {title[:50]}...")
                
                # Download the audio
                ydl.download([url])
                
                # Find and read downloaded file
                for file in os.listdir(temp_dir):
                    if file.endswith(('.mp3', '.m4a', '.webm', '.mp4')):
                        file_path = os.path.join(temp_dir, file)
                        
                        with open(file_path, 'rb') as f:
                            audio_data = f.read()
                        
                        return {
                            'success': True,
                            'audio_data': audio_data,
                            'title': title,
                            'format': 'mp3'
                        }
        
        return {'success': False, 'error': 'No audio file found after download'}
        
    except Exception as e:
        return {'success': False, 'error': f"Download failed: {str(e)}"}
```

**Explanation:**
- **yt-dlp Integration**: Uses robust YouTube downloader library
- **Progress Callbacks**: Reports download progress to UI
- **Temporary Storage**: Uses temp directory for security and cleanup
- **Format Standardization**: Converts everything to MP3 for consistency
- **Error Handling**: Comprehensive error catching and reporting
- **Memory Efficiency**: Reads file into memory and cleans up immediately

### Video Processing Implementation

```python
def extract_audio_from_video(self, video_file_path: str, progress_callback: Optional[Callable] = None) -> Dict:
    """
    Extract audio from video files (MP4, AVI, MOV, etc.)
    
    Args:
        video_file_path: Path to video file
        progress_callback: Function to call with progress updates
        
    Returns:
        Dict with success status and audio data or error message
    """
    try:
        if progress_callback:
            progress_callback(0.1, "Loading video file...")
        
        # Load video file using pydub (which uses ffmpeg internally)
        video = AudioSegment.from_file(video_file_path)
        
        if progress_callback:
            progress_callback(0.5, "Extracting audio...")
        
        # Export to MP3 format in memory for efficiency
        audio_buffer = io.BytesIO()
        video.export(audio_buffer, format="mp3", bitrate="192k")
        audio_data = audio_buffer.getvalue()
        
        if progress_callback:
            progress_callback(1.0, "Audio extraction complete!")
        
        return {
            'success': True,
            'audio_data': audio_data,
            'duration': len(video) / 1000,  # Duration in seconds
            'format': 'mp3'
        }
        
    except Exception as e:
        return {
            'success': False,
            'error': f"Video processing failed: {str(e)}"
        }
```

**Explanation:**
- **pydub Integration**: Uses pydub library for audio extraction
- **Format Flexibility**: Handles multiple video formats through ffmpeg
- **Memory Processing**: Processes audio in memory without temp files
- **Quality Control**: Sets consistent bitrate for audio quality
- **Duration Calculation**: Extracts timing information for metadata

### Batch Processing Implementation

```python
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
            # Add error result for failed files
            results.append({
                'success': False,
                'error': str(e),
                'file_index': i,
                'file_name': getattr(file_item, 'name', f'File_{i+1}')
            })
    
    if progress_callback:
        progress_callback(1.0, f"Batch processing complete! Processed {total_files} files.")
    
    return results
```

**Explanation:**
- **Sequential Processing**: Processes files one by one with progress tracking
- **Error Isolation**: Failed files don't stop batch processing
- **Result Aggregation**: Collects all results with metadata
- **Progress Reporting**: Updates UI with current file being processed
- **Fallback Naming**: Handles files without names gracefully

### Live Recording Implementation

```python
def start_recording(self, progress_callback: Optional[Callable] = None) -> Dict:
    """
    Start recording audio directly from microphone
    """
    try:
        if self.is_recording:
            return {'success': False, 'error': 'Recording already in progress'}
        
        # Audio recording parameters
        self.chunk = 1024          # Audio chunk size
        self.format = pyaudio.paInt16  # 16-bit audio
        self.channels = 1          # Mono recording
        self.rate = 44100          # Sample rate
        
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
        
        # Start recording
        self.is_recording = True
        self.recorded_frames = []
        self.recording_start_time = time.time()
        
        # Start recording in separate thread
        self.recording_thread = threading.Thread(
            target=self._record_audio, 
            args=(progress_callback,)
        )
        self.recording_thread.start()
        
        return {'success': True, 'message': 'Recording started'}
        
    except Exception as e:
        return {'success': False, 'error': f"Failed to start recording: {str(e)}"}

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
```

**Explanation:**
- **PyAudio Integration**: Uses PyAudio for microphone access
- **Threading**: Records in separate thread to avoid blocking UI
- **Real-time Feedback**: Updates recording duration in real-time
- **Audio Parameters**: Uses standard parameters for quality/compatibility
- **Error Recovery**: Handles recording errors gracefully

### Audio Chunking for Large Files

```python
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
        # Check if chunking is needed
        file_size_mb = audio_file.size / (1024 * 1024)
        
        if file_size_mb <= max_chunk_size_mb:
            # File is small enough, process normally
            return self.audio_processor.transcribe_audio(audio_file, progress_callback)
        
        # Load audio for chunking
        audio_data = AudioSegment.from_file(io.BytesIO(audio_file.getvalue()))
        
        # Calculate chunk parameters
        total_duration_ms = len(audio_data)
        num_chunks = int(file_size_mb / max_chunk_size_mb) + 1
        chunk_duration_ms = total_duration_ms // num_chunks
        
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
            
            # Progress update
            if progress_callback:
                chunk_progress = 0.3 + (0.6 * i / num_chunks)
                progress_callback(chunk_progress, f"Processing chunk {i+1}/{num_chunks}...")
            
            # Transcribe chunk
            chunk_result = self.audio_processor.transcribe_audio(chunk_buffer)
            
            if chunk_result.get('success'):
                full_transcript += chunk_result['transcript'] + " "
                
                # Adjust segment timestamps for continuity
                if chunk_result.get('segments'):
                    for segment in chunk_result['segments']:
                        segment['start'] += time_offset
                        segment['end'] += time_offset
                        segment['start_time'] = self._seconds_to_time(segment['start'])
                        segment['end_time'] = self._seconds_to_time(segment['end'])
                        all_segments.append(segment)
            
            # Update time offset for next chunk
            time_offset += chunk_duration_ms / 1000
        
        return {
            'success': True,
            'transcript': full_transcript.strip(),
            'segments': all_segments,
            'duration': total_duration_ms / 1000,
            'chunks_processed': num_chunks,
            'language': 'en'
        }
        
    except Exception as e:
        return {'success': False, 'error': f"Large file processing failed: {str(e)}"}
```

**Explanation:**
- **Dynamic Chunking**: Calculates optimal chunk size based on file size
- **Timestamp Management**: Maintains continuous timestamps across chunks
- **Memory Efficiency**: Processes chunks without storing entire file
- **Progress Tracking**: Reports progress across multiple chunks
- **Metadata Preservation**: Maintains audio metadata throughout process

---

## Audio Processor (audio_processor.py) - Complete Code Explanation

### Core Transcription Engine

```python
def _transcribe_with_whisper(self, audio_file, progress_callback=None) -> Dict:
    """Transcribe using faster-whisper for improved performance"""
    try:
        import tempfile
        from faster_whisper import WhisperModel
        
        if progress_callback:
            progress_callback(0.1, "Loading Whisper model...")
        
        # Initialize faster-whisper model for better performance
        model = WhisperModel(
            self.model_name, 
            device="auto",           # Automatically choose GPU/CPU
            compute_type="float16"   # Use half precision for speed
        )
        
        # Save uploaded file to temporary location
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as temp_file:
            temp_file.write(audio_file.getvalue())
            temp_path = temp_file.name
        
        try:
            if progress_callback:
                progress_callback(0.5, "Transcribing audio...")
            
            # Transcribe with optimized parameters
            segments, info = model.transcribe(
                temp_path,
                beam_size=5,                    # Beam search for accuracy
                best_of=5,                      # Try 5 candidates
                temperature=0.0,                # Deterministic output
                vad_filter=True,                # Voice activity detection
                vad_parameters=dict(min_silence_duration_ms=500)  # Skip silence
            )
            
            # Process results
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
            
            return {
                'success': True,
                'transcript': full_transcript.strip(),
                'segments': transcript_segments,
                'duration': info.duration,
                'language': info.language
            }
        
        finally:
            # Clean up temp file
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
```

**Explanation:**
- **faster-whisper**: Uses optimized Whisper implementation for 4x speed improvement
- **Auto Device Selection**: Automatically uses GPU if available, falls back to CPU
- **Voice Activity Detection**: Skips silent parts for better accuracy and speed
- **Beam Search**: Uses beam search for more accurate transcription
- **Temporary File Handling**: Safely manages temporary files with cleanup
- **Graceful Degradation**: Falls back to demo mode if dependencies missing

### Performance Optimizations

```python
# Model Configuration for Performance
model = WhisperModel(
    self.model_name, 
    device="auto",           # GPU acceleration when available
    compute_type="float16"   # Half precision for 2x speed with minimal accuracy loss
)

# Transcription Parameters for Optimal Results
segments, info = model.transcribe(
    temp_path,
    beam_size=5,             # Balance between speed and accuracy
    best_of=5,               # Multiple candidates for better results
    temperature=0.0,         # Deterministic output (no randomness)
    vad_filter=True,         # Skip non-speech segments
    vad_parameters=dict(
        min_silence_duration_ms=500  # Minimum silence to skip
    )
)
```

**Explanation:**
- **GPU Acceleration**: Uses CUDA when available for much faster processing
- **Half Precision**: Reduces memory usage and increases speed
- **Voice Activity Detection**: Skips silence to focus on actual speech
- **Beam Search**: Uses multiple hypotheses for more accurate results
- **Temperature Control**: Removes randomness for consistent results

---

## Meeting Analyzer (meeting_analyzer.py) - Complete Code Explanation

### AI Analysis Engine

```python
class MeetingAnalyzer:
    """Analyze meeting transcripts using Ollama or OpenAI"""
    
    def __init__(self, ollama_url: str = None):
        """Initialize with AI service configuration"""
        self.ollama_url = ollama_url or config.ollama_base_url
        self.model = config.ollama_model
        self.max_tokens = config.max_tokens
        self.temperature = config.temperature
    
    def _call_ollama(self, prompt: str) -> str:
        """Make API call to Ollama with fallback to demo content"""
        try:
            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": self.temperature,
                        "num_ctx": 4096          # Context window size
                    }
                },
                timeout=120                      # 2 minute timeout
            )
            response.raise_for_status()
            return response.json()["response"]
        except Exception as e:
            # Fallback to demo content when AI not available
            return self._get_demo_response(prompt)
```

**Explanation:**
- **Flexible AI Backend**: Can use Ollama (local) or OpenAI (cloud)
- **Configuration Driven**: All parameters configurable through config
- **Timeout Handling**: Reasonable timeout to prevent hanging
- **Fallback Strategy**: Demo responses when AI unavailable
- **Context Window**: Manages large context for long meetings

### Structured Analysis Pipeline

```python
def analyze_meeting(self, transcript: str, progress_callback=None, template: str = None) -> MeetingAnalysis:
    """Comprehensive meeting analysis pipeline"""
    try:
        if progress_callback:
            progress_callback(0.1, "Starting meeting analysis...")
        
        analysis = MeetingAnalysis()
        
        # Step 1: Generate meeting summary
        if progress_callback:
            progress_callback(0.3, "Generating meeting summary...")
        
        summary_data = self._generate_summary(transcript)
        analysis.summary = summary_data.get('summary', '')
        analysis.key_decisions = summary_data.get('key_decisions', [])
        analysis.discussion_topics = summary_data.get('discussion_topics', [])
        analysis.next_steps = summary_data.get('next_steps', [])
        
        # Step 2: Extract action items
        if progress_callback:
            progress_callback(0.6, "Extracting action items...")
        
        analysis.action_items = self._extract_action_items(transcript)
        
        # Step 3: Identify participants
        if progress_callback:
            progress_callback(0.8, "Identifying participants...")
        
        analysis.participants = self._identify_participants(transcript)
        
        # Step 4: Add metadata
        analysis.meeting_metadata = {
            'processed_at': datetime.now().isoformat(),
            'transcript_length': len(transcript),
            'word_count': len(transcript.split()),
            'estimated_duration': self._estimate_duration(transcript)
        }
        
        if progress_callback:
            progress_callback(1.0, "Analysis complete!")
        
        return analysis
        
    except Exception as e:
        # Return partial analysis with error info
        analysis = MeetingAnalysis()
        analysis.meeting_metadata = {
            'error': str(e),
            'processed_at': datetime.now().isoformat()
        }
        return analysis
```

**Explanation:**
- **Multi-Step Pipeline**: Breaks analysis into logical steps
- **Progress Reporting**: Updates UI with current processing step
- **Structured Data**: Uses dataclasses for type-safe results
- **Metadata Generation**: Adds processing information and statistics
- **Error Resilience**: Returns partial results even if some steps fail

### Action Items Extraction

```python
def _extract_action_items(self, transcript: str) -> List[ActionItem]:
    """Extract structured action items from transcript"""
    try:
        prompt = f"""
        Extract action items from this meeting transcript. Return a JSON array with this structure:
        
        [
            {{
                "task": "Clear description of the task",
                "assignee": "Person responsible or 'TBD'",
                "due_date": "Deadline or 'TBD'",
                "priority": "High/Medium/Low",
                "context": "Brief context from meeting"
            }}
        ]
        
        If no action items exist, return an empty array: []
        
        Meeting Transcript:
        {transcript[:8000]}  # Limit to prevent token overflow
        """
        
        full_prompt = "You are an expert at extracting actionable tasks from meeting transcripts. Return valid JSON only.\n\n" + prompt
        content = self._call_ollama(full_prompt)
        
        # Extract JSON from response (handle markdown formatting)
        json_match = re.search(r'```(?:json)?\s*(\[.*\])\s*```', content, re.DOTALL)
        if json_match:
            content = json_match.group(1)
        
        action_data = json.loads(content)
        
        # Convert to ActionItem objects
        action_items = []
        for item in action_data:
            action_item = ActionItem(
                task=item.get('task', ''),
                assignee=item.get('assignee', 'TBD'),
                due_date=item.get('due_date', 'TBD'),
                priority=item.get('priority', 'Medium'),
                context=item.get('context', ''),
                timestamp=datetime.now().isoformat()
            )
            action_items.append(action_item)
        
        return action_items
        
    except Exception as e:
        # Return error as action item for visibility
        return [ActionItem(
            task=f"Error extracting action items: {str(e)}",
            assignee="System",
            priority="High",
            context="Processing Error"
        )]
```

**Explanation:**
- **Structured Prompting**: Uses JSON schema for consistent output format
- **Token Management**: Limits transcript length to fit in context window
- **JSON Extraction**: Handles both plain JSON and markdown-wrapped responses
- **Data Validation**: Converts raw JSON to typed ActionItem objects
- **Error Handling**: Returns system error as action item when extraction fails

---

## Export Manager (export_manager.py) - Complete Code Explanation

### Multi-Format Export System

```python
class ExportManager:
    """Handle exporting meeting analysis to various formats"""
    
    def __init__(self):
        """Initialize ExportManager and ensure directories exist"""
        config.ensure_directories()
    
    def export_to_word(self, analysis: MeetingAnalysis, meeting_title: str, filename: Optional[str] = None) -> str:
        """Export meeting analysis to Word document"""
        if not HAS_DOCX:
            # Fallback to text if python-docx not available
            return self._export_to_text(analysis, meeting_title, filename, "word")
        
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"meeting_notes_{timestamp}.docx"
        
        filepath = os.path.join(config.notes_directory, filename)
        
        # Create Word document with professional formatting
        doc = Document()
        
        # Title with center alignment
        title_para = doc.add_heading(meeting_title, 0)
        title_para.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
        
        # Date stamp
        date_para = doc.add_paragraph(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        date_para.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
        
        doc.add_paragraph()  # Spacing
        
        # Meeting Summary Section
        doc.add_heading('Meeting Summary', level=1)
        doc.add_paragraph(analysis.summary)
        
        # Key Decisions Section
        if analysis.key_decisions:
            doc.add_heading('Key Decisions', level=1)
            for decision in analysis.key_decisions:
                p = doc.add_paragraph(style='List Bullet')
                p.add_run(decision)
        
        # Action Items Table
        if analysis.action_items:
            doc.add_heading('Action Items', level=1)
            
            # Create structured table
            table = doc.add_table(rows=1, cols=4)
            table.style = 'Table Grid'
            
            # Header row
            hdr_cells = table.rows[0].cells
            hdr_cells[0].text = 'Task'
            hdr_cells[1].text = 'Assignee'
            hdr_cells[2].text = 'Due Date'
            hdr_cells[3].text = 'Priority'
            
            # Data rows
            for item in analysis.action_items:
                row_cells = table.add_row().cells
                row_cells[0].text = item.task
                row_cells[1].text = item.assignee
                row_cells[2].text = item.due_date
                row_cells[3].text = item.priority
        
        # Save document
        doc.save(filepath)
        return filepath
```

**Explanation:**
- **Professional Formatting**: Uses proper Word document structure
- **Conditional Features**: Only includes sections that have content
- **Table Structure**: Action items in organized table format
- **Graceful Degradation**: Falls back to text if Word libraries unavailable
- **Directory Management**: Ensures output directories exist

### Excel Export for Task Tracking

```python
def export_to_excel(self, analysis: MeetingAnalysis, meeting_title: str, filename: Optional[str] = None) -> str:
    """Export action items to Excel spreadsheet for task tracking"""
    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"action_items_{timestamp}.xlsx"
    
    filepath = os.path.join(config.tasks_directory, filename)
    
    # Create Excel writer for multiple sheets
    with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
        
        # Action Items sheet with task tracking columns
        if analysis.action_items:
            action_data = []
            for item in analysis.action_items:
                action_data.append({
                    'Task': item.task,
                    'Assignee': item.assignee,
                    'Due Date': item.due_date,
                    'Priority': item.priority,
                    'Status': 'Not Started',      # Default status for tracking
                    'Context': item.context,
                    'Notes': ''                   # Empty for user notes
                })
            
            df_actions = pd.DataFrame(action_data)
            df_actions.to_excel(writer, sheet_name='Action Items', index=False)
        
        # Meeting Summary sheet for reference
        summary_data = {
            'Meeting Title': [meeting_title],
            'Date': [datetime.now().strftime('%Y-%m-%d')],
            'Summary': [analysis.summary],
            'Participants': [", ".join(analysis.participants) if analysis.participants else ""],
            'Key Decisions': ["; ".join(analysis.key_decisions) if analysis.key_decisions else ""],
            'Discussion Topics': ["; ".join(analysis.discussion_topics) if analysis.discussion_topics else ""]
        }
        
        df_summary = pd.DataFrame(summary_data)
        df_summary.to_excel(writer, sheet_name='Meeting Summary', index=False)
    
    return filepath
```

**Explanation:**
- **Task Tracking Focus**: Designed for project management use
- **Multi-Sheet Structure**: Separate sheets for actions and summary
- **Status Tracking**: Includes status column for progress tracking
- **User Fields**: Empty notes column for user annotations
- **Data Formatting**: Properly structured for spreadsheet use

---

## Configuration (config.py) - Complete Code Explanation

### Centralized Configuration Management

```python
class Config:
    """Configuration manager for Meeting Notes Extractor"""
    
    def __init__(self):
        # Load environment variables
        load_dotenv()
        
        # Local AI Configuration
        self.ollama_base_url = "http://localhost:11434"
        self.use_local_whisper = True
        
        # Audio Processing Settings
        self.max_audio_size_mb = 25              # API limit for Whisper
        self.supported_audio_formats = [          # Supported input formats
            'mp3', 'wav', 'm4a', 'mp4', 'mpeg', 'mpga', 'webm'
        ]
        self.chunk_length_ms = 10 * 60 * 1000    # 10 minutes for chunking
        
        # Export Settings with organized directory structure
        self.export_directory = "exports"
        self.notes_directory = os.path.join(self.export_directory, "notes")
        self.tasks_directory = os.path.join(self.export_directory, "tasks")
        self.summaries_directory = os.path.join(self.export_directory, "summaries")
        
        # Whisper Model Configuration
        self.whisper_model = "base"               # Default model for speed/accuracy balance
        
        # Ollama/AI Settings
        self.ollama_model = "llama3.1:8b"       # Default local AI model
        self.max_tokens = 4000                   # Context window size
        self.temperature = 0.3                   # Creativity level (low for consistency)
```

**Explanation:**
- **Environment Integration**: Loads settings from .env file
- **Performance Tuning**: Configurable model sizes for speed/accuracy trade-off
- **Directory Organization**: Structured output directories
- **Format Support**: Comprehensive audio format support
- **AI Configuration**: Flexible AI backend configuration

### Meeting Templates System

```python
# Meeting Templates for specialized analysis
self.meeting_templates = {
    "General Meeting": {
        "description": "Standard meeting analysis",
        "custom_prompts": {},
        "tags": ["meeting", "general"]
    },
    "Project Standup": {
        "description": "Daily/weekly project standup",
        "custom_prompts": {
            "summary": "Focus on project progress, blockers, and next milestones",
            "action_items": "Extract specific tasks with clear assignees and deadlines"
        },
        "tags": ["standup", "project", "development"]
    },
    "Client Call": {
        "description": "Client meeting or sales call",
        "custom_prompts": {
            "summary": "Emphasize client requirements, feedback, and business decisions",
            "action_items": "Focus on client deliverables and follow-up actions"
        },
        "tags": ["client", "sales", "business"]
    }
}
```

**Explanation:**
- **Template Flexibility**: Different analysis approaches for different meeting types
- **Custom Prompts**: Specialized AI prompts for better results
- **Tagging System**: Categorization for organization
- **Extensible Design**: Easy to add new meeting types

---

## Data Flow & Component Interaction

### Processing Pipeline Flow

```
1. USER INPUT
   ├── File Upload → validate_audio_file()
   ├── YouTube URL → validate_url()
   └── Live Recording → start_recording()
   
2. BACKEND PROCESSING
   ├── Audio Processing
   │   ├── extract_audio_from_video() [if video]
   │   ├── download_from_url() [if URL]
   │   └── transcribe_audio()
   │
   ├── AI Analysis
   │   ├── _generate_summary()
   │   ├── _extract_action_items()
   │   └── _identify_participants()
   │
   └── Result Assembly
       └── MeetingAnalysis object
   
3. UI DISPLAY
   ├── Discussion Summary Tab
   ├── Full Transcript Tab
   ├── Action Plan Tab
   └── Export Options Tab
   
4. EXPORT PROCESSING
   ├── export_to_word()
   ├── export_to_excel()
   ├── export_to_markdown()
   └── export_to_json()
```

### State Management Flow

```python
# Session State Variables and Their Lifecycle
st.session_state = {
    'backend': MeetingBackendService(),    # Persistent backend instance
    'processing_complete': False,          # UI state flag
    'analysis_result': None,               # AI analysis results
    'transcript_result': None,             # Transcription results
    'source_info': {...},                 # Input source metadata
    'batch_results': []                    # Batch processing results
}

# State Transitions
IDLE → PROCESSING → COMPLETE → EXPORT → IDLE
  ↑                                         ↓
  └─────────── RESET SESSION ←──────────────┘
```

---

## Performance Optimizations

### Audio Processing Optimizations

1. **faster-whisper Integration**
   ```python
   # 4x faster than standard whisper
   model = WhisperModel(model_name, device="auto", compute_type="float16")
   ```

2. **GPU Acceleration**
   ```python
   # Automatically uses CUDA when available
   device="auto"  # GPU > CPU fallback
   ```

3. **Voice Activity Detection**
   ```python
   # Skip silence for faster processing
   vad_filter=True,
   vad_parameters=dict(min_silence_duration_ms=500)
   ```

### Memory Management

1. **Streaming Processing**
   ```python
   # Process audio in memory without temp files where possible
   audio_buffer = io.BytesIO()
   video.export(audio_buffer, format="mp3")
   ```

2. **Chunk Processing**
   ```python
   # Handle large files without loading entirely into memory
   for chunk in audio_chunks:
       process_chunk(chunk)
       cleanup_chunk(chunk)
   ```

3. **Cleanup Management**
   ```python
   # Automatic cleanup of temporary files
   try:
       process_file(temp_path)
   finally:
       if os.path.exists(temp_path):
           os.unlink(temp_path)
   ```

### UI Performance

1. **Lazy Loading**
   ```python
   # Initialize backend only when needed
   if 'backend' not in st.session_state:
       st.session_state.backend = MeetingBackendService()
   ```

2. **Progress Feedback**
   ```python
   # Real-time progress updates
   progress_bar.progress(current_progress)
   status_text.text(current_status)
   ```

3. **State Optimization**
   ```python
   # Minimal state resets
   only_reset_necessary_keys()
   ```

---

## Error Handling Strategy

### Layered Error Handling

1. **Component Level**
   ```python
   try:
       result = process_component()
   except SpecificError as e:
       return {'success': False, 'error': str(e)}
   ```

2. **Service Level**
   ```python
   def backend_operation():
       try:
           return component_operation()
       except Exception as e:
           log_error(e)
           return fallback_result()
   ```

3. **UI Level**
   ```python
   if result['success']:
       display_success(result)
   else:
       st.error(result['error'])
       show_recovery_options()
   ```

### Graceful Degradation

1. **AI Service Fallback**
   ```python
   try:
       return ollama_analysis(transcript)
   except ConnectionError:
       return demo_analysis(transcript)
   ```

2. **Library Fallback**
   ```python
   try:
       return faster_whisper_transcribe()
   except ImportError:
       return demo_transcription()
   ```

3. **Export Fallback**
   ```python
   try:
       return export_to_word()
   except ImportError:
       return export_to_text()
   ```

---

This comprehensive documentation covers every aspect of the codebase, from high-level architecture to low-level implementation details. Each component is explained with its purpose, implementation strategy, and integration with other parts of the system.