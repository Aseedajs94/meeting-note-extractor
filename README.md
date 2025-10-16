# 📝 Meeting Notes & Action Item Extractor

A powerful AI-driven application that transforms meeting audio recordings into structured notes, action items, and comprehensive summaries using OpenAI's Whisper and GPT models.

## 🎯 Overview

This application automatically processes meeting audio files to generate:
- **Meeting Summaries**: AI-generated comprehensive summaries
- **Action Items**: Extracted tasks with assignees and due dates
- **Key Decisions**: Important decisions made during the meeting  
- **Discussion Topics**: Main topics covered
- **Participant Lists**: Identified meeting attendees
- **Multiple Export Formats**: PDF, Word, Excel, Markdown, JSON

## ✨ Key Features

### 🎤 **Audio Processing**
- **Multi-format Support**: MP3, WAV, M4A, MP4, MPEG, MPGA, WebM
- **Large File Handling**: Automatic chunking for files over 25MB
- **High-quality Transcription**: OpenAI Whisper API integration
- **Timestamp Support**: Precise timing for each segment

### 🧠 **AI Analysis**
- **GPT-4 Integration**: Advanced meeting content analysis
- **Smart Extraction**: Automatic identification of action items
- **Context Understanding**: Maintains meeting flow and context
- **Participant Recognition**: Identifies speakers and assignees

### 📊 **Export Options**
- **PDF**: Professional meeting notes with formatting
- **Word**: Editable documents with tables and structure
- **Excel**: Task tracking spreadsheet with action items
- **Markdown**: Developer-friendly format
- **JSON**: Structured data for integration

### 🖥️ **User Interface**
- **Streamlit Web App**: Clean, intuitive interface
- **Real-time Progress**: Live processing updates
- **Interactive Results**: Edit and review before export
- **Bulk Export**: Download all formats at once

## 🚀 Quick Start

### Prerequisites

