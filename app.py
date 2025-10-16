# Meeting Notes Extractor - Optimized with TinyLlama
# Features: Audio/Video Processing, Discussion Summary, Full Transcript, Action Plans, Multiple Export Formats

import streamlit as st
import os
import time
import tempfile
from datetime import datetime
from backend_service import MeetingBackendService
from export_manager import ExportManager
from config import config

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

def init_session_state():
    """Initialize session state variables"""
    defaults = {
        'processing_complete': False,
        'analysis_result': None,
        'transcript_result': None,
        'source_info': None  # Store info about source (file name, URL, etc.)
    }
    
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

def render_sidebar():
    """Sidebar with essential settings"""
    with st.sidebar:
        st.header("⚙️ Settings")
        
        # AI Status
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
        
        # Map to actual models
        model_map = {
            "⚡ Fast": "base",
            "⚖️ Balanced": "small", 
            "🎯 Accurate": "medium"
        }
        config.whisper_model = model_map[quality]
        
        st.divider()
        
        # Features Summary
        st.subheader("📋 Features")
        st.success("✅ Audio Processing")
        st.success("✅ Video Processing")
        st.success("✅ Full Transcript")
        st.success("✅ Discussion Summary")
        st.success("✅ Action Plans")
        st.success("✅ Export (Word/Excel/MD/JSON)")
        
        st.divider()
        
        # Reset Button
        if st.button("🔄 New Analysis", use_container_width=True):
            reset_session()
            st.rerun()

def render_input_options():
    """Main input interface with 2 input methods: File Upload and YouTube URL"""
    st.subheader("📤 Choose Input Method")
    
    # Simple file upload interface
    st.markdown("### 📁 Upload Audio or Video Files")
    st.markdown("Supports MP3, WAV, MP4, AVI, MOV, WebM and more")

    uploaded_files = st.file_uploader(
        "Choose files",
        type=['mp3', 'wav', 'm4a', 'mp4', 'avi', 'mov', 'webm'],
        accept_multiple_files=True,
        help="Supports multiple audio/video formats",
        key="file_upload"
    )

    if uploaded_files:
        st.success(f"✅ {len(uploaded_files)} file(s) selected")

        # Display file info
        for file in uploaded_files[:5]:  # Show first 5
            size_mb = file.size / (1024 * 1024)
            file_type = "🎥 Video" if file.name.lower().endswith(('.mp4', '.avi', '.mov', '.webm')) else "🎵 Audio"
            st.caption(f"{file_type} | {file.name} ({size_mb:.1f} MB)")

        if len(uploaded_files) > 5:
            st.caption(f"... and {len(uploaded_files) - 5} more")

        if st.button("🚀 Process Files", type="primary", use_container_width=True):
            process_files(uploaded_files)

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
            
            # Check if it's video or audio
            if file.name.lower().endswith(('.mp4', '.avi', '.mov', '.webm')):
                # Video file - extract audio first
                status_text.text("📹 Extracting audio from video...")
                progress_bar.progress(20)
                
                # Save video temporarily
                with tempfile.NamedTemporaryFile(delete=False, suffix=".mp4") as temp_file:
                    temp_file.write(file.getvalue())
                    temp_path = temp_file.name
                
                # Extract audio
                extract_result = st.session_state.backend.extract_audio_from_video(temp_path)
                os.unlink(temp_path)  # Clean up
                
                if not extract_result['success']:
                    st.error(f"❌ Video processing failed: {extract_result['error']}")
                    return
                
                # Create audio file object
                audio_file = st.session_state.backend.create_file_from_data(
                    extract_result['audio_data'], file.name.replace('.mp4', '.mp3')
                )
                
                progress_bar.progress(40)
                status_text.text("🎵 Processing extracted audio...")
                
            else:
                # Audio file - process directly
                audio_file = file
                progress_bar.progress(20)
                status_text.text("🎵 Processing audio file...")
            
            # Process the audio
            def progress_callback(progress, message):
                actual_progress = 40 + (progress * 60)
                progress_bar.progress(int(actual_progress))
                status_text.text(message)
            
            result = st.session_state.backend.process_single_file(audio_file)
            
            if result['success']:
                st.session_state.transcript_result = result['transcript']
                st.session_state.analysis_result = result['analysis']
                st.session_state.processing_complete = True
                
                progress_bar.progress(100)
                status_text.text("✅ Processing complete!")
                time.sleep(1)
                st.rerun()
            else:
                st.error(f"❌ Processing failed: {result['error']}")
        
        else:
            # Multiple files - batch processing
            st.session_state.source_info = {"type": "batch", "count": total_files}
            
            def progress_callback(progress, message):
                progress_bar.progress(progress)
                status_text.text(message)
            
            results = st.session_state.backend.process_multiple_files(
                uploaded_files, progress_callback
            )
            
            st.session_state.batch_results = results
            st.session_state.processing_complete = True
            
            progress_bar.progress(100)
            status_text.text(f"✅ Batch processing complete! {len(results)} files processed.")
            time.sleep(1)
            st.rerun()
    
    except Exception as e:
        st.error(f"❌ Processing failed: {str(e)}")
    finally:
        progress_bar.empty()
        status_text.empty()

