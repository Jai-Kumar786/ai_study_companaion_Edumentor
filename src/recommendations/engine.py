import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from typing import Dict, List, Tuple, Any
import logging
from datetime import datetime, timedelta


class StudyRecommendationEngine:
    """Advanced recommendation engine for personalized learning paths"""

    def __init__(self):
        self.user_profiles = {}
        self.content_vectors = {}
        self.interaction_matrix = None
        self.content_similarity_matrix = None
        self.svd_model = None
        self.vectorizer = TfidfVectorizer(max_features=1000, stop_words='english')

    def update_user_profile(self, user_id: str, interactions: Dict[str, Any]):
        """Update user learning profile based on interactions"""

        if user_id not in self.user_profiles:
            self.user_profiles[user_id] = {
                'preferences': {
                    'topics': {},
                    'difficulty_levels': {},
                    'content_types': {},
                    'study_patterns': {}
                },
                'performance': {
                    'accuracy_scores': [],
                    'completion_rates': [],
                    'learning_velocity': 1.0
                },
                'behavior': {
                    'session_duration': [],
                    'question_types_preferred': [],
                    'time_of_day': [],
                    'study_frequency': 0
                }
            }

        profile = self.user_profiles[user_id]

        # Update topic preferences based on engagement
        for topic in interactions.get('topics_engaged', []):
            if topic in profile['preferences']['topics']:
                profile['preferences']['topics'][topic] += 1
            else:
                profile['preferences']['topics'][topic] = 1

        # Update performance metrics
        if 'accuracy' in interactions:
            profile['performance']['accuracy_scores'].append(interactions['accuracy'])
            # Keep only last 10 scores for recency
            profile['performance']['accuracy_scores'] = profile['performance']['accuracy_scores'][-10:]

        # Update learning velocity based on progress
        if 'completion_time' in interactions and 'expected_time' in interactions:
            velocity = interactions['expected_time'] / max(interactions['completion_time'], 1)
            profile['performance']['learning_velocity'] = velocity

        # Update behavioral patterns
        profile['behavior']['session_duration'].append(
            interactions.get('session_duration', 30)
        )
        profile['behavior']['session_duration'] = profile['behavior']['session_duration'][-20:]

        logging.info(f"Updated profile for user {user_id}")

    def build_content_similarity_matrix(self, content_data: List[Dict[str, Any]]):
        """Build content-based similarity matrix using TF-IDF and cosine similarity"""

        # Extract text features from content
        content_texts = []
        content_ids = []

        for content in content_data:
            # Combine title, summary, and topics into a single text
            text_features = []

            if 'title' in content:
                text_features.append(content['title'])
            if 'summary' in content:
                text_features.append(content['summary'])
            if 'topics' in content:
                text_features.extend(content['topics'])
            if 'keywords' in content:
                text_features.extend(content['keywords'])

            combined_text = ' '.join(text_features)
            content_texts.append(combined_text)
            content_ids.append(content['id'])

        # Create TF-IDF vectors
        tfidf_matrix = self.vectorizer.fit_transform(content_texts)

        # Calculate cosine similarity
        self.content_similarity_matrix = cosine_similarity(tfidf_matrix)
        self.content_ids = content_ids

        # Store content vectors for later use
        self.content_vectors = {
            content_ids[i]: tfidf_matrix[i].toarray().flatten()
            for i in range(len(content_ids))
        }

        logging.info(f"Built content similarity matrix for {len(content_data)} items")

    def collaborative_filtering_recommendations(self, user_id: str, n_recommendations: int = 5) -> List[Dict[str, Any]]:
        """Generate recommendations using collaborative filtering with SVD"""

        if self.interaction_matrix is None or self.svd_model is None:
            return self._fallback_recommendations(user_id, n_recommendations)

        try:
            # Get user index in the interaction matrix
            if user_id not in self.user_index_mapping:
                return self._fallback_recommendations(user_id, n_recommendations)

            user_idx = self.user_index_mapping[user_id]

            # Get user's latent factors from SVD
            user_factors = self.svd_model.components_[:, user_idx]

            # Calculate predicted ratings for all content
            predicted_ratings = np.dot(self.svd_model.components_.T, user_factors)

            # Get content items user hasn't interacted with
            user_interactions = set(self.get_user_interactions(user_id))

            recommendations = []
            for content_idx, rating in enumerate(predicted_ratings):
                content_id = self.content_index_mapping[content_idx]

                if content_id not in user_interactions:
                    recommendations.append({
                        'content_id': content_id,
                        'predicted_rating': float(rating),
                        'recommendation_type': 'collaborative_filtering'
                    })

            # Sort by predicted rating and return top N
            recommendations.sort(key=lambda x: x['predicted_rating'], reverse=True)
            return recommendations[:n_recommendations]

        except Exception as e:
            logging.error(f"Collaborative filtering error: {e}")
            return self._fallback_recommendations(user_id, n_recommendations)

    def content_based_recommendations(self, user_id: str, n_recommendations: int = 5) -> List[Dict[str, Any]]:
        """Generate recommendations based on content similarity and user preferences"""

        if user_id not in self.user_profiles:
            return self._fallback_recommendations(user_id, n_recommendations)

        user_profile = self.user_profiles[user_id]
        user_preferences = user_profile['preferences']

        # Create user preference vector based on topics
        user_vector = np.zeros(1000)  # Match TF-IDF feature size

        # Weight the user vector based on topic preferences
        topic_preferences = user_preferences.get('topics', {})
        if topic_preferences:
            # Create a text representation of user preferences
            preference_text = ' '.join([
                topic * count for topic, count in topic_preferences.items()
            ])

            try:
                preference_vector = self.vectorizer.transform([preference_text])
                user_vector = preference_vector.toarray().flatten()
            except:
                # If vectorizer not fitted or error, use fallback
                return self._fallback_recommendations(user_id, n_recommendations)

        recommendations = []

        # Calculate similarity with all content
        for content_id, content_vector in self.content_vectors.items():
            similarity = cosine_similarity([user_vector], [content_vector])[0][0]

            recommendations.append({
                'content_id': content_id,
                'similarity_score': float(similarity),
                'recommendation_type': 'content_based'
            })

        # Sort by similarity and return top N
        recommendations.sort(key=lambda x: x['similarity_score'], reverse=True)
        return recommendations[:n_recommendations]

    def hybrid_recommendations(self, user_id: str, n_recommendations: int = 10) -> List[Dict[str, Any]]:
        """Combine collaborative filtering and content-based recommendations"""

        # Get recommendations from both methods
        collab_recs = self.collaborative_filtering_recommendations(user_id, n_recommendations)
        content_recs = self.content_based_recommendations(user_id, n_recommendations)

        # Combine and weight the recommendations
        combined_recs = {}

        # Weight collaborative filtering recommendations
        for rec in collab_recs:
            content_id = rec['content_id']
            score = rec.get('predicted_rating', 0.5) * 0.6  # 60% weight

            combined_recs[content_id] = {
                'content_id': content_id,
                'hybrid_score': score,
                'collab_score': rec.get('predicted_rating', 0),
                'recommendation_type': 'hybrid'
            }

        # Weight content-based recommendations
        for rec in content_recs:
            content_id = rec['content_id']
            score = rec.get('similarity_score', 0.5) * 0.4  # 40% weight

            if content_id in combined_recs:
                combined_recs[content_id]['hybrid_score'] += score
                combined_recs[content_id]['content_score'] = rec.get('similarity_score', 0)
            else:
                combined_recs[content_id] = {
                    'content_id': content_id,
                    'hybrid_score': score,
                    'content_score': rec.get('similarity_score', 0),
                    'recommendation_type': 'hybrid'
                }

        # Sort and return top N
        final_recs = list(combined_recs.values())
        final_recs.sort(key=lambda x: x['hybrid_score'], reverse=True)

        return final_recs[:n_recommendations]

    def generate_learning_path(self, user_id: str, target_topics: List[str]) -> List[Dict[str, Any]]:
        """Generate a personalized learning path based on user profile and goals"""

        if user_id not in self.user_profiles:
            # Create basic learning path for new users
            return self._create_basic_learning_path(target_topics)

        user_profile = self.user_profiles[user_id]
        learning_velocity = user_profile['performance']['learning_velocity']
        avg_accuracy = np.mean(user_profile['performance']['accuracy_scores']) if user_profile['performance'][
            'accuracy_scores'] else 0.7

        learning_path = []

        for topic in target_topics:
            # Determine appropriate difficulty based on user performance
            if avg_accuracy > 0.8:
                difficulty = "advanced"
            elif avg_accuracy > 0.6:
                difficulty = "intermediate"
            else:
                difficulty = "beginner"

            # Estimate study time based on learning velocity
            base_time = 60  # minutes
            estimated_time = int(base_time / learning_velocity)

            path_step = {
                'topic': topic,
                'difficulty': difficulty,
                'estimated_time_minutes': estimated_time,
                'content_types': self._recommend_content_types(user_profile),
                'prerequisites': self._get_prerequisites(topic),
                'learning_objectives': self._generate_learning_objectives(topic, difficulty)
            }

            learning_path.append(path_step)

        return learning_path

    def _fallback_recommendations(self, user_id: str, n_recommendations: int) -> List[Dict[str, Any]]:
        """Provide basic recommendations when advanced methods fail"""

        # Return popular or trending content
        fallback_recs = [
            {
                'content_id': f'popular_{i}',
                'score': 0.7 - (i * 0.1),
                'recommendation_type': 'fallback_popular'
            }
            for i in range(n_recommendations)
        ]

        return fallback_recs

    def _recommend_content_types(self, user_profile: Dict) -> List[str]:
        """Recommend content types based on user behavior"""

        behavior = user_profile.get('behavior', {})
        avg_session = np.mean(behavior.get('session_duration', [30]))

        if avg_session > 60:
            return ['detailed_explanations', 'case_studies', 'practice_exercises']
        elif avg_session > 30:
            return ['summaries', 'examples', 'quick_quizzes']
        else:
            return ['key_points', 'flashcards', 'micro_lessons']

    def _get_prerequisites(self, topic: str) -> List[str]:
        """Get prerequisite topics for a given topic"""

        # Simple rule-based prerequisites (can be enhanced with a knowledge graph)
        prerequisites_map = {
            'machine_learning': ['statistics', 'linear_algebra'],
            'deep_learning': ['machine_learning', 'calculus'],
            'nlp': ['machine_learning', 'linguistics'],
            'computer_vision': ['deep_learning', 'image_processing']
        }

        return prerequisites_map.get(topic, [])

    def _generate_learning_objectives(self, topic: str, difficulty: str) -> List[str]:
        """Generate learning objectives based on topic and difficulty"""

        objectives_templates = {
            'beginner': [
                f"Understand basic concepts of {topic}",
                f"Identify key terminology in {topic}",
                f"Recognize common applications of {topic}"
            ],
            'intermediate': [
                f"Apply {topic} techniques to solve problems",
                f"Compare different approaches in {topic}",
                f"Analyze the effectiveness of {topic} methods"
            ],
            'advanced': [
                f"Design novel solutions using {topic}",
                f"Evaluate and optimize {topic} implementations",
                f"Research cutting-edge developments in {topic}"
            ]
        }

        return objectives_templates.get(difficulty, objectives_templates['beginner'])

    def get_user_insights(self, user_id: str) -> Dict[str, Any]:
        """Generate insights about user's learning patterns and progress"""

        if user_id not in self.user_profiles:
            return {"message": "No profile data available"}

        profile = self.user_profiles[user_id]

        # Calculate insights
        insights = {
            'learning_summary': {
                'total_interactions': sum(profile['preferences']['topics'].values()),
                'favorite_topics': sorted(
                    profile['preferences']['topics'].items(),
                    key=lambda x: x[1],
                    reverse=True
                )[:3],
                'average_accuracy': np.mean(profile['performance']['accuracy_scores']) if profile['performance'][
                    'accuracy_scores'] else 0,
                'learning_velocity': profile['performance']['learning_velocity']
            },
            'study_patterns': {
                'average_session_duration': np.mean(profile['behavior']['session_duration']) if profile['behavior'][
                    'session_duration'] else 0,
                'consistency_score': self._calculate_consistency_score(profile),
                'optimal_study_time': self._suggest_optimal_study_time(profile)
            },
            'recommendations': {
                'suggested_improvements': self._generate_improvement_suggestions(profile),
                'next_topics': self._suggest_next_topics(profile)
            }
        }

        return insights

    def _calculate_consistency_score(self, profile: Dict) -> float:
        """Calculate how consistent the user's study patterns are"""

        session_durations = profile['behavior']['session_duration']
        if len(session_durations) < 3:
            return 0.5

        # Lower standard deviation = higher consistency
        std_dev = np.std(session_durations)
        mean_duration = np.mean(session_durations)

        if mean_duration == 0:
            return 0.5

        coefficient_of_variation = std_dev / mean_duration
        consistency_score = max(0, 1 - coefficient_of_variation)

        return min(1.0, consistency_score)

    def _suggest_optimal_study_time(self, profile: Dict) -> int:
        """Suggest optimal study session duration based on user patterns"""

        session_durations = profile['behavior']['session_duration']
        accuracy_scores = profile['performance']['accuracy_scores']

        if len(session_durations) < 3 or len(accuracy_scores) < 3:
            return 45  # Default suggestion

        # Find correlation between session duration and accuracy
        # (Simplified approach - in production, use more sophisticated analysis)
        avg_duration = np.mean(session_durations[-5:])  # Recent sessions

        if avg_duration > 90:
            return 60  # Suggest shorter sessions if currently too long
        elif avg_duration < 20:
            return 30  # Suggest longer sessions if currently too short
        else:
            return int(avg_duration)  # Current duration seems optimal

    def _generate_improvement_suggestions(self, profile: Dict) -> List[str]:
        """Generate personalized improvement suggestions"""

        suggestions = []

        # Analyze accuracy trends
        accuracy_scores = profile['performance']['accuracy_scores']
        if accuracy_scores and np.mean(accuracy_scores) < 0.6:
            suggestions.append("Consider reviewing fundamental concepts before advanced topics")

        # Analyze session patterns
        session_durations = profile['behavior']['session_duration']
        if session_durations and np.mean(session_durations) < 20:
            suggestions.append("Try longer study sessions for better retention")

        # Analyze consistency
        consistency = self._calculate_consistency_score(profile)
        if consistency < 0.5:
            suggestions.append("Maintain more consistent study schedule for better results")

        # Learning velocity analysis
        if profile['performance']['learning_velocity'] < 0.7:
            suggestions.append("Break down complex topics into smaller, manageable parts")

        return suggestions if suggestions else ["Keep up the great work! Your learning patterns look good."]

    def _suggest_next_topics(self, profile: Dict) -> List[str]:
        """Suggest next topics based on user's current interests and progress"""

        current_topics = profile['preferences']['topics']
        if not current_topics:
            return ['introduction_to_ai', 'basic_statistics', 'programming_fundamentals']

        # Get most engaged topics
        top_topics = sorted(current_topics.items(), key=lambda x: x[1], reverse=True)[:3]

        next_topics = []
        for topic, _ in top_topics:
            # Simple rule-based next topic suggestions
            if 'basic' in topic or 'introduction' in topic:
                next_topics.append(f"intermediate_{topic}")
            elif 'statistics' in topic:
                next_topics.append('machine_learning')
            elif 'machine_learning' in topic:
                next_topics.append('deep_learning')

        return next_topics[:5] if next_topics else ['advanced_concepts', 'specialized_applications']
