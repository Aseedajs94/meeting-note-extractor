# Meeting Notes Extractor - System Architecture

## Detailed System Architecture

```
╔══════════════════════════════════════════════════════════════════════════════╗
║                          MEETING NOTES EXTRACTOR                             ║
║                     Powered by TinyLlama + Whisper                           ║
╚══════════════════════════════════════════════════════════════════════════════╝

┌──────────────────────────────────────────────────────────────────────────────┐
│                            🎭 PRESENTATION LAYER                             │
├──────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                        Streamlit Web UI                             │   │
│  │                          (app.py)                                   │   │
│  │                                                                     │   │
│  │  📤 File Upload  │  📊 Progress Bar  │  📋 Results Display         │   │
│  │  ─────────────────────────────────────────────────────────────────  │   │
│  │  • render_input_options()    → Upload interface                    │   │
│  │  • process_files()           → File handling                       │   │
│  │  • display_results()         → Show analysis                       │   │
│  │  • render_export_options()   → Download files                      │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
└────────────────────────────────────┬─────────────────────────────────────────┘
                                     │
                    📁 Audio/Video Files (MP3, MP4, WAV, AVI, MOV, WebM)
                                     │
                                     ▼
┌──────────────────────────────────────────────────────────────────────────────┐
│                          🔧 SERVICE ORCHESTRATION LAYER                      │
├──────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                    MeetingBackendService                            │   │
│  │                    (backend_service.py)                             │   │
│  │                                                                     │   │
│  │  🎯 Orchestrates entire processing pipeline                        │   │
│  │  ─────────────────────────────────────────────────────────────────  │   │
│  │  • extract_audio_from_video()    → Video preprocessing            │   │
│  │  • process_single_file()         → Pipeline orchestrator          │   │
│  │  • process_multiple_files()      → Batch processing               │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
└─────────┬────────────────────────────────────────┬───────────────────────────┘
          │                                        │
    Video │                                        │ Audio
          ▼                                        ▼
┌─────────────────────────┐            ┌─────────────────────────┐
│   🎬 VIDEO PROCESSING   │            │   🎵 AUDIO PROCESSING   │
│     (moviepy)           │            │   (faster-whisper)      │
│                         │            │                         │
│  Extract audio track    │            │  Direct transcription   │
│  Convert to MP3         │            │  Generate timestamps    │
└──────────┬──────────────┘            └──────────┬──────────────┘
           │                                      │
           └──────────────┬───────────────────────┘
                          │
                          │ 🎧 Audio Stream (MP3)
                          │
                          ▼
┌──────────────────────────────────────────────────────────────────────────────┐
│                        🎤 SPEECH-TO-TEXT LAYER                               │
├──────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                      AudioProcessor                                 │   │
│  │                   (audio_processor.py)                              │   │
│  │                                                                     │   │
│  │  Converts speech to text with timestamps                           │   │
│  │  ─────────────────────────────────────────────────────────────────  │   │
│  │  • transcribe_audio()              → Main transcription            │   │
│  │  • _transcribe_with_whisper()      → Whisper integration          │   │
│  │  • get_transcript_with_timestamps()→ Format output                │   │
│  └───────────────────────────┬─────────────────────────────────────────┘   │
│                              │                                              │
│                              ▼                                              │
│  ┌──────────────────────────────────────────────────────────────────┐      │
│  │             🤖 Whisper Model (faster-whisper)                    │      │
│  │                                                                  │      │
│  │  Model: base (74MB) / small (244MB) / medium (769MB)           │      │
│  │  Engine: CTranslate2 (optimized inference)                     │      │
│  │  Compute: CPU, INT8 quantization                               │      │
│  │                                                                  │      │
│  │  Output: Transcript + Segments + Timestamps + Language         │      │
│  └──────────────────────────────────────────────────────────────────┘      │
│                                                                              │
└────────────────────────────────────┬─────────────────────────────────────────┘
                                     │
                          📝 Full Transcript
                          + Timestamps
                          + Metadata
                                     │
                                     ▼
┌──────────────────────────────────────────────────────────────────────────────┐
│                          🧠 AI ANALYSIS LAYER                                │
├──────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                     MeetingAnalyzer                                 │   │
│  │                  (meeting_analyzer.py)                              │   │
│  │                                                                     │   │
│  │  Extracts insights from transcript using AI                        │   │
│  │  ─────────────────────────────────────────────────────────────────  │   │
│  │  • analyze_meeting()        → Main orchestrator                   │   │
│  │  • extract_summary()        → Generate summary                    │   │
│  │  • extract_action_items()   → Identify tasks                     │   │
│  │  • extract_participants()   → Identify speakers                  │   │
│  └───────────────────────────┬─────────────────────────────────────────┘   │
│                              │                                              │
│                              ▼                                              │
│  ┌──────────────────────────────────────────────────────────────────┐      │
│  │           🦙 TinyLlama Model (via Ollama API)                   │      │
│  │                                                                  │      │
│  │  Model: tinyllama:latest (1.1B parameters, 637MB)              │      │
│  │  Server: Ollama (http://localhost:11434)                       │      │
│  │  Temperature: 0.0 (deterministic)                              │      │
│  │  Max Tokens: 500 (fast responses)                              │      │
│  │                                                                  │      │
│  │  Extracts:                                                       │      │
│  │    • Discussion Summary (2-3 paragraphs)                       │      │
│  │    • Key Decisions (bullet points)                             │      │
│  │    • Action Items (task, assignee, priority, due date)         │      │
│  │    • Next Steps (bullet points)                                │      │
│  │    • Participants (names & roles)                              │      │
│  └──────────────────────────────────────────────────────────────────┘      │
│                                                                              │
└────────────────────────────────────┬─────────────────────────────────────────┘
                                     │
                    📊 Structured Analysis Results
                                     │
                                     ▼
┌──────────────────────────────────────────────────────────────────────────────┐
│                         💾 EXPORT & STORAGE LAYER                            │
├──────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                      ExportManager                                  │   │
│  │                   (export_manager.py)                               │   │
│  │                                                                     │   │
│  │  Generates downloadable files in multiple formats                  │   │
│  │  ─────────────────────────────────────────────────────────────────  │   │
│  │  • export_to_word()       → 📄 DOCX (python-docx)                 │   │
│  │  • export_to_excel()      → 📊 XLSX (openpyxl)                    │   │
│  │  • export_to_markdown()   → 📝 MD (native)                        │   │
│  │  • export_to_json()       → 💾 JSON (native)                      │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
│                              Output Files                                    │
│                              ────────────                                    │
│           📄 Word      📊 Excel      📝 Markdown      💾 JSON               │
│         (Reports)   (Action Items)  (Dev-friendly)   (Data)                 │
│                                                                              │
└──────────────────────────────────────────────────────────────────────────────┘

╔══════════════════════════════════════════════════════════════════════════════╗
║                            📦 TECHNOLOGY STACK                               ║
╠══════════════════════════════════════════════════════════════════════════════╣
║                                                                              ║
║  🎭 Frontend:      Streamlit                                                ║
║  🎬 Video:         moviepy + imageio-ffmpeg                                 ║
║  🎤 Audio:         faster-whisper (CTranslate2)                             ║
║  🧠 AI/LLM:        TinyLlama (1.1B) via Ollama                              ║
║  🔗 Orchestration: LangChain                                                ║
║  📄 Documents:     python-docx, openpyxl, markdown                          ║
║  ⚙️  Configuration: python-dotenv                                            ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝

╔══════════════════════════════════════════════════════════════════════════════╗
║                            ⚡ PERFORMANCE METRICS                            ║
╠══════════════════════════════════════════════════════════════════════════════╣
║                                                                              ║
║  💾 Memory Usage:     ~1.5 GB total (TinyLlama: 1.1GB, Whisper: 150MB)     ║
║  ⚡ Processing Speed:  Real-time transcription, 2-3s analysis               ║
║  🔒 Privacy:          100% local processing, no external API calls          ║
║  📊 Batch Support:    Parallel processing of multiple files                 ║
║  🎯 Accuracy:         Whisper WER <5%, TinyLlama context-aware              ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
```