1. **Python 3.8+** installed
2. **OpenAI API Key** - Get one at [OpenAI Platform](https://platform.openai.com/api-keys)
3. **Audio files** in supported formats

### Installation

1. **Navigate to the project directory:**
```bash
cd meeting-notes-extractor
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Run the application:**
```bash
streamlit run app.py
```

4. **Open your browser** to `http://localhost:8501`

### Quick Setup Scripts

**Windows:**
```bash
# Create run.bat in the project directory
@echo off
echo Starting Meeting Notes Extractor...
pip install -r requirements.txt
streamlit run app.py
pause
```

**Linux/Mac:**
```bash
# Create run.sh in the project directory
#!/bin/bash
echo "Starting Meeting Notes Extractor..."
pip install -r requirements.txt
streamlit run app.py
```

## 📖 Usage Guide

### Step 1: Configure API Key
1. Open the application in your browser
2. Enter your OpenAI API key in the sidebar
3. Select your preferred model (GPT-4 recommended)

### Step 2: Upload Audio
1. Click "Choose an audio file" 
2. Select your meeting recording
3. Review the file information displayed

### Step 3: Process Meeting
1. Click "🚀 Process Meeting"
2. Wait for transcription and analysis (progress shown)
3. Review results in the tabbed interface

### Step 4: Export Results
1. Go to the "📤 Export" tab
2. Choose your preferred format(s)
3. Download the generated files

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the project directory:

```bash
# Required
OPENAI_API_KEY=your_api_key_here

# Optional
DEFAULT_MODEL=gpt-4
TEMPERATURE=0.3
MAX_AUDIO_SIZE_MB=25
EXPORT_DIRECTORY=exports
```

### Model Selection

| Model | Description | Cost | Speed |
|-------|-------------|------|-------|
| **GPT-4** | Best analysis quality | Higher | Slower |
| **GPT-3.5-turbo** | Good analysis, cheaper | Lower | Faster |

### Audio Limits

- **Maximum file size**: 25MB (OpenAI Whisper limit)
- **Large files**: Automatically chunked into 10-minute segments
- **Supported formats**: MP3, WAV, M4A, MP4, MPEG, MPGA, WebM

## 📁 Project Structure

```
meeting-notes-extractor/
├── app.py                      # Main Streamlit application
├── audio_processor.py          # Whisper API integration
├── meeting_analyzer.py         # GPT analysis logic  
├── export_manager.py           # Multi-format export
├── config.py                   # Configuration management
├── requirements.txt            # Python dependencies
├── README.md                   # This documentation
├── .env.example               # Environment variables template
└── exports/                    # Generated files
    ├── notes/                  # PDF, Word, Markdown files
    ├── tasks/                  # Excel spreadsheets
    └── summaries/             # JSON data files
```

## 🛠️ Technical Details

### Core Components

#### AudioProcessor (`audio_processor.py`)
- **Transcription**: OpenAI Whisper API integration
- **Chunking**: Automatic splitting of large files
- **Metadata**: Audio file information extraction
- **Enhancement**: Basic audio quality improvements

#### MeetingAnalyzer (`meeting_analyzer.py`) 
- **GPT Integration**: OpenAI chat completions API
- **Structured Analysis**: JSON-based response parsing
- **Action Items**: Smart task extraction with priorities
- **Participants**: Speaker identification from transcript

#### ExportManager (`export_manager.py`)
- **Multi-format**: PDF, Word, Excel, Markdown, JSON
- **Professional Layout**: Structured document formatting
- **Data Tables**: Action items in tabular format
- **File Management**: Organized export directories

### Data Flow

1. **Audio Upload** → Streamlit file uploader
2. **Transcription** → OpenAI Whisper API
3. **Analysis** → OpenAI GPT models
4. **Structuring** → Python data classes
5. **Export** → Multiple format generators
6. **Download** → Streamlit download buttons

## 📊 Export Formats

### 📄 **PDF Format**
```
Meeting Title
Generated on: 2024-01-15 14:30

Meeting Summary
[AI-generated summary paragraph]

Key Decisions
1. Decision item 1
2. Decision item 2

Action Items  
1. Task: Complete project proposal
   Assignee: John | Due: 2024-01-20 | Priority: High
```

### 📊 **Excel Format**
| Task | Assignee | Due Date | Priority | Status | Context | Notes |
|------|----------|----------|----------|---------|---------|-------|
| Complete proposal | John | 2024-01-20 | High | Not Started | From planning discussion | |

### 📝 **Markdown Format**
```markdown
# Meeting Title

**Date:** 2024-01-15 14:30

## Meeting Summary
[AI-generated summary]

## Action Items
| Task | Assignee | Due Date | Priority |
|------|----------|----------|----------|
| Complete proposal | John | 2024-01-20 | High |
```

## 💰 Cost Estimation

### OpenAI API Costs (as of 2024)

**Whisper API:**
- $0.006 per minute of audio

**GPT-4:**
- Input tokens: $0.01 per 1K tokens
- Output tokens: $0.03 per 1K tokens

**Example 30-minute meeting:**
- Whisper: $0.18
- GPT-4 analysis: ~$0.50-$1.00
- **Total: ~$0.68-$1.18 per meeting**

### Cost Optimization Tips
1. Use GPT-3.5-turbo for lower costs
2. Keep meetings focused and shorter
3. Use environment variables for bulk processing

## 🔒 Privacy & Security

### Data Handling
- **Local Processing**: Files processed locally, sent only to OpenAI APIs
- **Temporary Storage**: Audio files temporarily stored during processing
- **API Security**: API keys stored in environment variables
- **No Persistence**: No long-term storage of audio content

### OpenAI Data Policy
- Audio and text sent to OpenAI for processing
- Review OpenAI's [data usage policies](https://openai.com/policies/usage-policies)
- Consider using Azure OpenAI for enterprise compliance

## 🐛 Troubleshooting

### Common Issues

#### "Invalid API Key Format"
- Ensure key starts with `sk-`
- Check for extra spaces or characters
- Verify key is active at OpenAI platform

#### "File Too Large" 
- Maximum 25MB per OpenAI Whisper limits
- Use audio compression tools
- Split long recordings manually

#### "Processing Failed"
- Check internet connection
- Verify sufficient OpenAI API credits
- Try with shorter audio sample

#### "Export Error"
- Ensure write permissions in export directory
- Check available disk space
- Verify all dependencies installed

### Debug Mode

Add debugging to `config.py`:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 🚀 Advanced Usage

### Batch Processing
```python
# Custom script for multiple files
from audio_processor import AudioProcessor
from meeting_analyzer import MeetingAnalyzer

processor = AudioProcessor(api_key)
analyzer = MeetingAnalyzer(api_key)

for audio_file in audio_files:
    transcript = processor.transcribe_audio(audio_file)
    analysis = analyzer.analyze_meeting(transcript['transcript'])
    # Process results...
```

### Custom Prompts

Modify prompts in `config.py`:
```python
self.action_items_prompt = """
Custom prompt for action item extraction...
"""
```

### Integration Examples

**Slack Bot Integration:**
```python
# Example webhook for Slack
@app.route('/process-meeting', methods=['POST'])
def process_meeting():
    audio_url = request.json['audio_url']
    # Download, process, and send results to Slack
```

**Calendar Integration:**
```python
# Automatic processing from calendar events
import calendar_api
meeting_audio = calendar_api.get_recording(meeting_id)
# Process and attach notes to calendar event
```

## 📈 Performance Optimization

### Processing Speed
- **File Size**: Smaller files process faster
- **Model Choice**: GPT-3.5-turbo is 3-5x faster than GPT-4
- **Chunking**: Large files processed in parallel chunks
- **Network**: Faster internet improves upload/processing time

### Quality Improvements
- **Audio Quality**: Clear recordings improve transcription
- **Background Noise**: Minimize for better results
- **Multiple Speakers**: Separate microphones when possible
- **File Format**: WAV/M4A often better than MP3

## 🔄 Future Enhancements

### Planned Features
- **Speaker Diarization**: Better speaker identification
- **Real-time Processing**: Live meeting transcription
- **Template Systems**: Custom export templates
- **Integration APIs**: Webhook and REST API support
- **Multi-language**: Support for non-English meetings

### Roadmap
- **Phase 1**: Core functionality (✅ Complete)
- **Phase 2**: Advanced features and integrations
- **Phase 3**: Enterprise features and scaling

## 🤝 Contributing

### Development Setup
```bash
# Clone repository
git clone [repository-url]
cd meeting-notes-extractor

# Install development dependencies
pip install -r requirements.txt
pip install pytest black flake8

# Run tests
pytest tests/

# Format code
black .
flake8 .
```

### Code Style
- Follow PEP 8 standards
- Use type hints
- Write comprehensive docstrings
- Add unit tests for new features

## 📄 License

This project is open-source and available under the MIT License.

## 🆘 Support

### Getting Help
1. Check this README for common solutions
2. Review error messages carefully
3. Test with sample audio files
4. Check OpenAI API status

### Contact & Issues
- Create GitHub issues for bugs
- Submit feature requests
- Contribute improvements via pull requests

---

**Happy meeting processing! 🎉**

Transform your meeting audio into actionable insights with AI-powered analysis.