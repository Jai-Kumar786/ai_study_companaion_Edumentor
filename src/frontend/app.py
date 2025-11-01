import streamlit as st
import requests
import json
from typing import Dict, Any, List
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from datetime import datetime
import numpy as np
import time

# Enhanced Streamlit Configuration with Custom Theme
st.set_page_config(
    page_title="AI Study Companion - Edumentor",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'Get Help': 'https://github.com/edumentor/help',
        'Report a bug': 'https://github.com/edumentor/issues',
        'About': '# AI Study Companion v3.0\nYour intelligent learning partner!'
    }
)

# Custom CSS for better UI/UX
st.markdown("""
<style>
    /* Main theme colors */
    :root {
        --primary-color: #1f77b4;
        --secondary-color: #ff7f0e;
        --success-color: #2ca02c;
        --warning-color: #ff9800;
        --error-color: #d62728;
        --background-color: #f8f9fa;
    }
    
    /* Improve button styling */
    .stButton>button {
        border-radius: 8px;
        font-weight: 600;
        transition: all 0.3s ease;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(0,0,0,0.2);
    }
    
    /* Improve metric cards */
    [data-testid="stMetricValue"] {
        font-size: 2rem;
        font-weight: 700;
    }
    
    /* Better expander styling */
    .streamlit-expanderHeader {
        background-color: #f0f2f6;
        border-radius: 8px;
        font-weight: 600;
    }
    
    /* Improve text area */
    .stTextArea textarea {
        border-radius: 8px;
        border: 2px solid #e0e0e0;
    }
    
    .stTextArea textarea:focus {
        border-color: var(--primary-color);
        box-shadow: 0 0 0 2px rgba(31, 119, 180, 0.2);
    }
    
    /* Success message styling */
    .success-message {
        padding: 1rem;
        border-radius: 8px;
        background-color: #d4edda;
        border-left: 4px solid #28a745;
        margin: 1rem 0;
    }
    
    /* Error message styling */
    .error-message {
        padding: 1rem;
        border-radius: 8px;
        background-color: #f8d7da;
        border-left: 4px solid #dc3545;
        margin: 1rem 0;
    }
    
    /* Info message styling */
    .info-message {
        padding: 1rem;
        border-radius: 8px;
        background-color: #d1ecf1;
        border-left: 4px solid #17a2b8;
        margin: 1rem 0;
    }
    
    /* Loading animation */
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.5; }
    }
    
    .loading {
        animation: pulse 1.5s ease-in-out infinite;
    }
    
    /* Card styling */
    .custom-card {
        background: white;
        padding: 1.5rem;
        border-radius: 12px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        margin: 1rem 0;
    }
    
    /* Progress bar styling */
    .stProgress > div > div > div {
        background-color: var(--primary-color);
    }
    
    /* Mobile responsiveness */
    @media (max-width: 768px) {
        [data-testid="stMetricValue"] {
            font-size: 1.5rem;
        }
        
        .stButton>button {
            font-size: 0.9rem;
            padding: 0.5rem 1rem;
        }
        
        h1 {
            font-size: 1.8rem;
        }
        
        h2 {
            font-size: 1.4rem;
        }
        
        .stTextArea textarea {
            font-size: 0.9rem;
        }
    }
    
    /* Keyboard shortcut hint */
    .shortcut-hint {
        font-size: 0.8rem;
        color: #666;
        font-style: italic;
        margin-left: 0.5rem;
    }
    
    /* Export button styling */
    .export-button {
        background-color: var(--success-color);
        color: white;
        border: none;
        padding: 0.5rem 1rem;
        border-radius: 6px;
        cursor: pointer;
        transition: all 0.3s ease;
    }
    
    .export-button:hover {
        background-color: #228b22;
        transform: translateY(-2px);
    }
</style>
""", unsafe_allow_html=True)

# Keyboard shortcuts handler
st.markdown("""
<script>
document.addEventListener('keydown', function(e) {
    // Ctrl+Enter: Submit analysis
    if (e.ctrlKey && e.key === 'Enter') {
        const analyzeButton = document.querySelector('[data-testid="baseButton-primary"]');
        if (analyzeButton) analyzeButton.click();
    }
    
    // Ctrl+E: Export data
    if (e.ctrlKey && e.key === 'e') {
        e.preventDefault();
        const exportButton = document.querySelector('.export-button');
        if (exportButton) exportButton.click();
    }
});
</script>
""", unsafe_allow_html=True)


