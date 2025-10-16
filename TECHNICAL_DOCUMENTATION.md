# Meeting Notes Extractor - Technical Documentation

## Table of Contents
1. [System Overview](#system-overview)
2. [Architecture Design](#architecture-design)
3. [Component Details](#component-details)
4. [Data Flow](#data-flow)
5. [API Reference](#api-reference)
6. [Database Schema](#database-schema)
7. [Configuration Guide](#configuration-guide)
8. [Deployment Guide](#deployment-guide)
9. [Development Guide](#development-guide)
10. [Troubleshooting](#troubleshooting)

---

## System Overview

### Purpose
The Meeting Notes Extractor is an AI-powered application that automatically converts meeting audio recordings into structured documentation, including summaries, action items, and key decisions.

### Technology Stack
- **Frontend**: Streamlit 1.29.0
- **Backend**: Python 3.8+
- **AI Models**: 
  - Ollama (local LLM) - llama3.1:8b
  - Whisper (transcription) - base/small/medium/large models
- **Database**: SQLite
- **Export Formats**: PDF, Word, Excel, Markdown, JSON

### Key Capabilities
- Audio transcription with speaker identification
- AI-powered meeting analysis
- Multi-format export functionality
- Meeting history and task tracking
- Template-based analysis customization

---

## Architecture Design

### System Architecture Diagram
```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│                 │     │                  │     │                 │
│  Streamlit UI   │────▶│  Core Processing │────▶│  Export Layer   │
│   (app.py)      │     │                  │     │ (export_manager)│
└─────────────────┘     └──────────────────┘     └─────────────────┘
                               │
                    ┌──────────┴──────────┐
                    │                     │
            ┌───────▼────────┐   ┌───────▼────────┐
            │                │   │                │
            │Audio Processor │   │Meeting Analyzer│
            │  (Whisper)     │   │   (Ollama)     │
            └────────────────┘   └────────────────┘
                    │                     │
                    └──────────┬──────────┘
                               │
                        ┌──────▼──────┐
                        │             │
                        │  Database   │
                        │   (SQLite)  │
                        └─────────────┘
```

### Module Dependencies
```python
app.py
├── audio_processor.py
├── meeting_analyzer.py
├── meeting_insights.py
├── export_manager.py
├── database_manager.py
└── config.py
```

---

## Component Details

### 1. Main Application (`app.py`)

**Purpose**: Web interface and orchestration layer

**Key Functions**:
```python
def main()
    # Initialize Streamlit app
    # Handle user interactions
    # Coordinate processing workflow

def process_meeting(uploaded_file)
    # Orchestrate audio processing
    # Trigger analysis
    # Handle results display

def display_results()
    # Show analysis results
    # Provide export options
    # Enable result editing
```

**State Management**:
- `processing_complete`: Processing status flag
- `analysis_result`: MeetingAnalysis object
- `transcript_result`: Transcription data
- `meeting_title`: Editable meeting title

### 2. Configuration Module (`config.py`)

**Purpose**: Centralized configuration management

**Key Components**:
```python
class Config:
    # AI Configuration
    ollama_base_url = "http://localhost:11434"
    ollama_model = "llama3.1:8b"
    whisper_model = "base"
    
    # Audio Settings
    max_audio_size_mb = 25
    supported_audio_formats = ['mp3', 'wav', 'm4a', ...]
    
    # Export Settings
    export_directory = "exports"
    
    # Meeting Templates
    meeting_templates = {
        "General Meeting": {...},
        "Project Standup": {...},
        "Client Call": {...}
    }
```

### 3. Audio Processor (`audio_processor.py`)

**Purpose**: Handle audio transcription and processing

**Core Methods**:
```python
class AudioProcessor:
    def transcribe_audio(audio_file, progress_callback)
        # Main transcription entry point
        # Returns: Dict with transcript and segments
    
    def _transcribe_with_whisper(audio_file, progress_callback)
        # Local Whisper transcription
        # Includes demo fallback
    
    def identify_speakers(segments)
        # Basic speaker diarization
        # Returns: Segments with speaker labels
    
    def extract_audio_metadata(audio_file)
        # Extract file information
        # Returns: Dict with metadata
```

### 4. Meeting Analyzer (`meeting_analyzer.py`)

**Purpose**: AI-powered meeting content analysis

**Data Classes**:
```python
@dataclass
class ActionItem:
    task: str
    assignee: str = "TBD"
    due_date: str = "TBD"
    priority: str = "Medium"
    context: str = ""
    timestamp: str = ""

@dataclass
class MeetingAnalysis:
    summary: str = ""
    key_decisions: List[str]
    discussion_topics: List[str]
    action_items: List[ActionItem]
    participants: List[str]
    next_steps: List[str]
    meeting_metadata: Dict
```

**Analysis Methods**:
```python
class MeetingAnalyzer:
    def analyze_meeting(transcript, progress_callback, template)
        # Complete meeting analysis pipeline
        # Returns: MeetingAnalysis object
    
    def _call_ollama(prompt)
        # Ollama API interaction
        # Includes fallback to demo content
    
    def _extract_action_items(transcript)
        # Extract structured action items
        # Returns: List[ActionItem]
```

### 5. Meeting Insights (`meeting_insights.py`)

**Purpose**: Advanced analytics and visualization

**Analytics Functions**:
```python
class MeetingInsights:
    def generate_insights_dashboard(analysis, transcript_result)
        # Generate comprehensive insights
        # Returns: Dict with metrics
    
    def _calculate_efficiency_score(analysis, transcript_result)
        # Meeting efficiency scoring
        # Returns: Score and components
    
    def _analyze_sentiment(transcript_result)
        # Basic sentiment analysis
        # Returns: Sentiment metrics
    
    def _analyze_word_frequency(transcript_result)
        # Word frequency analysis
        # Returns: Top words and counts
```

### 6. Export Manager (`export_manager.py`)

**Purpose**: Multi-format document generation

**Export Methods**:
```python
class ExportManager:
    def export_to_pdf(analysis, meeting_title, filename)
        # Generate PDF document
    
    def export_to_word(analysis, meeting_title, filename)
        # Generate Word document
    
    def export_to_excel(analysis, meeting_title, filename)
        # Generate Excel spreadsheet
    
    def export_to_markdown(analysis, meeting_title, filename)
        # Generate Markdown file
    
    def export_to_json(analysis, meeting_title, transcript, filename)
        # Generate JSON data file
```

### 7. Database Manager (`database_manager.py`)

**Purpose**: Data persistence and history tracking

**Database Operations**:
```python
class DatabaseManager:
    def init_database()
        # Initialize SQLite tables
    
    def save_meeting(title, analysis, transcript_result, insights)
        # Save complete meeting data
        # Returns: meeting_id
    
    def get_meeting_history(limit, offset)
        # Retrieve meeting list
        # Returns: List[Dict]
    
    def update_action_item_status(item_id, status)
        # Update task status
        # Returns: success boolean
```

---

## Data Flow

### Processing Pipeline

1. **Audio Input Stage**
   ```
   User Upload → Validation → Metadata Extraction
   ```

2. **Transcription Stage**
   ```
   Audio File → Whisper Model → Transcript with Segments
                     ↓
              Speaker Identification
   ```

3. **Analysis Stage**
   ```
   Transcript → Ollama/GPT → Structured Analysis
                    ↓
              Summary, Action Items, Decisions
   ```

4. **Export Stage**
   ```
   Analysis Results → Format Selection → Document Generation
                              ↓
                      File Download/Save
   ```

### State Transitions
```python
# Session State Flow
IDLE → UPLOADING → PROCESSING → COMPLETE → EXPORTING → IDLE
```

---

## API Reference

### Audio Processing API

```python
# Transcribe audio file
result = AudioProcessor(model_name).transcribe_audio(
    audio_file=file_object,
    progress_callback=lambda p, m: update_progress(p, m)
)

# Returns:
{
    'success': bool,
    'transcript': str,
    'segments': List[Dict],
    'duration': float,
    'language': str
}
```

### Meeting Analysis API

```python
# Analyze meeting transcript
analysis = MeetingAnalyzer(ollama_url).analyze_meeting(
    transcript=transcript_text,
    progress_callback=callback_func,
    template="General Meeting"
)

# Returns: MeetingAnalysis object
```

### Export API

```python
# Export to various formats
manager = ExportManager()

pdf_path = manager.export_to_pdf(analysis, title)
word_path = manager.export_to_word(analysis, title)
excel_path = manager.export_to_excel(analysis, title)
markdown_path = manager.export_to_markdown(analysis, title)
json_path = manager.export_to_json(analysis, title, transcript)
```

---

## Database Schema

### Tables Structure

#### meetings
```sql
CREATE TABLE meetings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    date_processed TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    duration_seconds REAL,
    participant_count INTEGER,
    action_items_count INTEGER,
    summary TEXT,
    transcript TEXT,
    analysis_json TEXT,
    insights_json TEXT,
    audio_file_name TEXT,
    audio_file_size INTEGER,
    tags TEXT
);
```

#### action_items
```sql
CREATE TABLE action_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    meeting_id INTEGER,
    task TEXT NOT NULL,
    assignee TEXT,
    due_date TEXT,
    priority TEXT,
    context TEXT,
    status TEXT DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP,
    FOREIGN KEY (meeting_id) REFERENCES meetings (id)
);
```

#### participants
```sql
CREATE TABLE participants (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    meeting_id INTEGER,
    name TEXT NOT NULL,
    speaking_time REAL,
    word_count INTEGER,
    FOREIGN KEY (meeting_id) REFERENCES meetings (id)
);
```

#### meeting_templates
```sql
CREATE TABLE meeting_templates (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    description TEXT,
    custom_prompts TEXT,
    default_tags TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

## Configuration Guide

### Environment Variables

```bash
# .env file
OPENAI_API_KEY=your_api_key_here    # Optional for OpenAI
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.1:8b
WHISPER_MODEL=base
MAX_AUDIO_SIZE_MB=25
EXPORT_DIRECTORY=exports
TEMPERATURE=0.3
```

### Meeting Templates Configuration

```python
# config.py
meeting_templates = {
    "Template Name": {
        "description": "Template description",
        "custom_prompts": {
            "summary": "Custom summary prompt",
            "action_items": "Custom action items prompt"
        },
        "tags": ["tag1", "tag2"]
    }
}
```

### Model Selection

| Model | Use Case | Performance |
|-------|----------|-------------|
| Whisper base | Quick transcription | Fast, lower accuracy |
| Whisper medium | Balanced | Moderate speed/accuracy |
| Whisper large | High accuracy | Slow, best accuracy |
| llama3.1:8b | Local analysis | Good quality, private |
| GPT-4 | Cloud analysis | Best quality, requires API |

---

## Deployment Guide

### Local Development

```bash
# Clone repository
git clone [repository-url]
cd meeting-notes-extractor

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up Ollama (for local AI)
# Download from: https://ollama.ai
ollama pull llama3.1:8b

# Run application
streamlit run app.py
```

### Production Deployment

#### Docker Deployment
```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8501

CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

#### System Requirements
- **CPU**: 4+ cores recommended
- **RAM**: 8GB minimum, 16GB recommended
- **Storage**: 10GB for application and models
- **Network**: Stable internet for cloud AI services

### Security Considerations

1. **API Key Management**
   - Store in environment variables
   - Never commit to version control
   - Use secrets management in production

2. **File Upload Security**
   - Validate file types and sizes
   - Scan for malicious content
   - Implement rate limiting

3. **Data Privacy**
   - Local processing option with Ollama
   - Temporary file cleanup
   - No persistent audio storage

---

## Development Guide

### Project Structure
```
meeting-notes-extractor/
├── app.py                  # Main application
├── audio_processor.py      # Audio handling
├── meeting_analyzer.py     # AI analysis
├── meeting_insights.py     # Analytics
├── export_manager.py       # Export functionality
├── database_manager.py     # Data persistence
├── config.py              # Configuration
├── requirements.txt       # Dependencies
├── .env.example          # Environment template
├── README.md             # User documentation
├── TECHNICAL_DOCUMENTATION.md  # This file
└── exports/              # Generated files
    ├── notes/
    ├── tasks/
    └── summaries/
```

### Adding New Features

#### 1. New Export Format
```python
# In export_manager.py
def export_to_new_format(self, analysis, meeting_title, filename=None):
    # Implement format generation
    # Save to appropriate directory
    # Return file path
```

#### 2. New Meeting Template
```python
# In config.py
meeting_templates["New Template"] = {
    "description": "Template description",
    "custom_prompts": {...},
    "tags": [...]
}
```

#### 3. New Analysis Feature
```python
# In meeting_analyzer.py
def _analyze_new_aspect(self, transcript):
    # Implement analysis logic
    # Return structured data
```

### Testing

```python
# test_audio_processor.py
import unittest
from audio_processor import AudioProcessor

class TestAudioProcessor(unittest.TestCase):
    def test_transcription(self):
        processor = AudioProcessor("base")
        # Test implementation
    
    def test_speaker_identification(self):
        # Test implementation
```

### Code Standards

1. **Python Style**
   - Follow PEP 8
   - Use type hints
   - Write docstrings

2. **Error Handling**
   ```python
   try:
       result = process_function()
   except SpecificException as e:
       logger.error(f"Processing failed: {e}")
       return fallback_result
   ```

3. **Logging**
   ```python
   import logging
   logger = logging.getLogger(__name__)
   logger.info("Processing started")
   ```

---

## Troubleshooting

### Common Issues and Solutions

#### 1. Ollama Connection Failed
```
Error: Cannot connect to Ollama
Solution:
1. Ensure Ollama is running: ollama serve
2. Check URL: http://localhost:11434
3. Verify model installed: ollama list
```

#### 2. Transcription Errors
```
Error: Whisper transcription failed
Solution:
1. Check audio file format
2. Verify file size < 25MB
3. Test with smaller sample
4. Check Whisper model installation
```

#### 3. Export Failures
```
Error: Export to [format] failed
Solution:
1. Check write permissions in export directory
2. Verify required libraries installed
3. Check disk space availability
4. Review error logs for specific issue
```

#### 4. Memory Issues
```
Error: Out of memory
Solution:
1. Use smaller Whisper model
2. Process files in chunks
3. Increase system RAM
4. Clear temporary files
```

### Debug Mode

Enable detailed logging:
```python
# In config.py
import logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('debug.log'),
        logging.StreamHandler()
    ]
)
```

### Performance Optimization

1. **Transcription Speed**
   - Use smaller Whisper models for faster processing
   - Enable GPU acceleration if available
   - Process audio in parallel chunks

2. **Analysis Speed**
   - Cache Ollama responses
   - Use batch processing for multiple meetings
   - Optimize prompt lengths

3. **Export Speed**
   - Generate formats asynchronously
   - Use template caching
   - Optimize file I/O operations

---

## Support and Resources

### Documentation
- User Guide: README.md
- Technical Docs: This document
- API Reference: See API Reference section

### Getting Help
1. Check documentation
2. Review error messages
3. Enable debug logging
4. Test with sample data

### Contributing
1. Fork repository
2. Create feature branch
3. Implement changes with tests
4. Submit pull request

---

*Last Updated: 2024*
*Version: 1.0.0*