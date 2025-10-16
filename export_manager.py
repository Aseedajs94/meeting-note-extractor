import json
import os
from datetime import datetime
from typing import Dict, List, Optional
from meeting_analyzer import MeetingAnalysis, ActionItem
from config import config

# Import optional dependencies
try:
    from docx import Document
    from docx.shared import Inches
    from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
    HAS_DOCX = True
except ImportError:
    HAS_DOCX = False

try:
    import pandas as pd
    HAS_PANDAS = True
except ImportError:
    HAS_PANDAS = False

class ExportManager:
    """Handle exporting meeting analysis to various formats"""
    
    def __init__(self):
        """Initialize ExportManager"""
        config.ensure_directories()
    
    def export_to_pdf(self, analysis: MeetingAnalysis, meeting_title: str, filename: Optional[str] = None) -> str:
        """
        Export meeting analysis to PDF (simplified text version)
        
        Args:
            analysis: MeetingAnalysis object
            meeting_title: Title for the meeting
            filename: Optional custom filename
            
        Returns:
            Path to generated text file (PDF functionality requires additional packages)
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"meeting_notes_{timestamp}.txt"
        
        filepath = os.path.join(config.notes_directory, filename)
        
        # Create text-based report (PDF requires fpdf2 package)
        content = f"""
MEETING NOTES: {meeting_title}
{'=' * (len(meeting_title) + 15)}

Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M')}

MEETING SUMMARY:
{'-' * 16}
{analysis.summary}

