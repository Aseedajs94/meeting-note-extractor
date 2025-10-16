import os
from dotenv import load_dotenv
import streamlit as st

class Config:
    """Configuration manager for Meeting Notes Extractor"""
    
    def __init__(self):
        # Load environment variables from .env file
        load_dotenv()
        
        # Local AI Configuration - No OpenAI needed!
        self.ollama_base_url = "http://localhost:11434"  # Ollama URL
        self.use_local_whisper = True  # Use local Whisper for transcription
        
        # Audio Processing Settings
        self.max_audio_size_mb = 25  # OpenAI Whisper limit
        self.supported_audio_formats = ['mp3', 'wav', 'm4a', 'mp4', 'mpeg', 'mpga', 'webm']
        self.chunk_length_ms = 10 * 60 * 1000  # 10 minutes in milliseconds
        
        # Export Settings
        self.export_directory = "exports"
        self.notes_directory = os.path.join(self.export_directory, "notes")
        self.tasks_directory = os.path.join(self.export_directory, "tasks")
        self.summaries_directory = os.path.join(self.export_directory, "summaries")
        
        # Local Whisper Settings
        self.whisper_model = "base"  # base, small, medium, large
        
        # Ollama Settings (for analysis) - Optimized for SPEED
        self.ollama_model = "tinyllama:latest"  # Ultra-fast 1.1B model
        self.max_tokens = 500  # Reduced for speed
        self.temperature = 0.0  # Deterministic = faster
        
        # Meeting Analysis Prompts
        self.summary_prompt = """
        Please analyze the following meeting transcript and provide:
        
        1. **Meeting Summary** (2-3 paragraphs)
        2. **Key Decisions Made** (bullet points)
        3. **Main Discussion Topics** (bullet points)
        4. **Next Steps** (bullet points)
        
        Format your response in clear sections with markdown formatting.
        
        Transcript:
        {transcript}
        """
        
        # Meeting Templates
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
            },
            "Retrospective": {
                "description": "Team retrospective meeting",
                "custom_prompts": {
                    "summary": "Highlight what went well, what could improve, and lessons learned",
                    "action_items": "Extract process improvements and team action items"
                },
                "tags": ["retrospective", "team", "improvement"]
            }
        }
        
        self.action_items_prompt = """
        Extract action items from this meeting transcript. For each action item, provide:
        
        - **Task**: Clear description of what needs to be done
        - **Assignee**: Person responsible (if mentioned, otherwise "TBD")
        - **Due Date**: Deadline (if mentioned, otherwise "TBD")
        - **Priority**: High/Medium/Low based on context
        - **Context**: Brief context from the meeting
        
        Format as a structured list. If no clear action items exist, state "No specific action items identified."
        
        Transcript:
        {transcript}
        """
        
        self.participants_prompt = """
        Analyze this meeting transcript and identify:
        
        1. **Participants** (names mentioned or speaking)
        2. **Key Contributors** (who spoke most/contributed key points)
        3. **Meeting Roles** (facilitator, presenter, etc. if identifiable)
        
        Transcript:
        {transcript}
        """
    
    def get_openai_api_key(self):
        """Get OpenAI API key from session state or environment"""
        # Try session state first (user input)
        if hasattr(st.session_state, 'openai_api_key') and st.session_state.openai_api_key:
            return st.session_state.openai_api_key
            
        # Try environment variable
        env_key = os.getenv('OPENAI_API_KEY')
        if env_key:
            return env_key
            
        return None
    
    def validate_api_key(self, api_key):
        """Validate OpenAI API key format"""
        if not api_key:
            return False, "API key is required"
            
        if not api_key.startswith('sk-'):
            return False, "Invalid API key format. Should start with 'sk-'"
            
        if len(api_key) < 20:
            return False, "API key seems too short"
            
        return True, "Valid API key format"
    
    def validate_audio_file(self, uploaded_file):
        """Validate uploaded audio file"""
        if not uploaded_file:
            return False, "No file uploaded"
            
        # Check file size
        file_size_mb = uploaded_file.size / (1024 * 1024)
        if file_size_mb > self.max_audio_size_mb:
            return False, f"File too large. Maximum size: {self.max_audio_size_mb}MB"
        
        # Check file format
        file_extension = uploaded_file.name.lower().split('.')[-1]
        if file_extension not in self.supported_audio_formats:
            return False, f"Unsupported format. Supported: {', '.join(self.supported_audio_formats)}"
        
        return True, "Valid audio file"
    
    def ensure_directories(self):
        """Create necessary directories if they don't exist"""
        directories = [
            self.export_directory,
            self.notes_directory,
            self.tasks_directory,
            self.summaries_directory
        ]
        
        for directory in directories:
            os.makedirs(directory, exist_ok=True)

# Global config instance
config = Config()