import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Any, Tuple
import json
from collections import defaultdict
import plotly.graph_objects as go
from plotly.subplots import make_subplots


class LearningAnalyticsEngine:
    """Advanced analytics engine for tracking and analyzing learning patterns"""

    def __init__(self):
        self.user_sessions = defaultdict(list)
        self.question_analytics = defaultdict(list)
        self.content_analytics = defaultdict(dict)
        self.learning_curves = defaultdict(list)

    def track_study_session(self, user_id: str, session_data: Dict[str, Any]):
        """Track a complete study session with detailed analytics"""

        session = {
            'session_id': session_data.get('session_id', f"session_{datetime.now().isoformat()}"),
            'timestamp': session_data.get('timestamp', datetime.now().isoformat()),
            'duration_minutes': session_data.get('duration_minutes', 0),
            'content_studied': session_data.get('content_studied', []),
            'questions_attempted': session_data.get('questions_attempted', 0),
            'questions_correct': session_data.get('questions_correct', 0),
            'topics_covered': session_data.get('topics_covered', []),
            'difficulty_levels': session_data.get('difficulty_levels', []),
            'learning_objectives_met': session_data.get('learning_objectives_met', []),
            'user_feedback': session_data.get('user_feedback', {}),
            'engagement_metrics': {
                'time_on_summaries': session_data.get('time_on_summaries', 0),
                'time_on_questions': session_data.get('time_on_questions', 0),
                'time_on_chat': session_data.get('time_on_chat', 0),
                'interactions_per_minute': session_data.get('interactions_per_minute', 0),
                'help_requests': session_data.get('help_requests', 0)
            }
        }

        self.user_sessions[user_id].append(session)

        # Update learning curve
        accuracy = session['questions_correct'] / max(session['questions_attempted'], 1)
        self.learning_curves[user_id].append({
            'timestamp': session['timestamp'],
            'accuracy': accuracy,
            'session_length': session['duration_minutes'],
            'topics_count': len(session['topics_covered'])
        })

        return session['session_id']

    def track_question_interaction(self, user_id: str, question_data: Dict[str, Any]):
        """Track individual question interactions for detailed analysis"""

        interaction = {
            'timestamp': question_data.get('timestamp', datetime.now().isoformat()),
            'question_id': question_data.get('question_id'),
            'question_type': question_data.get('question_type', 'unknown'),
            'topic': question_data.get('topic'),
            'difficulty': question_data.get('difficulty'),
            'time_to_answer': question_data.get('time_to_answer', 0),
            'correct': question_data.get('correct', False),
            'confidence': question_data.get('confidence', 0),
            'hints_used': question_data.get('hints_used', 0),
            'attempts': question_data.get('attempts', 1)
        }

        self.question_analytics[user_id].append(interaction)

    def generate_learning_insights(self, user_id: str) -> Dict[str, Any]:
        """Generate comprehensive learning insights and recommendations"""

        if user_id not in self.user_sessions:
            return {"error": "No session data available for this user"}

        sessions = self.user_sessions[user_id]
        questions = self.question_analytics.get(user_id, [])
        learning_curve = self.learning_curves.get(user_id, [])

        insights = {
            'summary_stats': self._calculate_summary_stats(sessions, questions),
            'learning_progress': self._analyze_learning_progress(learning_curve),
            'strengths_weaknesses': self._identify_strengths_weaknesses(questions),
            'study_patterns': self._analyze_study_patterns(sessions),
            'recommendations': self._generate_recommendations(sessions, questions),
            'engagement_analysis': self._analyze_engagement(sessions),
            'knowledge_gaps': self._identify_knowledge_gaps(questions)
        }

        return insights

    def _calculate_summary_stats(self, sessions: List[Dict], questions: List[Dict]) -> Dict[str, Any]:
        """Calculate overall summary statistics"""

        if not sessions:
            return {}

        total_study_time = sum(s['duration_minutes'] for s in sessions)
        total_questions = sum(s['questions_attempted'] for s in sessions)
        total_correct = sum(s['questions_correct'] for s in sessions)

        return {
            'total_sessions': len(sessions),
            'total_study_time_hours': round(total_study_time / 60, 2),
            'average_session_length': round(total_study_time / len(sessions), 2),
            'total_questions_attempted': total_questions,
            'overall_accuracy': round(total_correct / max(total_questions, 1), 3),
            'questions_per_hour': round(total_questions / max(total_study_time / 60, 1), 1),
            'study_streak_days': self._calculate_study_streak(sessions),
            'most_active_day': self._find_most_active_day(sessions),
            'learning_consistency': self._calculate_consistency(sessions)
        }

    def _analyze_learning_progress(self, learning_curve: List[Dict]) -> Dict[str, Any]:
        """Analyze learning progress over time"""

        if len(learning_curve) < 3:
            return {"message": "Need more sessions for progress analysis"}

        # Recent vs early performance
        recent_accuracy = np.mean([lc['accuracy'] for lc in learning_curve[-5:]])
        early_accuracy = np.mean([lc['accuracy'] for lc in learning_curve[:5]])

        # Trend analysis
        accuracies = [lc['accuracy'] for lc in learning_curve]
        trend_slope = self._calculate_trend_slope(accuracies)

        return {
            'improvement_rate': round(recent_accuracy - early_accuracy, 3),
            'current_accuracy': round(recent_accuracy, 3),
            'trend': 'improving' if trend_slope > 0.01 else 'stable' if trend_slope > -0.01 else 'declining',
            'trend_strength': abs(trend_slope),
            'consistency_score': round(1 - np.std(accuracies), 3),
            'peak_performance': round(max(accuracies), 3),
            'sessions_analyzed': len(learning_curve)
        }

    def _identify_strengths_weaknesses(self, questions: List[Dict]) -> Dict[str, Any]:
        """Identify user's strengths and weaknesses by topic and question type"""

        if not questions:
            return {}

        # Group by topic
        topic_performance = defaultdict(list)
        type_performance = defaultdict(list)
        difficulty_performance = defaultdict(list)

        for q in questions:
            if q.get('topic'):
                topic_performance[q['topic']].append(q['correct'])
            if q.get('question_type'):
                type_performance[q['question_type']].append(q['correct'])
            if q.get('difficulty'):
                difficulty_performance[q['difficulty']].append(q['correct'])

        # Calculate accuracies
        topic_accuracies = {
            topic: np.mean(correct_list)
            for topic, correct_list in topic_performance.items()
        }

        type_accuracies = {
            qtype: np.mean(correct_list)
            for qtype, correct_list in type_performance.items()
        }

        difficulty_accuracies = {
            diff: np.mean(correct_list)
            for diff, correct_list in difficulty_performance.items()
        }

        # Identify strengths (>80% accuracy) and weaknesses (<60% accuracy)
        strengths = {
            'topics': [topic for topic, acc in topic_accuracies.items() if acc > 0.8],
            'question_types': [qtype for qtype, acc in type_accuracies.items() if acc > 0.8],
            'difficulty_levels': [diff for diff, acc in difficulty_accuracies.items() if acc > 0.8]
        }

        weaknesses = {
            'topics': [topic for topic, acc in topic_accuracies.items() if acc < 0.6],
            'question_types': [qtype for qtype, acc in type_accuracies.items() if acc < 0.6],
            'difficulty_levels': [diff for diff, acc in difficulty_accuracies.items() if acc < 0.6]
        }

        return {
            'strengths': strengths,
            'weaknesses': weaknesses,
            'topic_performance': topic_accuracies,
            'question_type_performance': type_accuracies,
            'difficulty_performance': difficulty_accuracies
        }

    def _analyze_study_patterns(self, sessions: List[Dict]) -> Dict[str, Any]:
        """Analyze when and how the user studies most effectively"""

        if not sessions:
            return {}

        # Extract timestamps
        timestamps = [datetime.fromisoformat(s['timestamp'].replace('Z', '+00:00')) for s in sessions]

        # Analyze time patterns
        hours = [ts.hour for ts in timestamps]
        days_of_week = [ts.weekday() for ts in timestamps]  # 0=Monday, 6=Sunday

        # Find optimal study times
        hour_performance = defaultdict(list)
        for i, session in enumerate(sessions):
            if session['questions_attempted'] > 0:
                accuracy = session['questions_correct'] / session['questions_attempted']
                hour_performance[hours[i]].append(accuracy)

        optimal_hours = []
        for hour, accuracies in hour_performance.items():
            if len(accuracies) >= 2 and np.mean(accuracies) > 0.7:
                optimal_hours.append(hour)

        return {
            'preferred_study_hours': self._get_most_common(hours, top=3),
            'preferred_days': self._get_most_common(days_of_week, top=3),
            'optimal_performance_hours': optimal_hours,
            'average_session_length': np.mean([s['duration_minutes'] for s in sessions]),
            'study_frequency_per_week': len(set(ts.isocalendar()[:2] for ts in timestamps[-28:])),  # Last 4 weeks
            'time_distribution': {
                'morning': sum(1 for h in hours if 6 <= h < 12),
                'afternoon': sum(1 for h in hours if 12 <= h < 18),
                'evening': sum(1 for h in hours if 18 <= h < 22),
                'night': sum(1 for h in hours if h >= 22 or h < 6)
            }
        }

    def _generate_recommendations(self, sessions: List[Dict], questions: List[Dict]) -> List[str]:
        """Generate personalized learning recommendations"""

        recommendations = []

        if not sessions:
            return ["Start with your first study session to get personalized recommendations!"]

        # Session length recommendations
        avg_session = np.mean([s['duration_minutes'] for s in sessions])
        if avg_session < 20:
            recommendations.append("Consider longer study sessions (30-45 minutes) for better retention")
        elif avg_session > 90:
            recommendations.append("Try shorter, more focused sessions (45-60 minutes) to maintain concentration")

        # Consistency recommendations
        if len(sessions) > 1:
            days_between_sessions = self._calculate_session_gaps(sessions)
            if np.mean(days_between_sessions) > 3:
                recommendations.append("Study more regularly - aim for 3-4 sessions per week")

        # Performance-based recommendations
        if questions:
            recent_accuracy = np.mean([q['correct'] for q in questions[-20:]])
            if recent_accuracy < 0.6:
                recommendations.append("Review fundamental concepts before moving to advanced topics")
            elif recent_accuracy > 0.9:
                recommendations.append("Challenge yourself with harder questions and new topics")

        # Question type recommendations
        if questions:
            type_performance = defaultdict(list)
            for q in questions:
                if q.get('question_type'):
                    type_performance[q['question_type']].append(q['correct'])

            weak_types = [qtype for qtype, correct_list in type_performance.items()
                          if np.mean(correct_list) < 0.6]

            if weak_types:
                recommendations.append(f"Focus on improving {', '.join(weak_types)} question types")

        return recommendations if recommendations else ["Keep up the excellent work!"]

    def _analyze_engagement(self, sessions: List[Dict]) -> Dict[str, Any]:
        """Analyze user engagement patterns"""

        if not sessions:
            return {}

        engagement_scores = []
        feature_usage = {
            'summaries': [],
            'questions': [],
            'chat': []
        }

        for session in sessions:
            metrics = session.get('engagement_metrics', {})

            # Calculate engagement score based on interactions per minute
            interactions_pm = metrics.get('interactions_per_minute', 0)
            engagement_scores.append(min(interactions_pm / 5, 1.0))  # Normalize to 0-1

            # Track feature usage
            total_time = session['duration_minutes']
            if total_time > 0:
                feature_usage['summaries'].append(metrics.get('time_on_summaries', 0) / total_time)
                feature_usage['questions'].append(metrics.get('time_on_questions', 0) / total_time)
                feature_usage['chat'].append(metrics.get('time_on_chat', 0) / total_time)

        return {
            'average_engagement_score': np.mean(engagement_scores) if engagement_scores else 0,
            'engagement_trend': self._calculate_trend_slope(engagement_scores[-10:]) if len(
                engagement_scores) >= 3 else 0,
            'feature_preferences': {
                'summaries': np.mean(feature_usage['summaries']) if feature_usage['summaries'] else 0,
                'questions': np.mean(feature_usage['questions']) if feature_usage['questions'] else 0,
                'chat': np.mean(feature_usage['chat']) if feature_usage['chat'] else 0
            },
            'help_seeking_behavior': np.mean([s.get('engagement_metrics', {}).get('help_requests', 0)
                                              for s in sessions])
        }

    def _identify_knowledge_gaps(self, questions: List[Dict]) -> Dict[str, Any]:
        """Identify specific knowledge gaps and learning opportunities"""

        if not questions:
            return {}

        # Find topics with low accuracy
        topic_performance = defaultdict(list)
        question_difficulty_time = defaultdict(list)

        for q in questions:
            if q.get('topic'):
                topic_performance[q['topic']].append(q['correct'])

            # Analyze time vs difficulty vs correctness
            if all(k in q for k in ['difficulty', 'time_to_answer', 'correct']):
                question_difficulty_time[q['difficulty']].append({
                    'time': q['time_to_answer'],
                    'correct': q['correct']
                })

        # Identify gaps
        knowledge_gaps = []
        for topic, correct_list in topic_performance.items():
            accuracy = np.mean(correct_list)
            if accuracy < 0.7 and len(correct_list) >= 3:
                knowledge_gaps.append({
                    'topic': topic,
                    'accuracy': accuracy,
                    'questions_attempted': len(correct_list),
                    'confidence': 'low' if accuracy < 0.5 else 'medium'
                })

        # Analyze difficulty-specific performance
        difficulty_insights = {}
        for difficulty, data in question_difficulty_time.items():
            if len(data) >= 3:
                avg_time = np.mean([d['time'] for d in data])
                accuracy = np.mean([d['correct'] for d in data])

                difficulty_insights[difficulty] = {
                    'accuracy': accuracy,
                    'average_time_seconds': avg_time,
                    'needs_work': accuracy < 0.7 or avg_time > 120
                }

        return {
            'knowledge_gaps': knowledge_gaps,
            'difficulty_analysis': difficulty_insights,
            'overall_gap_count': len(knowledge_gaps),
            'priority_areas': [gap['topic'] for gap in knowledge_gaps if gap['confidence'] == 'low']
        }

    def create_progress_visualization(self, user_id: str) -> Dict[str, Any]:
        """Create interactive visualizations of user progress"""

        if user_id not in self.learning_curves:
            return {"error": "No data available for visualization"}

        learning_curve = self.learning_curves[user_id]

        # Create subplots
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Learning Progress', 'Session Duration Trends',
                            'Topic Performance', 'Weekly Activity'),
            specs=[[{"secondary_y": False}, {"secondary_y": False}],
                   [{"type": "bar"}, {"type": "heatmap"}]]
        )

        # Learning progress line chart
        dates = [datetime.fromisoformat(lc['timestamp'].replace('Z', '+00:00')) for lc in learning_curve]
        accuracies = [lc['accuracy'] for lc in learning_curve]

        fig.add_trace(
            go.Scatter(x=dates, y=accuracies, mode='lines+markers', name='Accuracy'),
            row=1, col=1
        )

        # Session duration trends
        durations = [lc['session_length'] for lc in learning_curve]
        fig.add_trace(
            go.Scatter(x=dates, y=durations, mode='lines+markers', name='Duration (min)'),
            row=1, col=2
        )

        # Topic performance (if we have topic data)
        if user_id in self.question_analytics:
            questions = self.question_analytics[user_id]
            topic_performance = defaultdict(list)

            for q in questions:
                if q.get('topic'):
                    topic_performance[q['topic']].append(q['correct'])

            topics = list(topic_performance.keys())
            accuracies = [np.mean(correct_list) for correct_list in topic_performance.values()]

            fig.add_trace(
                go.Bar(x=topics, y=accuracies, name='Topic Accuracy'),
                row=2, col=1
            )

        # Update layout
        fig.update_layout(
            title=f"Learning Analytics Dashboard - User {user_id}",
            showlegend=True,
            height=800
        )

        # Convert to JSON for frontend
        return {
            'visualization': fig.to_json(),
            'summary_stats': self._calculate_summary_stats(
                self.user_sessions.get(user_id, []),
                self.question_analytics.get(user_id, [])
            )
        }

    # Helper methods
    def _calculate_study_streak(self, sessions: List[Dict]) -> int:
        """Calculate current study streak in days"""
        if not sessions:
            return 0

        dates = [datetime.fromisoformat(s['timestamp'].replace('Z', '+00:00')).date()
                 for s in sessions]
        dates = sorted(set(dates), reverse=True)

        streak = 0
        current_date = datetime.now().date()

        for date in dates:
            if (current_date - date).days == streak:
                streak += 1
            elif (current_date - date).days == streak + 1:
                streak += 1
            else:
                break

        return streak

    def _find_most_active_day(self, sessions: List[Dict]) -> str:
        """Find the day of week when user is most active"""
        if not sessions:
            return "Unknown"

        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        day_counts = defaultdict(int)

        for session in sessions:
            timestamp = datetime.fromisoformat(session['timestamp'].replace('Z', '+00:00'))
            day_counts[timestamp.weekday()] += 1

        most_active_day_idx = max(day_counts.items(), key=lambda x: x[1])[0]
        return days[most_active_day_idx]

    def _calculate_consistency(self, sessions: List[Dict]) -> float:
        """Calculate study consistency score (0-1)"""
        if len(sessions) < 3:
            return 0.5

        # Calculate gaps between sessions
        timestamps = [datetime.fromisoformat(s['timestamp'].replace('Z', '+00:00'))
                      for s in sessions]
        timestamps.sort()

        gaps = [(timestamps[i + 1] - timestamps[i]).days for i in range(len(timestamps) - 1)]

        # Lower standard deviation of gaps = higher consistency
        if len(gaps) == 0:
            return 0.5

        avg_gap = np.mean(gaps)
        std_gap = np.std(gaps)

        if avg_gap == 0:
            return 1.0

        consistency = max(0, 1 - (std_gap / avg_gap))
        return min(1.0, consistency)

    def _calculate_trend_slope(self, values: List[float]) -> float:
        """Calculate trend slope using simple linear regression"""
        if len(values) < 2:
            return 0

        x = np.arange(len(values))
        y = np.array(values)

        # Simple linear regression
        x_mean = np.mean(x)
        y_mean = np.mean(y)

        numerator = np.sum((x - x_mean) * (y - y_mean))
        denominator = np.sum((x - x_mean) ** 2)

        if denominator == 0:
            return 0

        return numerator / denominator

    def _get_most_common(self, values: List, top: int = 3) -> List:
        """Get most common values from a list"""
        from collections import Counter
        return [item for item, count in Counter(values).most_common(top)]

    def _calculate_session_gaps(self, sessions: List[Dict]) -> List[int]:
        """Calculate gaps between sessions in days"""
        if len(sessions) < 2:
            return [0]

        timestamps = [datetime.fromisoformat(s['timestamp'].replace('Z', '+00:00'))
                      for s in sessions]
        timestamps.sort()

        gaps = [(timestamps[i + 1] - timestamps[i]).days for i in range(len(timestamps) - 1)]
        return gaps

    def export_analytics_report(self, user_id: str, format: str = 'json') -> Dict[str, Any]:
        """Export comprehensive analytics report for a user"""

        insights = self.generate_learning_insights(user_id)
        visualization = self.create_progress_visualization(user_id)

        report = {
            'user_id': user_id,
            'report_generated': datetime.now().isoformat(),
            'insights': insights,
            'visualization_data': visualization,
            'raw_data': {
                'sessions': self.user_sessions.get(user_id, []),
                'questions': self.question_analytics.get(user_id, []),
                'learning_curve': self.learning_curves.get(user_id, [])
            }
        }

        return report