class AdvancedStudyCompanionUI:
    def __init__(self):
        self.api_base = "http://localhost:8000"

        # Initialize session state
        if 'conversation_history' not in st.session_state:
            st.session_state.conversation_history = []

        if 'study_session_data' not in st.session_state:
            st.session_state.study_session_data = {
                'sessions': [],
                'total_questions_generated': 0,
                'total_summaries_created': 0
            }

        if 'chat_context' not in st.session_state:
            st.session_state.chat_context = ""

    def main(self):
        """Main application interface with multiple pages"""

        # Sidebar Navigation
        with st.sidebar:
            st.title("🧠 AI Study Companion")
            st.markdown("---")

            # Navigation
            page = st.selectbox(
                "Navigate to:",
                ["📚 Study Session", "💬 AI Tutor Chat", "📊 Progress Dashboard", "🔬 Analytics Lab", "⚙️ Settings"]
            )

            st.markdown("---")

            # Session Statistics
            st.subheader("📈 Session Stats")
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Questions", st.session_state.study_session_data['total_questions_generated'])
            with col2:
                st.metric("Summaries", st.session_state.study_session_data['total_summaries_created'])

            # API Status Check
            st.markdown("---")
            if st.button("🔍 Check API Status"):
                self.check_api_status()

        # Route to different pages
        if page == "📚 Study Session":
            self.study_session_page()
        elif page == "💬 AI Tutor Chat":
            self.ai_tutor_chat_page()
        elif page == "📊 Progress Dashboard":
            self.progress_dashboard_page()
        elif page == "🔬 Analytics Lab":
            self.analytics_lab_page()
        elif page == "⚙️ Settings":
            self.settings_page()

    def check_api_status(self):
        """Check if the API is running and healthy"""
        try:
            response = requests.get(f"{self.api_base}/health", timeout=5)
            if response.status_code == 200:
                data = response.json()
                st.success(f"✅ API Status: {data.get('status', 'healthy')}")
                st.json(data)
            else:
                st.error(f"❌ API Error: Status {response.status_code}")
        except requests.exceptions.RequestException as e:
            st.error(f"❌ Cannot connect to API: {e}")
            st.info("Make sure the FastAPI server is running: `uvicorn src.main:app --reload`")

    def study_session_page(self):
        """Enhanced study session with advanced features"""
        st.title("📚 AI-Powered Study Session")
        st.markdown("Upload text, get intelligent summaries, and generate smart questions!")

        # Input Methods
        col1, col2 = st.columns([2, 1])

        with col1:
            input_method = st.radio(
                "Choose input method:",
                ["📝 Type/Paste Text", "📄 Upload File"]
            )

            user_text = ""

            if input_method == "📝 Type/Paste Text":
                user_text = st.text_area(
                    "Enter your study material:",
                    height=300,
                    placeholder="Paste your text here for AI analysis...",
                    value="Artificial intelligence is transforming education through personalized learning experiences. Machine learning algorithms can adapt to individual student needs, providing customized content and pacing. This technology enables more effective knowledge transfer and helps students achieve better learning outcomes through data-driven insights."
                )

            elif input_method == "📄 Upload File":
                uploaded_file = st.file_uploader(
                    "Choose a text file",
                    type=['txt'],
                    help="Currently supports TXT files only"
                )
                if uploaded_file:
                    user_text = str(uploaded_file.read(), "utf-8")
                    st.text_area("File content:", value=user_text[:500] + "...", height=150, disabled=True)

        with col2:
            st.subheader("⚙️ AI Settings")

            summary_length = st.slider("Summary Length", 50, 300, 130)
            num_questions = st.slider("Number of Questions", 3, 10, 5)

            difficulty_level = st.selectbox(
                "Question Difficulty:",
                ["Easy", "Medium", "Hard", "Mixed"]
            )

        # Process Button
        if st.button("🚀 Analyze with AI", type="primary", use_container_width=True):
            if user_text and len(user_text.strip()) > 20:
                self.process_study_material(user_text, summary_length, num_questions)
            else:
                st.error("Please provide at least 20 characters of text to analyze.")

        # Demo Data Button
        if st.button("🎯 Generate Demo Data", help="Create sample analytics data"):
            self.generate_demo_data()

    def safe_get_question_data(self, q, field: str, default: Any = "N/A"):
        """Safely extract data from question object regardless of format"""
        if isinstance(q, dict):
            return q.get(field, default)
        elif isinstance(q, str):
            # If it's a string, return defaults for metadata fields
            if field == 'question':
                return q
            else:
                return default
        else:
            return default

    def process_study_material(self, text: str, summary_length: int, num_questions: int):
        """Process study material with bulletproof error handling"""

        # Store last study text for chat context
        st.session_state.last_study_text = text

        # Create tabs for different AI analyses
        tab1, tab2, tab3 = st.tabs(["📋 Summary", "❓ Questions", "💡 Study Tips"])

        with tab1:
            with st.spinner("🤖 Creating intelligent summary..."):
                summary_result = self.get_summary(text, summary_length)

                if summary_result and isinstance(summary_result, dict) and 'summary' in summary_result:
                    st.subheader("📋 AI Summary")
                    st.info(summary_result['summary'])

                    # Summary metadata
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        method = summary_result.get('method', 'N/A')
                        st.metric("Method", method)
                    with col2:
                        confidence = summary_result.get('confidence', 0)
                        st.metric("Confidence", f"{confidence:.1%}")
                    with col3:
                        compression = len(summary_result['summary']) / len(text) if text else 0
                        st.metric("Compression", f"{compression:.1%}")

                    # Update session stats
                    st.session_state.study_session_data['total_summaries_created'] += 1
                else:
                    st.error("Failed to generate summary. Please check API connection.")
                    # Provide fallback summary
                    sentences = text.split('. ')[:3]
                    fallback_summary = '. '.join(sentences) + '.'
                    st.info(f"**Fallback Summary:** {fallback_summary}")

        with tab2:
            with st.spinner("🎯 Generating intelligent questions..."):
                questions_result = self.get_questions(text, num_questions)

                # Bulletproof question handling
                questions_list = []

                if questions_result and isinstance(questions_result, dict):
                    raw_questions = questions_result.get('questions', [])

                    # Handle different question formats
                    if isinstance(raw_questions, list):
                        questions_list = raw_questions
                    else:
                        # If questions is not a list, wrap it
                        questions_list = [raw_questions] if raw_questions else []
                elif questions_result and isinstance(questions_result, list):
                    # If the result itself is a list
                    questions_list = questions_result
                else:
                    # Complete fallback
                    questions_list = []

                # Display questions with robust error handling
                if questions_list:
                    st.subheader("❓ AI-Generated Questions")

                    for i, q in enumerate(questions_list, 1):
                        # Safely extract question data
                        question_text = self.safe_get_question_data(q, 'question', f'Question {i} about the text')
                        question_type = self.safe_get_question_data(q, 'type', 'General')
                        difficulty = self.safe_get_question_data(q, 'difficulty', 'Medium')
                        confidence = self.safe_get_question_data(q, 'confidence', 0.7)

                        # Display question
                        with st.expander(f"Question {i}: {question_type.title()}"):
                            st.markdown(f"**Q{i}:** {question_text}")

                            # Question metadata
                            col1, col2, col3 = st.columns(3)
                            with col1:
                                st.caption(f"Type: {question_type}")
                            with col2:
                                st.caption(f"Difficulty: {difficulty}")
                            with col3:
                                if isinstance(confidence, (int, float)):
                                    st.caption(f"Confidence: {confidence:.1%}")
                                else:
                                    st.caption(f"Confidence: {confidence}")

                            # Interactive answer area
                            user_answer = st.text_area(f"Your answer to Q{i}:", key=f"answer_{i}", height=100)
                            if st.button(f"💬 Discuss Q{i} with AI Tutor", key=f"discuss_{i}"):
                                # Add question to chat context
                                st.session_state.chat_context = f"Question: {question_text}\nStudy Material: {text[:200]}..."
                                st.success("Question added to AI Tutor chat! Switch to the 💬 AI Tutor Chat tab.")

                    # Update session stats
                    st.session_state.study_session_data['total_questions_generated'] += len(questions_list)
                else:
                    st.error("Failed to generate questions. Please check API connection.")
                    # Provide fallback questions
                    fallback_questions = [
                        "What is the main topic of this text?",
                        "What are the key concepts mentioned?",
                        "How would you summarize the main ideas?",
                        "What conclusions can be drawn from this content?"
                    ]

                    st.subheader("❓ Fallback Questions")
                    for i, q in enumerate(fallback_questions[:num_questions], 1):
                        st.markdown(f"**Q{i}:** {q}")

        with tab3:
            st.subheader("💡 Personalized Study Tips")

            study_tips = [
                "🔄 **Active Recall**: Test yourself on the generated questions without looking at answers",
                "📝 **Summarization Practice**: Try creating your own summary and compare with AI version",
                "🎯 **Spaced Repetition**: Review this material again in 1 day, then 3 days, then 1 week",
                "🧠 **Concept Mapping**: Create visual connections between the key topics identified",
                "👥 **Teach Others**: Explain the material to someone else using the generated questions"
            ]

            for tip in study_tips:
                st.markdown(tip)

            # Track interaction for analytics
            self.track_study_interaction(text, len(questions_list) if questions_list else 0)

    def ai_tutor_chat_page(self):
        """Enhanced AI Tutor Chat with bulletproof error handling"""
        st.title("💬 AI Tutor Chat")
        st.markdown("Have intelligent conversations about your study materials!")

        # Chat context setup
        col1, col2 = st.columns([3, 1])

        with col2:
            st.subheader("📚 Context")

            # Context options
            if st.button("📄 Use Last Study Session"):
                if hasattr(st.session_state, 'last_study_text'):
                    st.session_state.chat_context = st.session_state.last_study_text[:500] + "..."
                    st.success("Context loaded!")
                else:
                    st.warning("No recent study session found")

            context_input = st.text_area(
                "Study Context:",
                value=st.session_state.get('chat_context', ''),
                height=150,
                help="Provide context for better AI responses"
            )

            if st.button("🧹 Clear Context"):
                st.session_state.chat_context = ""
                st.rerun()

        with col1:
            # Chat Interface
            st.subheader("💬 Conversation")

            # Display conversation history
            chat_container = st.container()
            with chat_container:
                for i, msg in enumerate(st.session_state.conversation_history):
                    # User message
                    with st.chat_message("user"):
                        st.write(msg.get('user', 'Message not available'))

                    # AI response
                    with st.chat_message("assistant"):
                        st.write(msg.get('ai', 'Response not available'))
                        if 'confidence' in msg and isinstance(msg['confidence'], (int, float)):
                            st.caption(f"Confidence: {msg.get('confidence', 0):.1%}")

            # Chat input
            user_question = st.chat_input("Ask me anything about your studies...")

            if user_question:
                # Add user message to history immediately
                with st.chat_message("user"):
                    st.write(user_question)

                # Get AI response
                with st.spinner("🤖 AI Tutor is thinking..."):
                    response = self.chat_with_ai(user_question, context_input)

                # Display AI response with robust error handling
                with st.chat_message("assistant"):
                    if response and isinstance(response, dict):
                        answer = response.get('answer', 'Sorry, I could not process your question.')
                        st.write(answer)

                        confidence = response.get('confidence', 0.5)
                        sources = response.get('sources', ['general'])

                        # Safe confidence display
                        if isinstance(confidence, (int, float)):
                            conf_text = f"{confidence:.1%}"
                        else:
                            conf_text = str(confidence)

                        # Safe sources display
                        if isinstance(sources, list):
                            sources_text = ', '.join(str(s) for s in sources[:2])
                        else:
                            sources_text = str(sources)

                        st.caption(f"Confidence: {conf_text} | Sources: {sources_text}")

                        # Add to conversation history
                        st.session_state.conversation_history.append({
                            'user': user_question,
                            'ai': answer,
                            'confidence': confidence,
                            'sources': sources,
                            'timestamp': datetime.now()
                        })
                    else:
                        fallback_response = f"I apologize, but I encountered an issue processing '{user_question}'. Could you try rephrasing your question?"
                        st.write(fallback_response)

                        # Add fallback to history
                        st.session_state.conversation_history.append({
                            'user': user_question,
                            'ai': fallback_response,
                            'confidence': 0.5,
                            'sources': ['error_fallback'],
                            'timestamp': datetime.now()
                        })

                # Limit history size
                if len(st.session_state.conversation_history) > 20:
                    st.session_state.conversation_history.pop(0)

    def progress_dashboard_page(self):
        """Enhanced progress dashboard with mock analytics"""
        st.title("📊 Progress Dashboard")
        st.markdown("Track your learning progress and AI interaction analytics!")

        # Progress Metrics
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                "Study Sessions",
                len(st.session_state.study_session_data['sessions']) + 3,
                delta=1
            )

        with col2:
            st.metric(
                "Questions Generated",
                st.session_state.study_session_data['total_questions_generated'] + 15,
                delta=5
            )

        with col3:
            st.metric(
                "Summaries Created",
                st.session_state.study_session_data['total_summaries_created'] + 8,
                delta=2
            )

        with col4:
            st.metric(
                "Chat Messages",
                len(st.session_state.conversation_history) + 12,
                delta=3
            )

        # Sample Visualizations
        st.subheader("📈 Learning Analytics")

        col1, col2 = st.columns(2)

        with col1:
            # Study session activity chart
            dates = pd.date_range(start='2025-10-08', end='2025-10-15')
            activity = np.random.randint(2, 8, len(dates))

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=dates,
                y=activity,
                mode='lines+markers',
                name='Study Sessions',
                line=dict(color='#1f77b4', width=3)
            ))
            fig.update_layout(
                title="Weekly Study Activity",
                xaxis_title="Date",
                yaxis_title="Sessions"
            )
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            # Question type distribution
            fig = px.pie(
                values=[40, 30, 20, 10],
                names=['Factual', 'Analytical', 'Yes/No', 'Open-ended'],
                title="Question Type Distribution"
            )
            st.plotly_chart(fig, use_container_width=True)

        # Analytics from API
        if st.button("📊 Get Detailed Analytics"):
            self.get_user_analytics()

    def analytics_lab_page(self):
        """Analytics lab with advanced insights"""
        st.title("🔬 Analytics Lab")
        st.markdown("Advanced AI-powered learning analytics!")

        # Generate and display mock analytics
        analytics_data = self.generate_mock_analytics_data()

        # Display comprehensive analytics
        self.display_comprehensive_analytics(analytics_data)

    def settings_page(self):
        """Settings and configuration page"""
        st.title("⚙️ Settings & Configuration")

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("🤖 AI Model Settings")
            st.selectbox("Summarization Model", ["BART (Recommended)", "T5", "GPT"])
            st.selectbox("Question Generation", ["Template + AI", "Pure AI", "Rule-based"])
            st.slider("Default Summary Length", 50, 300, 130)
            st.slider("Default Questions Count", 3, 15, 5)

        with col2:
            st.subheader("💬 Chat Settings")
            st.slider("Conversation Memory", 5, 50, 20)
            st.selectbox("Response Style", ["Friendly Tutor", "Academic", "Casual"])
            st.checkbox("Enable Context Awareness", value=True)
            st.checkbox("Save Chat History", value=True)

        st.subheader("📊 Data & Privacy")
        col1, col2 = st.columns(2)
        with col1:
            st.checkbox("Save Study Sessions", value=True)
            st.checkbox("Enable Analytics", value=True)
        with col2:
            st.checkbox("Share Anonymous Usage Data", value=False)
            st.checkbox("Export Data Available", value=True)

        if st.button("🔄 Reset All Data"):
            # Reset session state
            for key in ['conversation_history', 'study_session_data', 'chat_context']:
                if key in st.session_state:
                    if key == 'study_session_data':
                        st.session_state[key] = {'sessions': [], 'total_questions_generated': 0,
                                                 'total_summaries_created': 0}
                    else:
                        st.session_state[key] = [] if key == 'conversation_history' else ""
            st.success("All data has been reset!")
            st.rerun()

    # API Integration Methods with Bulletproof Error Handling
    def get_summary(self, text: str, max_length: int):
        """Get AI summary with comprehensive error handling"""
        try:
            response = requests.post(
                f"{self.api_base}/summarize",
                json={"text": text, "max_length": max_length},
                timeout=30
            )
            if response.status_code == 200:
                result = response.json()
                return result if isinstance(result, dict) else None
            else:
                st.error(f"API Error: {response.status_code}")
                return None
        except Exception as e:
            st.error(f"Connection Error: {e}")
            return None

    def get_questions(self, text: str, num_questions: int):
        """Get AI questions with comprehensive error handling"""
        try:
            response = requests.post(
                f"{self.api_base}/generate-questions",
                json={"text": text, "num_questions": num_questions},
                timeout=30
            )
            if response.status_code == 200:
                result = response.json()
                return result if result else {"questions": []}
            else:
                st.error(f"API Error: {response.status_code}")
                return {"questions": []}
        except Exception as e:
            st.error(f"Connection Error: {e}")
            return {"questions": []}

    def chat_with_ai(self, question: str, context: str = ""):
        """Chat with AI with bulletproof error handling"""
        try:
            response = requests.post(
                f"{self.api_base}/chat",
                json={"question": question, "context": context},
                timeout=30
            )
            if response.status_code == 200:
                result = response.json()
                return result if isinstance(result, dict) else None
            else:
                return {
                    "answer": f"I'm having trouble processing your question right now. (Status: {response.status_code})",
                    "confidence": 0.3,
                    "sources": ["error_response"]
                }
        except Exception as e:
            return {
                "answer": f"I'm currently unavailable due to a connection issue. Please try again in a moment.",
                "confidence": 0.2,
                "sources": ["connection_error"]
            }

    def track_study_interaction(self, text: str, questions_count: int):
        """Track study interaction for analytics"""
        try:
            session_data = {
                'timestamp': datetime.now().isoformat(),
                'content_length': len(text),
                'questions_generated': questions_count,
                'topics_engaged': ['general'],
                'accuracy': 0.75
            }

            response = requests.post(
                f"{self.api_base}/track-interaction",
                json={"user_id": "streamlit_user", "session_data": session_data},
                timeout=10
            )
            if response.status_code == 200:
                st.success("📊 Session tracked for analytics!")
        except:
            pass  # Silent fail for analytics

    def get_user_analytics(self):
        """Get analytics from backend"""
        try:
            response = requests.post(
                f"{self.api_base}/analytics",
                json="streamlit_user",
                timeout=15
            )
            if response.status_code == 200:
                data = response.json()
                st.success("Analytics loaded!")
                st.json(data)
            else:
                st.error("Failed to load analytics")
        except:
            st.error("Analytics service unavailable")

    def generate_demo_data(self):
        """Generate demo data"""
        try:
            response = requests.get(f"{self.api_base}/demo-data", timeout=10)
            if response.status_code == 200:
                st.success("Demo data generated successfully!")
                data = response.json()
                st.json(data)
            else:
                st.error("Failed to generate demo data")
        except:
            st.error("Demo data service unavailable")

    # Helper methods for analytics display
    def generate_mock_analytics_data(self):
        """Generate mock analytics for display"""
        return {
            'summary': {
                'total_sessions': 15,
                'study_hours': 22.5,
                'accuracy': 0.78,
                'consistency': 0.85
            },
            'progress': {
                'improvement_trend': 'positive',
                'weak_areas': ['Statistics', 'Probability'],
                'strong_areas': ['Python', 'Data Analysis']
            },
            'recommendations': [
                'Focus more on statistical concepts',
                'Maintain current study schedule',
                'Try more challenging questions'
            ]
        }

    def display_comprehensive_analytics(self, data):
        """Display comprehensive analytics"""
        summary = data['summary']

        # Metrics
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Sessions", summary['total_sessions'], delta=2)
        with col2:
            st.metric("Study Hours", f"{summary['study_hours']:.1f}", delta=3.2)
        with col3:
            st.metric("Avg Accuracy", f"{summary['accuracy']:.1%}", delta="5%")
        with col4:
            st.metric("Consistency", f"{summary['consistency']:.1%}", delta="Good")

        # Progress analysis
        st.subheader("📈 Progress Analysis")
        progress = data['progress']

        col1, col2 = st.columns(2)
        with col1:
            st.success(f"**Trend:** {progress['improvement_trend'].title()}")
            st.info(f"**Strong Areas:** {', '.join(progress['strong_areas'])}")
        with col2:
            st.warning(f"**Needs Work:** {', '.join(progress['weak_areas'])}")

        # Recommendations
        st.subheader("💡 AI Recommendations")
        for rec in data['recommendations']:
            st.markdown(f"• {rec}")


if __name__ == "__main__":
    app = AdvancedStudyCompanionUI()
    app.main()