def display_results():
    """Display analysis results with focus on core features"""
    
    # Check for batch results
    if hasattr(st.session_state, 'batch_results') and st.session_state.batch_results:
        display_batch_results()
        return
    
    # Single result display
    analysis = st.session_state.analysis_result
    transcript = st.session_state.transcript_result
    source_info = st.session_state.source_info
    
    if not analysis:
        st.error("No results available")
        return
    
    # Header with source info
    st.success("✅ Analysis Complete!")
    
    if source_info:
        if source_info['type'] == 'file':
            st.info(f"📁 Source: {source_info['name']}")
        elif source_info['type'] == 'youtube':
            st.info(f"🔗 Source: YouTube Video")
    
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

def render_discussion_summary(analysis):
    """Display discussion summary"""
    st.markdown("### 💬 Discussion Summary")
    
    if analysis.summary:
        st.markdown(analysis.summary)
    else:
        st.info("No summary available")
    
    # Key Decisions
    if analysis.key_decisions:
        st.markdown("### 🎯 Key Decisions Made")
        for i, decision in enumerate(analysis.key_decisions, 1):
            st.markdown(f"**{i}.** {decision}")
    
    # Discussion Topics
    if analysis.discussion_topics:
        st.markdown("### 💡 Main Topics Discussed")
        for topic in analysis.discussion_topics:
            st.markdown(f"• {topic}")
    
    # Participants
    if analysis.participants:
        st.markdown("### 👥 Participants")
        participants_str = ", ".join(analysis.participants)
        st.markdown(f"**Attendees:** {participants_str}")

def render_full_transcript(transcript):
    """Display full transcript"""
    st.markdown("### 📝 Complete Transcript")
    
    if not transcript:
        st.info("No transcript available")
        return
    
    # Display options
    col1, col2 = st.columns(2)
    with col1:
        show_timestamps = st.checkbox("Show timestamps", value=True)
    with col2:
        if transcript.get('duration'):
            duration_min = transcript['duration'] / 60
            st.info(f"Duration: {duration_min:.1f} minutes")
    
    st.divider()
    
    # Display transcript
    if transcript.get('segments'):
        # Segmented transcript
        for segment in transcript['segments']:
            if show_timestamps:
                time_str = f"**[{segment.get('start_time', '00:00')}]**"
                st.markdown(f"{time_str} {segment['text']}")
            else:
                st.write(segment['text'])
    elif transcript.get('transcript'):
        # Plain transcript
        if show_timestamps:
            st.text_area("Transcript", transcript['transcript'], height=400)
        else:
            st.markdown(transcript['transcript'])
    else:
        st.info("No transcript content available")

def render_action_plan(analysis):
    """Display action plan and next steps"""
    st.markdown("### ✅ Action Plan")
    
    # Action Items
    if analysis.action_items:
        st.markdown("#### 📋 Action Items")
        
        for i, item in enumerate(analysis.action_items, 1):
            with st.container():
                # Priority indicator
                priority_colors = {
                    "High": "🔴",
                    "Medium": "🟡", 
                    "Low": "🟢"
                }
                priority_icon = priority_colors.get(item.priority, "⚪")
                
                st.markdown(f"**{i}. {item.task}** {priority_icon}")
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.caption(f"👤 **Assignee:** {item.assignee}")
                with col2:
                    st.caption(f"📅 **Due:** {item.due_date}")
                with col3:
                    st.caption(f"⚡ **Priority:** {item.priority}")
                
                if item.context:
                    st.caption(f"💭 **Context:** {item.context}")
                
                st.divider()
    else:
        st.info("No specific action items identified")
    
    # Next Steps
    if analysis.next_steps:
        st.markdown("#### 🚀 Next Steps")
        for i, step in enumerate(analysis.next_steps, 1):
            st.markdown(f"**{i}.** {step}")

