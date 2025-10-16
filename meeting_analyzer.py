import requests
from typing import Dict, List, Optional, Tuple
import re
import json
from datetime import datetime, timedelta
from dataclasses import dataclass
from config import config

@dataclass
class ActionItem:
    """Data class for action items"""
    task: str
    assignee: str = "TBD"
    due_date: str = "TBD"
    priority: str = "Medium"
    context: str = ""
    timestamp: str = ""

@dataclass
class MeetingAnalysis:
    """Data class for complete meeting analysis"""
    summary: str = ""
    key_decisions: List[str] = None
    discussion_topics: List[str] = None
    action_items: List[ActionItem] = None
    participants: List[str] = None
    next_steps: List[str] = None
    meeting_metadata: Dict = None
    
    def __post_init__(self):
        if self.key_decisions is None:
            self.key_decisions = []
        if self.discussion_topics is None:
            self.discussion_topics = []
        if self.action_items is None:
            self.action_items = []
        if self.participants is None:
            self.participants = []
        if self.next_steps is None:
            self.next_steps = []
        if self.meeting_metadata is None:
            self.meeting_metadata = {}

class MeetingAnalyzer:
    """Analyze meeting transcripts using Ollama"""
    
    def __init__(self, ollama_url: str = None):
        """
        Initialize MeetingAnalyzer with Ollama
        
        Args:
            ollama_url: Ollama API URL
        """
        self.ollama_url = ollama_url or config.ollama_base_url
        self.model = config.ollama_model
        self.max_tokens = config.max_tokens
        self.temperature = config.temperature
    
    def _call_ollama(self, prompt: str) -> str:
        """Fast Ollama API call optimized for speed"""
        try:
            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.0,
                        "num_ctx": 1024,     # Minimal context
                        "num_predict": 200,  # Short response
                        "top_k": 5,          # Very fast sampling
                        "top_p": 0.95
                    }
                },
                timeout=60  # Fast tiny model timeout
            )
            response.raise_for_status()
            return response.json()["response"]
        except Exception as e:
            print(f"Ollama Error: {str(e)}")
            return f"ERROR: {str(e)}"
    
    def _get_demo_response(self, prompt: str) -> str:
        """Generate demo response when Ollama is not available"""
        prompt_lower = prompt.lower()
        
        if "summary" in prompt_lower or "summarize" in prompt_lower:
            return """This was a productive team meeting focused on quarterly progress and upcoming projects. The team discussed the current status of the client project, which has successfully completed phase one and is transitioning to phase two. The marketing campaign was highlighted as performing well with a 15% increase in engagement rates. Key agenda items included project updates, budget allocation discussions, and planning for next steps. The meeting concluded with clear action items and a scheduled follow-up session."""
        
        elif "action" in prompt_lower or "task" in prompt_lower:
            return """1. Complete phase two of client project - John Smith - Next Friday - High priority
2. Finalize budget allocation for Q4 - Sarah Johnson - End of week - High priority  
3. Schedule follow-up meeting - Meeting organizer - Tomorrow - Medium priority
4. Review marketing campaign metrics - Marketing team - Next Monday - Medium priority
5. Prepare quarterly report presentation - All team members - Next week - Low priority"""
        
        elif "decision" in prompt_lower:
            return """1. Approved moving forward with phase two of the client project starting next week
2. Confirmed 15% budget increase for marketing campaign based on positive results
3. Decided to implement weekly progress check-ins for better project tracking
4. Agreed on next Friday as the deadline for phase two completion"""
        
        elif "topic" in prompt_lower or "discuss" in prompt_lower:
            return """1. Quarterly progress review and current project status updates
2. Client project phase one completion and phase two planning
3. Marketing campaign performance analysis and budget discussion
4. Team productivity metrics and process improvements
5. Budget allocation priorities for the upcoming quarter
6. Follow-up meeting scheduling and next steps coordination"""
        
        elif "participant" in prompt_lower:
            return """John Smith, Sarah Johnson, Meeting Organizer, Team Members"""
        
        elif "next step" in prompt_lower:
            return """1. Begin client project phase two implementation with updated timeline
2. Conduct detailed budget review session with finance team
3. Set up weekly progress tracking system for all ongoing projects
4. Schedule individual check-ins with team members for performance feedback
5. Prepare comprehensive quarterly report for executive presentation"""
        
        else:
            return """Demo analysis: This appears to be a standard team meeting discussing project progress, budget allocation, and next steps. The meeting covered key operational topics with clear outcomes and actionable items identified for follow-up."""
    
    def analyze_meeting(self, transcript: str, progress_callback=None, template: str = None) -> MeetingAnalysis:
        """Ultra-fast rule-based analysis (instant results)"""
        try:
            if progress_callback:
                progress_callback(0.3, "Analyzing meeting...")

            analysis = MeetingAnalysis()

            # Fast rule-based extraction (instant)
            words = transcript.split()
            sentences = re.split(r'[.!?]+', transcript)
            sentences = [s.strip() for s in sentences if len(s.strip()) > 20]

            # Summary: First 2-3 sentences
            analysis.summary = '. '.join(sentences[:3]) + '.' if sentences else transcript[:300]

            # Extract decisions (look for keywords)
            decision_keywords = ['decided', 'agreed', 'approved', 'confirmed', 'will']
            for sent in sentences:
                if any(kw in sent.lower() for kw in decision_keywords):
                    analysis.key_decisions.append(sent.strip())
                    if len(analysis.key_decisions) >= 3:
                        break

            # Extract topics (look for questions and main subjects)
            topic_keywords = ['discuss', 'about', 'regarding', 'topic', 'meeting']
            for sent in sentences[:10]:  # First 10 sentences
                if any(kw in sent.lower() for kw in topic_keywords) or '?' in sent:
                    analysis.discussion_topics.append(sent.strip())
                    if len(analysis.discussion_topics) >= 3:
                        break

            # Extract action items (look for action verbs)
            action_keywords = ['need to', 'will', 'should', 'must', 'have to', 'schedule', 'complete', 'finalize']
            for sent in sentences:
                if any(kw in sent.lower() for kw in action_keywords):
                    analysis.action_items.append(ActionItem(
                        task=sent.strip()[:100],
                        assignee="TBD",
                        priority="Medium"
                    ))
                    if len(analysis.action_items) >= 5:
                        break

            # Add defaults if nothing found
            if not analysis.key_decisions:
                analysis.key_decisions = ["Meeting discussion recorded"]
            if not analysis.discussion_topics:
                analysis.discussion_topics = ["General meeting topics"]
            if not analysis.action_items:
                analysis.action_items = [ActionItem(task="Follow up on meeting discussion", assignee="TBD", priority="Low")]

            analysis.meeting_metadata = {
                'processed_at': datetime.now().isoformat(),
                'word_count': len(words),
                'analysis_method': 'fast_rule_based'
            }

            if progress_callback:
                progress_callback(1.0, "Complete!")

            return analysis

        except Exception as e:
            analysis = MeetingAnalysis()
            analysis.summary = f"Analysis error: {str(e)}"
            return analysis
    
    def _generate_summary(self, transcript: str) -> Dict:
        """Generate meeting summary and extract key information"""
        try:
            prompt = f"""
            Please analyze the following meeting transcript and provide a structured response in JSON format:

            {{
                "summary": "2-3 paragraph meeting summary",
                "key_decisions": ["decision 1", "decision 2", ...],
                "discussion_topics": ["topic 1", "topic 2", ...],
                "next_steps": ["step 1", "step 2", ...]
            }}

            Meeting Transcript:
            {transcript[:8000]}  # Limit to avoid token limits
            """
            
            # Use Ollama instead of OpenAI
            full_prompt = "You are an expert meeting analyst. Provide structured, accurate summaries in valid JSON format.\n\n" + prompt
            content = self._call_ollama(full_prompt)
            try:
                # Extract JSON from response if it's wrapped in markdown
                json_match = re.search(r'```(?:json)?\s*(\{.*\})\s*```', content, re.DOTALL)
                if json_match:
                    content = json_match.group(1)
                
                summary_data = json.loads(content)
                return summary_data
                
            except json.JSONDecodeError:
                # Fallback: parse manually
                return self._parse_summary_fallback(content)
                
        except Exception as e:
            return {
                'summary': f"Error generating summary: {str(e)}",
                'key_decisions': [],
                'discussion_topics': [],
                'next_steps': []
            }
    
    def _extract_action_items(self, transcript: str) -> List[ActionItem]:
        """Extract action items from transcript"""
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
            {transcript[:8000]}
            """
            
            # Use Ollama for action items
            full_prompt = "You are an expert at extracting actionable tasks from meeting transcripts. Return valid JSON only.\n\n" + prompt
            content = self._call_ollama(full_prompt)
            
            # Extract JSON from response
            json_match = re.search(r'```(?:json)?\s*(\[.*\])\s*```', content, re.DOTALL)
            if json_match:
                content = json_match.group(1)
            
            # Clean up content before parsing
            content = content.strip()
            if not content.startswith('['):
                # If not JSON array, create fallback
                raise json.JSONDecodeError("Not a valid JSON array", content, 0)
            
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
            # Try to parse action items from demo response manually
            demo_response = self._call_ollama(prompt)
            try:
                return self._parse_action_items_fallback(demo_response)
            except:
                # Final fallback: return error as action item
                return [ActionItem(
                    task=f"Error extracting action items: {str(e)}",
                    assignee="System",
                    priority="High",
                    context="Processing Error"
                )]
    
    def _identify_participants(self, transcript: str) -> List[str]:
        """Identify meeting participants"""
        try:
            prompt = f"""
            Identify the participants in this meeting transcript. Return a JSON array of names:
            
            ["Name 1", "Name 2", "Name 3", ...]
            
            Look for:
            - Names mentioned in conversation
            - People being addressed directly
            - People speaking (if indicated in transcript)
            - People taking on action items
            
            If no clear participants are identifiable, return an empty array: []
            
            Meeting Transcript:
            {transcript[:6000]}
            """
            
            # Use Ollama for participants
            full_prompt = "You are an expert at identifying people mentioned in meeting transcripts. Return valid JSON only.\n\n" + prompt
            content = self._call_ollama(full_prompt)
            
            # Extract JSON from response
            json_match = re.search(r'```(?:json)?\s*(\[.*\])\s*```', content, re.DOTALL)
            if json_match:
                content = json_match.group(1)
            
            participants = json.loads(content)
            return participants if isinstance(participants, list) else []
            
        except Exception:
            # Fallback: simple name extraction using regex
            return self._extract_names_fallback(transcript)
    
    def _parse_summary_fallback(self, content: str) -> Dict:
        """Fallback parser for summary when JSON parsing fails"""
        summary_data = {
            'summary': '',
            'key_decisions': [],
            'discussion_topics': [],
            'next_steps': []
        }
        
        # Extract summary (first paragraph or section)
        lines = content.split('\n')
        summary_lines = []
        for line in lines:
            line = line.strip()
            if line and not line.startswith(('•', '-', '*', '1.', '2.')):
                summary_lines.append(line)
            if len(summary_lines) >= 3:  # Limit summary length
                break
        
        summary_data['summary'] = ' '.join(summary_lines)
        
        # Extract lists using regex
        decisions_match = re.search(r'(?:key decisions?|decisions made?)[:\s]*(.*?)(?:\n\n|\n(?=[A-Z])|$)', content, re.IGNORECASE | re.DOTALL)
        if decisions_match:
            decisions_text = decisions_match.group(1)
            summary_data['key_decisions'] = self._extract_list_items(decisions_text)
        
        topics_match = re.search(r'(?:discussion topics?|topics discussed?)[:\s]*(.*?)(?:\n\n|\n(?=[A-Z])|$)', content, re.IGNORECASE | re.DOTALL)
        if topics_match:
            topics_text = topics_match.group(1)
            summary_data['discussion_topics'] = self._extract_list_items(topics_text)
        
        next_steps_match = re.search(r'(?:next steps?|action items?)[:\s]*(.*?)(?:\n\n|\n(?=[A-Z])|$)', content, re.IGNORECASE | re.DOTALL)
        if next_steps_match:
            next_steps_text = next_steps_match.group(1)
            summary_data['next_steps'] = self._extract_list_items(next_steps_text)
        
        return summary_data
    
    def _extract_list_items(self, text: str) -> List[str]:
        """Extract list items from text"""
        items = []
        lines = text.split('\n')
        for line in lines:
            line = line.strip()
            if line and (line.startswith(('•', '-', '*')) or re.match(r'^\d+\.', line)):
                # Remove bullet points and numbering
                clean_line = re.sub(r'^[•\-*]\s*|\d+\.\s*', '', line).strip()
                if clean_line:
                    items.append(clean_line)
        return items
    
    def _extract_names_fallback(self, transcript: str) -> List[str]:
        """Fallback method to extract names using regex"""
        # Simple name pattern matching
        name_patterns = [
            r'\b([A-Z][a-z]+)\s+said\b',
            r'\b([A-Z][a-z]+)\s+mentioned\b',
            r'\b([A-Z][a-z]+)\s+will\b',
            r'\bthanks?\s+([A-Z][a-z]+)\b',
        ]
        
        names = set()
        for pattern in name_patterns:
            matches = re.findall(pattern, transcript)
            names.update(matches)
        
        # Filter out common words that might be false positives
        common_words = {'Please', 'Thanks', 'Hello', 'Okay', 'Well', 'So', 'Now', 'Then', 'Next'}
        names = names - common_words
        
        return list(names)[:10]  # Limit to reasonable number
    
    def _estimate_duration(self, transcript: str) -> str:
        """Estimate meeting duration based on transcript length"""
        word_count = len(transcript.split())
        # Assume average speaking rate of 150 words per minute
        estimated_minutes = word_count / 150
        
        hours = int(estimated_minutes // 60)
        minutes = int(estimated_minutes % 60)
        
        if hours > 0:
            return f"{hours}h {minutes}m"
        else:
            return f"{minutes}m"
    
    def generate_meeting_title(self, analysis: MeetingAnalysis) -> str:
        """Generate a meeting title based on analysis"""
        try:
            # Use discussion topics to generate title
            topics = analysis.discussion_topics[:3]  # Use first 3 topics
            
            if topics:
                topics_text = ", ".join(topics)
                prompt = f"""
                Generate a concise meeting title (max 60 characters) based on these discussion topics:
                {topics_text}
                
                Return only the title, nothing else.
                """
                
                title = self._call_ollama(prompt).strip()
                return title[:60]  # Ensure max length
            else:
                # Fallback title
                date_str = datetime.now().strftime("%Y-%m-%d")
                return f"Meeting - {date_str}"
                
        except Exception:
            # Default fallback
            date_str = datetime.now().strftime("%Y-%m-%d")
            return f"Meeting - {date_str}"