KEY DECISIONS:
{'-' * 14}"""
        
        if analysis.key_decisions:
            for i, decision in enumerate(analysis.key_decisions, 1):
                content += f"\n{i}. {decision}"
        else:
            content += "\nNo key decisions recorded"
        
        # Action Items
        content += f"\n\nACTION ITEMS:\n{'-' * 13}"
        if analysis.action_items:
            for i, item in enumerate(analysis.action_items, 1):
                content += f"\n{i}. Task: {item.task}"
                content += f"\n   Assignee: {item.assignee} | Due: {item.due_date} | Priority: {item.priority}"
                content += "\n"
        else:
            content += "\nNo action items identified"
        
        # Discussion Topics
        if analysis.discussion_topics:
            content += f"\n\nDISCUSSION TOPICS:\n{'-' * 18}"
            for i, topic in enumerate(analysis.discussion_topics, 1):
                content += f"\n{i}. {topic}"
        
        # Participants
        if analysis.participants:
            content += f"\n\nPARTICIPANTS:\n{'-' * 12}"
            content += f"\n{', '.join(analysis.participants)}"
        
        # Next Steps
        if analysis.next_steps:
            content += f"\n\nNEXT STEPS:\n{'-' * 11}"
            for i, step in enumerate(analysis.next_steps, 1):
                content += f"\n{i}. {step}"
        
        # Save as text file
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return filepath
    
    def export_to_word(self, analysis: MeetingAnalysis, meeting_title: str, filename: Optional[str] = None) -> str:
        """
        Export meeting analysis to Word document (or text if docx not available)
        
        Args:
            analysis: MeetingAnalysis object
            meeting_title: Title for the meeting
            filename: Optional custom filename
            
        Returns:
            Path to generated file
        """
        if not HAS_DOCX:
            # Fall back to text file if python-docx not available
            return self._export_to_text(analysis, meeting_title, filename, "word")
        
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"meeting_notes_{timestamp}.docx"
        
        filepath = os.path.join(config.notes_directory, filename)
        
        # Create Word document
        doc = Document()
        
        # Title
        title_para = doc.add_heading(meeting_title, 0)
        title_para.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
        
        # Date
        date_para = doc.add_paragraph(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        date_para.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
        
        doc.add_paragraph()  # Empty line
        
        # Summary
        doc.add_heading('Meeting Summary', level=1)
        doc.add_paragraph(analysis.summary)
        
        # Key Decisions
        if analysis.key_decisions:
            doc.add_heading('Key Decisions', level=1)
            for decision in analysis.key_decisions:
                p = doc.add_paragraph(style='List Bullet')
                p.add_run(decision)
        
        # Action Items
        if analysis.action_items:
            doc.add_heading('Action Items', level=1)
            
            # Create table for action items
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
        
        # Discussion Topics
        if analysis.discussion_topics:
            doc.add_heading('Discussion Topics', level=1)
            for topic in analysis.discussion_topics:
                p = doc.add_paragraph(style='List Bullet')
                p.add_run(topic)
        
        # Next Steps
        if analysis.next_steps:
            doc.add_heading('Next Steps', level=1)
            for step in analysis.next_steps:
                p = doc.add_paragraph(style='List Bullet')
                p.add_run(step)
        
        # Participants
        if analysis.participants:
            doc.add_heading('Participants', level=1)
            participants_para = doc.add_paragraph(", ".join(analysis.participants))
        
        # Save document
        doc.save(filepath)
        return filepath
    
    def export_to_excel(self, analysis: MeetingAnalysis, meeting_title: str, filename: Optional[str] = None) -> str:
        """
        Export action items to Excel spreadsheet
        
        Args:
            analysis: MeetingAnalysis object
            meeting_title: Title for the meeting
            filename: Optional custom filename
            
        Returns:
            Path to generated Excel file
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"action_items_{timestamp}.xlsx"
        
        filepath = os.path.join(config.tasks_directory, filename)
        
        # Create Excel writer
        with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
            
            # Action Items sheet
            if analysis.action_items:
                action_data = []
                for item in analysis.action_items:
                    action_data.append({
                        'Task': item.task,
                        'Assignee': item.assignee,
                        'Due Date': item.due_date,
                        'Priority': item.priority,
                        'Status': 'Not Started',  # Default status
                        'Context': item.context,
                        'Notes': ''  # Empty for user to fill
                    })
                
                df_actions = pd.DataFrame(action_data)
                df_actions.to_excel(writer, sheet_name='Action Items', index=False)
            
            # Meeting Summary sheet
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
    
    def export_to_markdown(self, analysis: MeetingAnalysis, meeting_title: str, filename: Optional[str] = None) -> str:
        """
        Export meeting analysis to Markdown format
        
        Args:
            analysis: MeetingAnalysis object
            meeting_title: Title for the meeting
            filename: Optional custom filename
            
        Returns:
            Path to generated Markdown file
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"meeting_notes_{timestamp}.md"
        
        filepath = os.path.join(config.notes_directory, filename)
        
        # Generate Markdown content
        markdown_content = f"# {meeting_title}\n\n"
        markdown_content += f"**Date:** {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
        
        # Summary
        markdown_content += "## Meeting Summary\n\n"
        markdown_content += f"{analysis.summary}\n\n"
        
        # Key Decisions
        if analysis.key_decisions:
            markdown_content += "## Key Decisions\n\n"
            for decision in analysis.key_decisions:
                markdown_content += f"- {decision}\n"
            markdown_content += "\n"
        
        # Action Items
        if analysis.action_items:
            markdown_content += "## Action Items\n\n"
            markdown_content += "| Task | Assignee | Due Date | Priority |\n"
            markdown_content += "|------|----------|----------|----------|\n"
            
            for item in analysis.action_items:
                markdown_content += f"| {item.task} | {item.assignee} | {item.due_date} | {item.priority} |\n"
            markdown_content += "\n"
        
        # Discussion Topics
        if analysis.discussion_topics:
            markdown_content += "## Discussion Topics\n\n"
            for topic in analysis.discussion_topics:
                markdown_content += f"- {topic}\n"
            markdown_content += "\n"
        
        # Next Steps
        if analysis.next_steps:
            markdown_content += "## Next Steps\n\n"
            for step in analysis.next_steps:
                markdown_content += f"- {step}\n"
            markdown_content += "\n"
        
        # Participants
        if analysis.participants:
            markdown_content += "## Participants\n\n"
            for participant in analysis.participants:
                markdown_content += f"- {participant}\n"
            markdown_content += "\n"
        
        # Write to file
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(markdown_content)
        
        return filepath
    
    def export_to_json(self, analysis: MeetingAnalysis, meeting_title: str, transcript: str = "", filename: Optional[str] = None) -> str:
        """
        Export complete meeting data to JSON format
        
        Args:
            analysis: MeetingAnalysis object
            meeting_title: Title for the meeting
            transcript: Original transcript
            filename: Optional custom filename
            
        Returns:
            Path to generated JSON file
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"meeting_data_{timestamp}.json"
        
        filepath = os.path.join(config.summaries_directory, filename)
        
        # Convert ActionItem objects to dictionaries
        action_items_data = []
        for item in analysis.action_items:
            action_items_data.append({
                'task': item.task,
                'assignee': item.assignee,
                'due_date': item.due_date,
                'priority': item.priority,
                'context': item.context,
                'timestamp': item.timestamp
            })
        
        # Create complete data structure
        meeting_data = {
            'meeting_info': {
                'title': meeting_title,
                'date': datetime.now().strftime('%Y-%m-%d'),
                'processed_at': datetime.now().isoformat()
            },
            'summary': analysis.summary,
            'key_decisions': analysis.key_decisions,
            'discussion_topics': analysis.discussion_topics,
            'next_steps': analysis.next_steps,
            'action_items': action_items_data,
            'participants': analysis.participants,
            'metadata': analysis.meeting_metadata,
            'transcript': transcript[:10000] if transcript else ""  # Limit transcript size
        }
        
        # Write to file
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(meeting_data, f, indent=2, ensure_ascii=False)
        
        return filepath
    
    def _split_text_for_pdf(self, text: str, max_chars: int) -> List[str]:
        """Split text into lines suitable for PDF generation"""
        words = text.split()
        lines = []
        current_line = ""
        
        for word in words:
            if len(current_line + " " + word) <= max_chars:
                if current_line:
                    current_line += " " + word
                else:
                    current_line = word
            else:
                if current_line:
                    lines.append(current_line)
                current_line = word
        
        if current_line:
            lines.append(current_line)
        
        return lines
    
    def list_exported_files(self) -> Dict[str, List[str]]:
        """
        List all exported files by category
        
        Returns:
            Dictionary with file lists by category
        """
        files = {
            'notes': [],
            'tasks': [],
            'summaries': []
        }
        
        # List files in each directory
        for category, directory in [
            ('notes', config.notes_directory),
            ('tasks', config.tasks_directory),
            ('summaries', config.summaries_directory)
        ]:
            if os.path.exists(directory):
                for filename in os.listdir(directory):
                    if os.path.isfile(os.path.join(directory, filename)):
                        files[category].append(filename)
        
        return files
    
    def _export_to_text(self, analysis: MeetingAnalysis, meeting_title: str, filename: Optional[str], export_type: str) -> str:
        """Helper method to export to text file when other formats aren't available"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"meeting_notes_{export_type}_{timestamp}.txt"
        
        filepath = os.path.join(config.notes_directory, filename)
        
        # Create content similar to PDF export
        content = f"""
MEETING NOTES: {meeting_title}
{'=' * (len(meeting_title) + 15)}

Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M')}
Export Type: {export_type.upper()} (simplified text version)

MEETING SUMMARY:
{'-' * 16}
{analysis.summary}

KEY DECISIONS:
{'-' * 14}"""
        
        if analysis.key_decisions:
            for i, decision in enumerate(analysis.key_decisions, 1):
                content += f"\n{i}. {decision}"
        else:
            content += "\nNo key decisions recorded"
        
        # Action Items
        content += f"\n\nACTION ITEMS:\n{'-' * 13}"
        if analysis.action_items:
            for i, item in enumerate(analysis.action_items, 1):
                content += f"\n{i}. Task: {item.task}"
                content += f"\n   Assignee: {item.assignee} | Due: {item.due_date} | Priority: {item.priority}\n"
        else:
            content += "\nNo action items identified"
        
        # Save as text file
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return filepath