---

## Layer-by-Layer Breakdown

### 1. Presentation Layer (Streamlit UI)
**Purpose:** User interaction and visualization
**Components:**
- File upload interface
- Real-time progress indicators
- Tabbed results display (Transcript, Summary, Actions, Export)
- Multi-format export buttons

### 2. Service Orchestration Layer
**Purpose:** Coordinate all processing pipelines
**Components:**
- MeetingBackendService - Main orchestrator
- File type detection and routing
- Progress tracking and callback management
- Error handling and recovery

### 3. Media Processing (Split Path)
**Video Path:**
- moviepy VideoFileClip for video loading
- FFmpeg-based audio extraction
- MP3 conversion (128k bitrate, mono)

**Audio Path:**
- Direct audio file handling
- Format validation
- Pass-through to transcription

### 4. Speech-to-Text Layer
**Purpose:** Convert audio to text with timestamps
**Components:**
- AudioProcessor wrapper
- Whisper model integration (faster-whisper)
- Segment-level timestamping
- Language detection

### 5. AI Analysis Layer
**Purpose:** Extract structured insights from transcript
**Components:**
- MeetingAnalyzer orchestrator
- TinyLlama LLM via Ollama
- Prompt engineering for:
  - Summary extraction
  - Action item identification
  - Participant recognition
  - Key decision extraction