def render_export_options(analysis, transcript):
    """Export options for multiple formats"""
    st.markdown("### 📥 Download Results")
    
    export_manager = ExportManager()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M")
    
    # Source-based naming
    source_info = st.session_state.source_info
    if source_info and source_info['type'] == 'file':
        base_name = source_info['name'].split('.')[0]
    elif source_info and source_info['type'] == 'youtube':
        base_name = "YouTube_Meeting"
    else:
        base_name = "Meeting"
    
    meeting_title = f"{base_name}_{timestamp}"
    
    # Export buttons in grid
    col1, col2 = st.columns(2)
    
    with col1:
        # Word Document (Most popular)
        if st.button("📄 Word Document", type="primary", use_container_width=True):
            try:
                with st.spinner("Generating Word document..."):
                    filepath = export_manager.export_to_word(analysis, meeting_title)
                    
                    with open(filepath, "rb") as file:
                        st.download_button(
                            label="⬇️ Download Word File",
                            data=file,
                            file_name=f"{meeting_title}.docx",
                            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
                        )
                    st.success("✅ Word document ready!")
            except Exception as e:
                st.error(f"Export failed: {e}")
        
        # Excel Spreadsheet (Action items)
        if st.button("📊 Excel Spreadsheet", use_container_width=True):
            try:
                with st.spinner("Generating Excel file..."):
                    filepath = export_manager.export_to_excel(analysis, meeting_title)
                    
                    with open(filepath, "rb") as file:
                        st.download_button(
                            label="⬇️ Download Excel File",
                            data=file,
                            file_name=f"{meeting_title}.xlsx",
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                        )
                    st.success("✅ Excel file ready!")
            except Exception as e:
                st.error(f"Export failed: {e}")
    
    with col2:
        # Markdown (Developer friendly)
        if st.button("📝 Markdown File", use_container_width=True):
            try:
                with st.spinner("Generating markdown..."):
                    filepath = export_manager.export_to_markdown(analysis, meeting_title)
                    
                    with open(filepath, "r", encoding='utf-8') as file:
                        st.download_button(
                            label="⬇️ Download Markdown",
                            data=file.read(),
                            file_name=f"{meeting_title}.md",
                            mime="text/markdown"
                        )
                    st.success("✅ Markdown ready!")
            except Exception as e:
                st.error(f"Export failed: {e}")
        
        # JSON (Data format)
        if st.button("💾 JSON Data", use_container_width=True):
            try:
                with st.spinner("Generating JSON..."):
                    transcript_text = transcript.get('transcript', '') if transcript else ''
                    filepath = export_manager.export_to_json(analysis, meeting_title, transcript_text)
                    
                    with open(filepath, "r", encoding='utf-8') as file:
                        st.download_button(
                            label="⬇️ Download JSON",
                            data=file.read(),
                            file_name=f"{meeting_title}.json",
                            mime="application/json"
                        )
                    st.success("✅ JSON ready!")
            except Exception as e:
                st.error(f"Export failed: {e}")

def display_batch_results():
    """Display batch processing results"""
    st.markdown("### 📊 Batch Processing Results")
    
    results = st.session_state.batch_results
    successful = [r for r in results if r['success']]
    failed = [r for r in results if not r['success']]
    
    # Summary metrics
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Files", len(results))
    with col2:
        st.metric("✅ Successful", len(successful))
    with col3:
        st.metric("❌ Failed", len(failed))
    
    # Individual results
    for i, result in enumerate(results):
        with st.expander(f"{result['file_name']} - {'✅ Success' if result['success'] else '❌ Failed'}"):
            if result['success']:
                # Show summary
                st.write("**Summary:**")
                summary_preview = result['analysis'].summary[:200] + "..." if len(result['analysis'].summary) > 200 else result['analysis'].summary
                st.write(summary_preview)
                
                # Action items count
                if result['analysis'].action_items:
                    st.write(f"**Action Items:** {len(result['analysis'].action_items)}")
                
                # Export individual file
                if st.button(f"📥 Export {result['file_name']}", key=f"export_{i}"):
                    export_single_batch_result(result, i)
            else:
                st.error(f"Error: {result['error']}")
    
    # Bulk export for successful files
    if successful:
        st.divider()
        if st.button("📦 Export All Successful Files", type="primary"):
            export_all_batch_results(successful)

def export_single_batch_result(result, index):
    """Export single result from batch"""
    try:
        export_manager = ExportManager()
        meeting_title = f"Meeting_{index+1}_{datetime.now().strftime('%Y%m%d')}"
        
        filepath = export_manager.export_to_word(result['analysis'], meeting_title)
        
        with open(filepath, "rb") as file:
            st.download_button(
                label=f"⬇️ Download {result['file_name']}.docx",
                data=file,
                file_name=f"{result['file_name']}.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                key=f"download_batch_{index}"
            )
        st.success("✅ Export ready!")
    except Exception as e:
        st.error(f"Export failed: {e}")

def export_all_batch_results(successful_results):
    """Export all successful batch results"""
    try:
        with st.spinner("Exporting all results..."):
            export_manager = ExportManager()
            
            for i, result in enumerate(successful_results):
                meeting_title = f"Batch_Meeting_{i+1}_{datetime.now().strftime('%Y%m%d')}"
                export_manager.export_to_word(result['analysis'], meeting_title)
            
            st.success(f"✅ Exported {len(successful_results)} files to exports/notes/")
    except Exception as e:
        st.error(f"Batch export failed: {e}")

def reset_session():
    """Reset session state for new analysis"""
    keys_to_reset = [
        'processing_complete', 
        'analysis_result', 
        'transcript_result', 
        'source_info', 
        'batch_results'
    ]
    
    for key in keys_to_reset:
        if key in st.session_state:
            if key == 'processing_complete':
                st.session_state[key] = False
            elif key in ['batch_results']:
                st.session_state[key] = []
            else:
                st.session_state[key] = None

# Run the application
if __name__ == "__main__":
    main()