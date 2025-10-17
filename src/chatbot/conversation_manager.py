from typing import List, Dict, Any, Optional
import json
from datetime import datetime
from sentence_transformers import SentenceTransformer
import numpy as np
from transformers import pipeline


class ConversationMemory:
    """Advanced conversation memory system"""

    def __init__(self, max_history: int = 10):
        self.max_history = max_history
        self.conversation_history: List[Dict[str, Any]] = []
        self.context_embeddings = []
        self.sentence_model = SentenceTransformer('all-MiniLM-L6-v2')

    def add_exchange(self, user_input: str, ai_response: str, context: str = ""):
        """Add a conversation exchange to memory"""
        exchange = {
            "timestamp": datetime.now().isoformat(),
            "user_input": user_input,
            "ai_response": ai_response,
            "context": context,
            "embedding": self.sentence_model.encode(user_input + " " + context).tolist()
        }

        self.conversation_history.append(exchange)

        # Keep only recent history
        if len(self.conversation_history) > self.max_history:
            self.conversation_history.pop(0)

    def get_relevant_context(self, current_input: str, max_context: int = 3) -> str:
        """Retrieve relevant context from conversation history"""
        if not self.conversation_history:
            return ""

        # Get embedding for current input
        current_embedding = self.sentence_model.encode(current_input)

        # Calculate similarities
        similarities = []
        for exchange in self.conversation_history:
            similarity = np.dot(current_embedding, exchange['embedding'])
            similarities.append((similarity, exchange))

        # Sort by similarity and get top contexts
        similarities.sort(reverse=True, key=lambda x: x[0])

        relevant_context = []
        for similarity, exchange in similarities[:max_context]:
            if similarity > 0.3:  # Threshold for relevance
                relevant_context.append({
                    "previous_question": exchange['user_input'],
                    "previous_answer": exchange['ai_response'],
                    "context": exchange['context']
                })

        return relevant_context


class IntelligentChatbot:
    """Advanced AI chatbot with memory and reasoning"""

    def __init__(self):
        self.memory = ConversationMemory()
        self.qa_pipeline = pipeline(
            "question-answering",
            model="distilbert-base-cased-distilled-squad"
        )
        self.conversation_pipeline = pipeline(
            "text2text-generation",
            model="t5-small"
        )

    def generate_response(self, user_input: str, study_context: str = "") -> Dict[str, Any]:
        """Generate intelligent response with memory and context"""

        # Get relevant conversation history
        relevant_history = self.memory.get_relevant_context(user_input)

        # Build comprehensive context
        full_context = self._build_context(study_context, relevant_history)

        # Determine response strategy
        response_strategy = self._determine_strategy(user_input)

        # Generate response based on strategy
        if response_strategy == "factual_qa" and full_context:
            response = self._handle_factual_question(user_input, full_context)
        elif response_strategy == "clarification":
            response = self._handle_clarification(user_input, relevant_history)
        elif response_strategy == "study_guidance":
            response = self._handle_study_guidance(user_input, full_context)
        else:
            response = self._handle_general_conversation(user_input, full_context)

        # Add to memory
        self.memory.add_exchange(user_input, response['answer'], study_context)

        return response

    def _build_context(self, study_context: str, relevant_history: List[Dict]) -> str:
        """Build comprehensive context for response generation"""
        context_parts = []

        if study_context:
            context_parts.append(f"Study Material: {study_context}")

        if relevant_history:
            context_parts.append("Previous Conversation:")
            for hist in relevant_history:
                context_parts.append(f"Q: {hist['previous_question']}")
                context_parts.append(f"A: {hist['previous_answer']}")

        return "\n".join(context_parts)

    def _determine_strategy(self, user_input: str) -> str:
        """Determine the best response strategy"""
        user_lower = user_input.lower()

        # Question patterns
        if any(word in user_lower for word in ['what', 'how', 'why', 'when', 'where']):
            return "factual_qa"

        # Clarification patterns
        elif any(phrase in user_lower for phrase in ['can you explain', 'i don\'t understand', 'clarify']):
            return "clarification"

        # Study guidance patterns
        elif any(phrase in user_lower for phrase in ['how to study', 'help me learn', 'study tips']):
            return "study_guidance"

        else:
            return "general_conversation"

    def _handle_factual_question(self, question: str, context: str) -> Dict[str, Any]:
        """Handle factual questions using QA pipeline"""
        try:
            result = self.qa_pipeline(question=question, context=context)
            return {
                "answer": result['answer'],
                "confidence": result['score'],
                "strategy": "factual_qa",
                "sources": ["Study context analysis"]
            }
        except:
            return {
                "answer": f"I'd be happy to help with '{question}'. Could you provide more specific context?",
                "confidence": 0.5,
                "strategy": "factual_qa_fallback",
                "sources": ["General knowledge"]
            }

    def _handle_clarification(self, question: str, history: List[Dict]) -> Dict[str, Any]:
        """Handle requests for clarification"""
        if history:
            last_exchange = history[0]
            clarification = f"Let me clarify my previous answer about '{last_exchange['previous_question']}': {last_exchange['previous_answer']}\n\nRegarding your question '{question}', could you be more specific about what part needs clarification?"
        else:
            clarification = f"I'd be happy to clarify! Could you provide more details about what specifically you'd like me to explain regarding '{question}'?"

        return {
            "answer": clarification,
            "confidence": 0.8,
            "strategy": "clarification",
            "sources": ["Conversation history", "Contextual analysis"]
        }

    def _handle_study_guidance(self, question: str, context: str) -> Dict[str, Any]:
        """Handle study guidance and learning tips"""
        guidance_templates = [
            "For effective studying, I recommend: 1) Break the material into smaller sections, 2) Use active recall techniques, 3) Create your own questions about the content.",
            "To better understand this topic, try: 1) Summarizing key points in your own words, 2) Creating concept maps, 3) Teaching the material to someone else.",
            "Study strategies that work well: 1) Spaced repetition for long-term retention, 2) Interleaving different topics, 3) Regular self-testing."
        ]

        import random
        guidance = random.choice(guidance_templates)

        if context:
            guidance += f"\n\nBased on your study material, focus on understanding: {context[:200]}..."

        return {
            "answer": guidance,
            "confidence": 0.9,
            "strategy": "study_guidance",
            "sources": ["Educational best practices", "Learning science"]
        }

    def _handle_general_conversation(self, user_input: str, context: str) -> Dict[str, Any]:
        """Handle general conversational responses"""
        try:
            # Use T5 for general conversation
            prompt = f"conversation: {user_input}"
            if context:
                prompt += f" context: {context[:100]}"

            result = self.conversation_pipeline(prompt, max_length=100, do_sample=True)
            response = result[0]['generated_text']

            return {
                "answer": response,
                "confidence": 0.7,
                "strategy": "general_conversation",
                "sources": ["Conversational AI"]
            }
        except:
            return {
                "answer": f"That's interesting! Tell me more about '{user_input}' and how it relates to your studies.",
                "confidence": 0.6,
                "strategy": "general_conversation_fallback",
                "sources": ["Conversation fallback"]
            }
