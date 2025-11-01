# AI Study Companion - User Guide

Welcome to **Edumentor**, your AI-powered study companion! This guide will help you get the most out of the platform.

---

## 📚 Table of Contents

1. [Getting Started](#getting-started)
2. [Features Overview](#features-overview)
3. [Study Session Guide](#study-session-guide)
4. [AI Tutor Chat](#ai-tutor-chat)
5. [Progress Dashboard](#progress-dashboard)
6. [Analytics Lab](#analytics-lab)
7. [Settings & Customization](#settings--customization)
8. [Tips & Best Practices](#tips--best-practices)
9. [Troubleshooting](#troubleshooting)
10. [FAQ](#faq)

---

## 🚀 Getting Started

### Prerequisites
- Python 3.9 or higher
- 4GB RAM minimum (8GB recommended)
- Internet connection for AI models

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/yourusername/ai_study_companion_Edumentor.git
   cd ai_study_companion_Edumentor
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Start the backend server:**
   ```bash
   uvicorn src.main:app --reload
   ```
   The API will be available at `http://localhost:8000`

4. **Start the frontend (in a new terminal):**
   ```bash
   streamlit run src/frontend/app.py
   ```
   The app will open at `http://localhost:8501`

### First Time Setup

1. Open your browser to `http://localhost:8501`
2. You'll see the main dashboard
3. Navigate through the sidebar to explore features
4. Start with a study session to get familiar with the platform

---

## 🎯 Features Overview

### 1. **Text Summarization**
- **Extractive Summarization**: Selects key sentences from your text
- **Abstractive Summarization**: AI generates new summary text
- **Confidence Scores**: See how confident the AI is in its summary
- **Compression Ratios**: Understand how much the text was condensed

### 2. **Question Generation**
- **Multiple Question Types**: Factual, analytical, yes/no, open-ended
- **Difficulty Levels**: Easy, medium, hard questions
- **Customizable Count**: Generate 3-10 questions per session
- **Interactive Answers**: Type your answers and discuss with AI

### 3. **AI Tutor Chat**
- **Context-Aware**: Remembers your study materials
- **Conversation Memory**: Maintains context across 20+ exchanges
- **Multiple Response Types**: Explanations, analysis, recommendations
- **Confidence Scoring**: Know how reliable the AI's answer is

### 4. **Personalized Recommendations**
- **Learning Path Generation**: Custom study sequences
- **Content Recommendations**: Based on your interests and performance
- **Adaptive Difficulty**: Adjusts to your skill level
- **Topic Suggestions**: Discover new areas to explore

### 5. **Learning Analytics**
- **Progress Tracking**: Monitor your learning journey
- **Performance Metrics**: Accuracy, completion rates, study time
- **Strengths & Weaknesses**: Identify areas for improvement
- **Study Patterns**: Discover your optimal learning times

### 6. **Smart Session Management**
- **Personalized Sessions**: Tailored to your learning style
- **Real-time Adaptation**: Adjusts based on your performance
- **Break Scheduling**: Intelligent rest period recommendations
- **Goal Tracking**: Monitor your learning objectives

---

## 📖 Study Session Guide

### Starting a Study Session

1. **Navigate to "📚 Study Session"** in the sidebar

2. **Choose Input Method:**
   - **Type/Paste Text**: Directly enter your study material
   - **Upload File**: Upload a .txt file (PDF support coming soon)

3. **Configure AI Settings:**
   - **Summary Length**: 50-300 characters (default: 130)
   - **Number of Questions**: 3-10 questions (default: 5)
   - **Difficulty Level**: Easy, Medium, Hard, or Mixed

4. **Click "🚀 Analyze with AI"**

### Understanding the Results

#### Summary Tab
- **AI Summary**: Condensed version of your text
- **Method**: Shows which summarization technique was used
- **Confidence**: AI's confidence in the summary (0-100%)
- **Compression**: How much the text was reduced

#### Questions Tab
- **Generated Questions**: AI-created questions about your material
- **Question Types**: Factual, analytical, yes/no, open-ended
- **Difficulty Levels**: Easy, medium, or hard
- **Answer Areas**: Type your answers for each question
- **Discuss with AI**: Send questions to the AI Tutor for help

#### Study Tips Tab
- **Active Recall**: Test yourself without looking at answers
- **Summarization Practice**: Create your own summaries
- **Spaced Repetition**: Review schedule recommendations
- **Concept Mapping**: Visual learning suggestions
- **Teaching Others**: Explain concepts to reinforce learning

### Best Practices for Study Sessions

1. **Start with Quality Content**: Use well-written, clear text
2. **Optimal Length**: 200-500 words works best
3. **Review Summaries**: Compare AI summary with your understanding
4. **Answer Questions**: Don't skip the question section
5. **Use AI Tutor**: Discuss difficult concepts immediately
6. **Track Progress**: Note which topics you find challenging

---

## 💬 AI Tutor Chat

### How to Use the AI Tutor

1. **Navigate to "💬 AI Tutor Chat"** in the sidebar

2. **Set Context (Optional but Recommended):**
   - Click "📄 Use Last Study Session" to load recent material
   - Or manually paste context in the text area
   - Context helps the AI provide better answers

3. **Ask Your Question:**
   - Type your question in the chat input
   - Be specific for better answers
   - Use follow-up questions to dig deeper

4. **Review the Response:**
   - Read the AI's answer
   - Check the confidence score
   - Note the sources used

### Question Types That Work Best

**Good Questions:**
- "Can you explain the concept of machine learning?"
- "How does photosynthesis work step by step?"
- "Why is the French Revolution historically significant?"
- "What's the difference between mitosis and meiosis?"

**Less Effective Questions:**
- "Help" (too vague)
- "What?" (no context)
- Single words without context

### Tips for Better AI Conversations

1. **Provide Context**: The more context, the better the answer
2. **Be Specific**: Ask about particular concepts or topics
3. **Follow Up**: Ask clarifying questions if needed
4. **Use Study Material**: Reference your study session content
5. **Check Confidence**: Lower confidence means verify the answer

---

## 📊 Progress Dashboard

### Understanding Your Metrics

#### Session Statistics
- **Study Sessions**: Total number of sessions completed
- **Questions Generated**: Total questions created by AI
- **Summaries Created**: Total summaries generated
- **Chat Messages**: Total AI tutor interactions

#### Learning Analytics Charts

**Weekly Study Activity:**
- Shows your study frequency over time
- Helps identify consistent study patterns
- Goal: Maintain regular study schedule

**Question Type Distribution:**
- Pie chart showing question type breakdown
- Helps understand your learning focus
- Balanced distribution indicates comprehensive learning

### Using Analytics to Improve

1. **Track Consistency**: Aim for regular study sessions
2. **Monitor Question Types**: Ensure variety in your practice
3. **Review Trends**: Look for improvement over time
4. **Set Goals**: Use metrics to set realistic targets

---

## 🔬 Analytics Lab

### Advanced Insights

The Analytics Lab provides deeper insights into your learning:

#### Summary Statistics
- **Total Sessions**: Overall session count
- **Study Hours**: Total time invested
- **Average Accuracy**: Performance across all questions
- **Consistency Score**: How regular your study habits are

#### Progress Analysis
- **Improvement Trend**: Are you getting better?
- **Strong Areas**: Topics you've mastered
- **Weak Areas**: Topics needing more attention
- **Learning Velocity**: How quickly you're progressing

#### AI Recommendations
- Personalized suggestions based on your data
- Study schedule recommendations
- Topic suggestions for improvement
- Learning strategy tips

### How to Use Analytics

1. **Review Weekly**: Check analytics every week
2. **Identify Patterns**: Look for trends in your data
3. **Adjust Strategy**: Modify study approach based on insights
4. **Set Targets**: Use data to set improvement goals
5. **Track Progress**: Monitor changes over time

---

## ⚙️ Settings & Customization

### AI Model Settings

**Summarization Model:**
- BART (Recommended): Best quality, slower
- T5: Good balance of speed and quality
- GPT: Experimental, may vary

**Question Generation:**
- Template + AI: Balanced approach (default)
- Pure AI: More creative questions
- Rule-based: Faster, more predictable

**Default Parameters:**
- Summary Length: 50-300 characters
- Questions Count: 3-15 questions
- Adjust based on your needs

### Chat Settings

**Conversation Memory:**
- 5-50 messages (default: 20)
- Higher = more context, slower performance

**Response Style:**
- Friendly Tutor: Encouraging and supportive
- Academic: Formal and precise
- Casual: Conversational and relaxed

**Features:**
- Enable Context Awareness: Uses study materials
- Save Chat History: Persists conversations

### Data & Privacy

**Data Management:**
- Save Study Sessions: Keep session history
- Enable Analytics: Track learning progress
- Export Data: Download your data anytime

**Privacy Options:**
- Share Anonymous Usage Data: Help improve the platform
- All data stored locally by default
- No personal information shared without consent

---

## 💡 Tips & Best Practices

### Effective Study Strategies

1. **Active Learning**
   - Don't just read summaries—test yourself
   - Answer questions without looking at notes
   - Explain concepts in your own words

2. **Spaced Repetition**
   - Review material at increasing intervals
   - Day 1: Initial study
   - Day 3: First review
   - Day 7: Second review
   - Day 14: Third review

3. **Interleaving**
   - Mix different topics in one session
   - Helps with long-term retention
   - Improves ability to distinguish concepts

4. **Elaboration**
   - Connect new information to what you know
   - Ask "why" and "how" questions
   - Create examples and analogies

5. **Retrieval Practice**
   - Test yourself frequently
   - Use the generated questions
   - Create your own questions

### Maximizing AI Features

1. **Use Context Effectively**
   - Always provide study material to the AI tutor
   - Reference specific parts of your content
   - Build on previous conversations

2. **Leverage Analytics**
   - Review your progress weekly
   - Identify weak areas early
   - Adjust study focus based on data

3. **Customize Settings**
   - Adjust AI parameters for your needs
   - Experiment with different models
   - Find your optimal configuration

4. **Combine Features**
   - Use summaries → questions → chat flow
   - Track progress in analytics
   - Follow AI recommendations

### Study Session Optimization

**Ideal Session Structure:**
1. **Warm-up (5 min)**: Review previous material
2. **New Content (20-30 min)**: Study new material with AI
3. **Practice (15-20 min)**: Answer generated questions
4. **Discussion (10-15 min)**: Chat with AI tutor about difficult concepts
5. **Review (5 min)**: Summarize what you learned

**Session Length Recommendations:**
- Beginners: 30-45 minutes
- Intermediate: 45-60 minutes
- Advanced: 60-90 minutes
- Always include breaks every 25-30 minutes

---

## 🔧 Troubleshooting

### Common Issues and Solutions

#### API Connection Errors

**Problem**: "Cannot connect to API" error

**Solutions:**
1. Check if backend is running: `http://localhost:8000/health`
2. Restart backend: `uvicorn src.main:app --reload`
3. Check for port conflicts (8000 already in use)
4. Verify firewall settings

#### Slow AI Responses

**Problem**: AI takes too long to respond

**Solutions:**
1. Reduce text length (keep under 500 words)
2. Lower number of questions generated
3. Check system resources (RAM, CPU)
4. Close other applications
5. Consider using lighter models in settings

#### Model Loading Errors

**Problem**: "Failed to load model" error

**Solutions:**
1. Check internet connection (first-time download)
2. Verify sufficient disk space (models are 1-2GB)
3. Clear model cache: Delete `~/.cache/huggingface/`
4. Reinstall transformers: `pip install --upgrade transformers`

#### Frontend Not Loading

**Problem**: Streamlit page won't load

**Solutions:**
1. Check if Streamlit is running on port 8501
2. Clear browser cache
3. Try incognito/private browsing mode
4. Restart Streamlit: `streamlit run src/frontend/app.py`
5. Check for JavaScript errors in browser console

#### Questions Not Generating

**Problem**: No questions appear after analysis

**Solutions:**
1. Ensure text is at least 50 words
2. Check API connection
3. Review browser console for errors
4. Try with different text
5. Restart both backend and frontend

### Performance Issues

**If the app is slow:**
1. Reduce concurrent operations
2. Close unused browser tabs
3. Restart the application
4. Check system resources
5. Consider upgrading hardware

**If models are slow:**
1. Use smaller models (T5-small instead of T5-base)
2. Reduce batch sizes
3. Enable model caching
4. Consider GPU acceleration if available

---

## ❓ FAQ

### General Questions

**Q: Is my data private?**
A: Yes, all data is stored locally on your machine by default. No data is sent to external servers except for AI model inference.

**Q: Do I need an internet connection?**
A: Yes, for the first run to download AI models. After that, you can work offline, but some features may be limited.

**Q: Can I use this for any subject?**
A: Yes! The AI works with any text-based content across all subjects.

**Q: How accurate are the AI-generated questions?**
A: Questions have 80-90% relevance based on testing. Always review for accuracy.

**Q: Can I export my study data?**
A: Yes, use the export feature in Settings to download your data as JSON/CSV.

### Technical Questions

**Q: What AI models are used?**
A: 
- Summarization: BART (facebook/bart-large-cnn)
- Questions: T5 (t5-small/t5-base)
- Chat: DistilBERT for QA
- Embeddings: Sentence Transformers

**Q: How much disk space do I need?**
A: Minimum 5GB (2GB for models, 3GB for application and data)

**Q: Can I run this on a laptop?**
A: Yes, minimum 4GB RAM. 8GB recommended for better performance.

**Q: Does it support multiple languages?**
A: Currently optimized for English. Multilingual support coming soon.

**Q: Can I customize the AI models?**
A: Yes, you can fine-tune models or swap them in the code. See DEVELOPER_GUIDE.md

### Feature Questions

**Q: How many questions can I generate?**
A: 3-10 questions per session. More questions = longer processing time.

**Q: Can I save my study sessions?**
A: Yes, sessions are automatically saved and tracked in analytics.

**Q: How does the AI tutor remember context?**
A: It maintains a conversation history of up to 20 exchanges using embeddings.

**Q: Can I study with friends?**
A: Social features (study groups) are coming in future updates.

**Q: Is there a mobile app?**
A: Not yet, but the web interface is mobile-responsive.

---

## 📞 Support & Feedback

### Getting Help

**Documentation:**
- User Guide (this document)
- [Developer Guide](DEVELOPER_GUIDE.md)
- [API Documentation](API_DOCUMENTATION.md)

**Community:**
- GitHub Issues: Report bugs and request features
- Discussions: Ask questions and share tips
- Discord: Join our community (coming soon)

**Contact:**
- Email: support@edumentor.ai
- Twitter: @EdumentorAI
- Website: www.edumentor.ai

### Providing Feedback

We love feedback! Help us improve:

1. **Report Bugs**: Use GitHub Issues with detailed descriptions
2. **Request Features**: Share your ideas in Discussions
3. **Share Success Stories**: Tell us how Edumentor helped you
4. **Contribute**: Check CONTRIBUTING.md for guidelines

---

## 🎓 Learning Resources

### Recommended Study Techniques

- **Pomodoro Technique**: 25-minute focused sessions
- **Feynman Technique**: Explain concepts simply
- **Cornell Notes**: Structured note-taking method
- **Mind Mapping**: Visual concept organization
- **SQ3R Method**: Survey, Question, Read, Recite, Review

### Additional Resources

- [Learning How to Learn (Coursera)](https://www.coursera.org/learn/learning-how-to-learn)
- [Make It Stick: The Science of Successful Learning](https://www.retrievalpractice.org/)
- [Anki for Spaced Repetition](https://apps.ankiweb.net/)

---

## 🚀 What's Next?

### Upcoming Features

- **PDF Support**: Upload and analyze PDF documents
- **Video Transcripts**: Study from video content
- **Spaced Repetition**: Built-in SRS system
- **Study Groups**: Collaborate with peers
- **Mobile App**: Native iOS and Android apps
- **Offline Mode**: Full functionality without internet
- **Gamification**: Points, badges, and achievements

### Stay Updated

- Star the GitHub repository
- Watch for releases
- Follow our blog
- Join the newsletter

---

## 📝 Version History

- **v3.0.0** (Current): Advanced analytics, recommendations, smart sessions
- **v2.0.0**: Added chatbot, improved UI, analytics dashboard
- **v1.0.0**: Initial release with summarization and question generation

---

**Happy Learning! 🎉**

Remember: The best study companion is one you use consistently. Start small, build habits, and let AI enhance your learning journey!

*Last Updated: January 2025*
