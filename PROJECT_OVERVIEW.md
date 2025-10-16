# Meeting Notes Extractor - Technical Overview

## System Architecture

### High-Level Flow
```
User Upload (Audio/Video) → File Processing → Transcription → AI Analysis → Export Results
```

---

## Application Flow

### 1. UI Layer (Streamlit)
**File:** `app.py`

**Main Functions:**
- `main()` - Application entry point
- `render_input_options()` - File upload interface
- `process_files()` - Handles uploaded files
- `display_results()` - Shows analysis results
- `render_export_options()` - Generates downloadable files

**Flow:**
1. User uploads audio/video files
2. Files validated and sent to backend
3. Progress displayed during processing
4. Results shown in tabs (Transcript, Summary, Actions, Export)

---

### 2. Backend Service Layer
**File:** `backend_service.py`

**Class:** `MeetingBackendService`

**Key Methods:**
- `extract_audio_from_video()` - Converts video to audio
- `process_single_file()` - Orchestrates processing pipeline
- `process_multiple_files()` - Batch processing
- `create_file_from_data()` - Helper for file handling

**Flow:**
1. Receives file from UI
2. If video → Extract audio
3. Pass audio to AudioProcessor
4. Pass transcript to MeetingAnalyzer
5. Return results to UI

---

### 3. Audio Processing Layer
**File:** `audio_processor.py`

**Class:** `AudioProcessor`

**Key Methods:**
- `transcribe_audio()` - Converts speech to text
- `extract_audio_from_video()` - Video audio extraction
- `_transcribe_with_whisper()` - Whisper model integration

**Flow:**
1. Receives audio file
2. Loads Whisper model (base/small/medium)
3. Transcribes audio → segments with timestamps
4. Returns transcript + metadata

---

### 4. AI Analysis Layer
**File:** `meeting_analyzer.py`

**Class:** `MeetingAnalyzer`

**Key Methods:**
- `analyze_meeting()` - Main analysis orchestrator
- `extract_summary()` - Generates meeting summary
- `extract_action_items()` - Identifies tasks with priorities
- `extract_participants()` - Identifies speakers

**Flow:**
1. Receives transcript text
2. Sends to TinyLlama model via Ollama API
3. Extracts structured information:
   - Discussion summary
   - Key decisions
   - Action items (task, assignee, priority, due date)
   - Participants
4. Returns structured analysis

---

### 5. Export Layer
**File:** `export_manager.py`

**Class:** `ExportManager`

**Key Methods:**
- `export_to_word()` - Generates .docx
- `export_to_excel()` - Generates .xlsx
- `export_to_markdown()` - Generates .md
- `export_to_json()` - Generates .json

**Flow:**
1. Receives analysis results
2. Formats data for target format
3. Generates downloadable file
4. Returns file path

---

## AI Models Used

### 1. TinyLlama (1.1B parameters)
- **Purpose:** Meeting analysis & summarization
- **Model:** `tinyllama:latest`
- **Platform:** Ollama (local inference)
- **Tasks:**
  - Generate summaries
  - Extract action items
  - Identify key decisions
  - Extract participants

### 2. Whisper (OpenAI)
- **Purpose:** Speech-to-text transcription
- **Model:** `base` (default, configurable to small/medium)
- **Platform:** faster-whisper (local)
- **Tasks:**
  - Audio transcription
  - Timestamp generation
  - Language detection

---

## Key Packages & Dependencies

### Core Framework
- **Streamlit** - Web UI framework

### AI/ML
- **faster-whisper** - Local speech recognition
- **langchain** - LLM orchestration framework
- **ollama** - Local LLM inference server

### Video/Audio Processing
- **moviepy** - Video processing
- **imageio-ffmpeg** - FFmpeg binaries
- **pydub** - Audio manipulation (backup)

### Document Processing
- **python-docx** - Word document generation
- **openpyxl** - Excel spreadsheet generation
- **markdown** - Markdown formatting

### Utilities
- **python-dotenv** - Configuration management
- **tempfile** - Temporary file handling

---

## Processing Pipeline

### Complete Flow Diagram

```
┌─────────────────┐
│  User Uploads   │
│  Audio/Video    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ app.py          │ ← Streamlit UI
│ process_files() │
└────────┬────────┘
         │
         ▼
┌──────────────────────┐
│ backend_service.py   │
│ MeetingBackendService│
└────────┬─────────────┘
         │
         ├─────────────────────┐
         │                     │
         ▼                     ▼
┌────────────────┐    ┌──────────────────┐
│ Video File?    │    │ Audio File       │
│ moviepy        │    │ Direct Process   │
│ Extract Audio  │    └─────────┬────────┘
└────────┬───────┘              │
         │                      │
         └──────────┬───────────┘
                    │
                    ▼
         ┌──────────────────┐
         │ audio_processor.py│
         │ AudioProcessor    │
         │ transcribe_audio()│
         └─────────┬─────────┘
                   │
                   ▼
         ┌──────────────────┐
         │ Whisper Model    │
         │ (faster-whisper) │
         └─────────┬─────────┘
                   │
                   ▼ Transcript
         ┌──────────────────────┐
         │ meeting_analyzer.py  │
         │ MeetingAnalyzer      │
         │ analyze_meeting()    │
         └─────────┬───────────┘
                   │
                   ▼
         ┌──────────────────┐
         │ TinyLlama Model  │
         │ (via Ollama)     │
         └─────────┬─────────┘
                   │
                   ▼ Analysis
         ┌──────────────────┐
         │ app.py           │
         │ display_results()│
         └─────────┬─────────┘
                   │
                   ▼
    ┌──────────────────────────┐
    │ User Views Results:      │
    │ - Full Transcript        │
    │ - Discussion Summary     │
    │ - Action Items           │
    │ - Export Options         │
    └──────────────────────────┘
```

---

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

## Configuration

**File:** `config.py`

**Key Settings:**
- Ollama Model: `tinyllama:latest`
- Whisper Model: `base` (configurable: base/small/medium)
- Ollama URL: `http://localhost:11434`
- Temperature: `0.0` (deterministic)
- Max Tokens: `500`

---

## Performance Characteristics

- **TinyLlama:** ~1.1GB RAM, fast inference
- **Whisper Base:** ~150MB RAM, real-time transcription
- **Local Processing:** No API keys, completely offline
- **Video Support:** Automatic audio extraction via moviepy
- **Batch Processing:** Multiple files in parallel

---

## Key Features

1. **Audio & Video Support** - MP3, WAV, MP4, AVI, MOV, WebM
2. **Automatic Transcription** - Speech-to-text with timestamps
3. **AI Analysis** - Summary, action items, key decisions
4. **Multiple Export Formats** - Word, Excel, Markdown, JSON
5. **Batch Processing** - Handle multiple files at once
6. **Local & Private** - All processing on local machine

---

## System Requirements

- Python 3.13
- 4GB RAM minimum
- Ollama installed and running
- Windows/Linux/Mac compatible

---

*Generated for Meeting Notes Extractor v1.0*