### 6. Export & Storage Layer
**Purpose:** Generate downloadable reports
**Components:**
- Multi-format export engine
- Document generators:
  - Word: Professional reports with formatting
  - Excel: Structured action items with tracking
  - Markdown: Developer-friendly documentation
  - JSON: Raw data for API integration

---

## Data Flow

```
User Upload → File Type Detection → Media Processing → Transcription → AI Analysis → Export
    (UI)         (Backend)          (moviepy/audio)    (Whisper)      (TinyLlama)   (Multi)
```

**Timing Breakdown:**
- Video extraction: 5-10s per minute of video
- Audio transcription: Real-time (1 min audio = ~1 min processing)
- AI analysis: 2-3 seconds
- Export generation: <1 second per format

---

## Key Design Decisions

### Why TinyLlama?
- **Size:** Only 1.1GB (vs 7B+ models at 4-7GB)
- **Speed:** 2-3 second responses (vs 10-30s for larger models)
- **Accuracy:** Sufficient for meeting analysis tasks
- **Local:** Runs entirely on CPU without GPU

### Why faster-whisper?
- **Performance:** 4x faster than original Whisper
- **Memory:** INT8 quantization reduces memory usage
- **Accuracy:** Same accuracy as OpenAI Whisper
- **Compatibility:** Works on CPU without GPU

### Why moviepy for video?
- **Simple API:** Easy video processing
- **FFmpeg integration:** Uses imageio-ffmpeg binaries
- **Cross-platform:** Works on Windows/Linux/Mac
- **Format support:** Handles all common video formats

---

## System Requirements

**Minimum:**
- Python 3.10+
- 4GB RAM
- 2GB disk space
- Ollama installed

**Recommended:**
- Python 3.13
- 8GB RAM
- 5GB disk space
- SSD for faster processing

---

## Scalability Considerations

**Current Capabilities:**
- Single file: < 1 minute total processing time
- Batch processing: Parallel file handling
- Memory efficient: Streams audio data

**Future Enhancements:**
- GPU acceleration for faster transcription
- Larger models (Llama 3B/7B) for better analysis
- Speaker diarization (identify individual speakers)
- Real-time streaming transcription

---

*Architecture designed for Meeting Notes Extractor v1.0*
