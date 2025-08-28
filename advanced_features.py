#!/usr/bin/env python3
"""
Advanced Features for Adaptive AI Chatbot
- Enhanced mood detection
- Context awareness
- Conversation summarization
- Advanced personality modeling
"""

import re
from typing import Dict, List, Any, Tuple
from collections import deque
from textblob import TextBlob
import json
from datetime import datetime, timedelta


class ConversationSummarizer:
    """Summarizes conversations to maintain context"""
    
    def __init__(self, max_history: int = 10):
        self.max_history = max_history
        self.conversation_buffer = deque(maxlen=max_history)
    
    def add_exchange(self, user_message: str, bot_response: str):
        """Add a conversation exchange to the buffer"""
        self.conversation_buffer.append({
            'user': user_message,
            'bot': bot_response,
            'timestamp': datetime.now().isoformat()
        })
    
    def get_context_summary(self) -> str:
        """Generate a summary of recent conversation context"""
        if not self.conversation_buffer:
            return "No previous conversation context."
        
        # Extract key topics and themes
        all_messages = []
        for exchange in self.conversation_buffer:
            all_messages.extend([exchange['user'], exchange['bot']])
        
        combined_text = ' '.join(all_messages)
        
        # Simple keyword extraction for context
        words = combined_text.lower().split()
        word_freq = {}
        for word in words:
            if len(word) > 4:  # Only meaningful words
                word_freq[word] = word_freq.get(word, 0) + 1
        
        # Get top keywords
        top_keywords = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)[:5]
        keywords = [word for word, _ in top_keywords]
        
        if keywords:
            return f"Recent discussion has focused on: {', '.join(keywords)}"
        else:
            return "General conversation ongoing."
    
    def get_conversation_flow(self) -> List[str]:
        """Get the flow of recent conversation for context"""
        return [f"User: {ex['user'][:50]}... Bot: {ex['bot'][:50]}..." 
                for ex in list(self.conversation_buffer)[-3:]]


class AdvancedMoodDetector:
    """Enhanced mood detection with more sophisticated analysis"""
    
    def __init__(self):
        self.mood_patterns = {
            'excited': {
                'keywords': ['amazing', 'fantastic', 'awesome', 'incredible', 'wonderful'],
                'patterns': [r'!{2,}', r'\b(wow|omg|yes)\b'],
                'punctuation_weight': 0.3
            },
            'frustrated': {
                'keywords': ['annoying', 'frustrating', 'hate', 'terrible', 'awful'],
                'patterns': [r'ugh+', r'argh+', r'damn'],
                'punctuation_weight': 0.2
            },
            'curious': {
                'keywords': ['wonder', 'curious', 'interesting', 'how', 'why'],
                'patterns': [r'\?{1,}', r'\b(what|how|why|when|where)\b'],
                'punctuation_weight': 0.4
            },
            'confident': {
                'keywords': ['definitely', 'certainly', 'absolutely', 'sure', 'know'],
                'patterns': [r'\b(obviously|clearly|definitely)\b'],
                'punctuation_weight': 0.1
            },
            'uncertain': {
                'keywords': ['maybe', 'perhaps', 'might', 'possibly', 'unsure'],
                'patterns': [r'\b(maybe|perhaps|i think|not sure)\b'],
                'punctuation_weight': 0.1
            },
            'analytical': {
                'keywords': ['analyze', 'consider', 'evaluate', 'examine', 'assess'],
                'patterns': [r'\b(because|therefore|however|thus)\b'],
                'punctuation_weight': 0.0
            }
        }
    
    def detect_mood(self, text: str) -> Dict[str, float]:
        """Detect mood with confidence scores"""
        text_lower = text.lower()
        mood_scores = {}
        
        for mood, indicators in self.mood_patterns.items():
            score = 0.0
            
            # Keyword matching
            keyword_matches = sum(1 for keyword in indicators['keywords'] 
                                if keyword in text_lower)
            score += keyword_matches * 0.4
            
            # Pattern matching
            pattern_matches = sum(1 for pattern in indicators['patterns'] 
                                if re.search(pattern, text_lower))
            score += pattern_matches * 0.3
            
            # Punctuation analysis
            if mood == 'excited':
                exclamation_count = text.count('!')
                score += min(exclamation_count * indicators['punctuation_weight'], 0.5)
            elif mood == 'curious':
                question_count = text.count('?')
                score += min(question_count * indicators['punctuation_weight'], 0.4)
            
            # Sentiment analysis boost
            blob = TextBlob(text)
            sentiment = blob.sentiment.polarity
            
            if mood == 'excited' and sentiment > 0.3:
                score += 0.2
            elif mood == 'frustrated' and sentiment < -0.3:
                score += 0.2
            
            # Normalize score
            mood_scores[mood] = min(score, 1.0)
        
        return mood_scores
    
    def get_dominant_mood(self, text: str) -> Tuple[str, float]:
        """Get the dominant mood and its confidence"""
        mood_scores = self.detect_mood(text)
        if not mood_scores:
            return 'neutral', 0.0
        
        dominant_mood = max(mood_scores.items(), key=lambda x: x[1])
        return dominant_mood


class ContextAwareResponseGenerator:
    """Generates responses with enhanced context awareness"""
    
    def __init__(self, chatbot_instance):
        self.chatbot = chatbot_instance
        self.summarizer = ConversationSummarizer()
        self.mood_detector = AdvancedMoodDetector()
        
        # Context-aware response templates
        self.contextual_templates = {
            'continuation': [
                "Building on what we were discussing, {}",
                "Continuing from our earlier point, {}",
                "Following up on that topic, {}",
            ],
            'mood_shift': [
                "I notice a change in your tone. {}",
                "Your mood seems different now. {}",
                "I can sense you're feeling differently about this. {}",
            ],
            'topic_shift': [
                "Interesting shift in our conversation. {}",
                "I see we're moving to a new topic. {}",
                "That's a different direction from what we were discussing. {}",
            ]
        }
    
    def generate_contextual_response(self, user_message: str, 
                                   conversation_history: List[Dict]) -> str:
        """Generate response with full context awareness"""
        
        # Detect current mood
        current_mood, mood_confidence = self.mood_detector.get_dominant_mood(user_message)
        
        # Get conversation context
        context_summary = self.summarizer.get_context_summary()
        
        # Determine response strategy
        response_strategy = self._determine_response_strategy(
            user_message, current_mood, conversation_history
        )
        
        # Generate base response using existing method
        base_response = self.chatbot._generate_adaptive_response(user_message)
        
        # Enhance response with context
        if response_strategy == 'continuation':
            template = self.contextual_templates['continuation']
        elif response_strategy == 'mood_shift':
            template = self.contextual_templates['mood_shift']
        elif response_strategy == 'topic_shift':
            template = self.contextual_templates['topic_shift']
        else:
            return base_response
        
        # Apply contextual template
        import random
        contextual_intro = random.choice(template).format("")
        
        # Combine with personality-adapted response
        final_response = f"{contextual_intro} {base_response}"
        
        # Add mood-specific enhancements
        final_response = self._add_mood_specific_touches(final_response, current_mood)
        
        return final_response.strip()
    
    def _determine_response_strategy(self, user_message: str, current_mood: str,
                                   conversation_history: List[Dict]) -> str:
        """Determine the best response strategy based on context"""
        
        if len(conversation_history) < 2:
            return 'standard'
        
        # Get last mood if available
        last_exchange = conversation_history[-1] if conversation_history else {}
        last_user_message = last_exchange.get('user_message', '')
        
        if last_user_message:
            last_mood, _ = self.mood_detector.get_dominant_mood(last_user_message)
            
            # Check for mood shift
            if current_mood != last_mood and current_mood != 'neutral':
                return 'mood_shift'
        
        # Check for topic continuation vs shift
        current_topics = set(self.chatbot._extract_topics(user_message))
        last_topics = set(self.chatbot._extract_topics(last_user_message)) if last_user_message else set()
        
        if current_topics and last_topics:
            topic_overlap = len(current_topics & last_topics) / len(current_topics | last_topics)
            
            if topic_overlap > 0.5:
                return 'continuation'
            elif topic_overlap < 0.2:
                return 'topic_shift'
        
        return 'standard'
    
    def _add_mood_specific_touches(self, response: str, mood: str) -> str:
        """Add mood-specific touches to the response"""
        
        mood_enhancements = {
            'excited': lambda r: r + " I can feel your enthusiasm!",
            'frustrated': lambda r: r + " I understand this is challenging.",
            'curious': lambda r: r + " I love your curiosity!",
            'confident': lambda r: r + " Your confidence is clear.",
            'uncertain': lambda r: r + " It's okay to be unsure sometimes.",
            'analytical': lambda r: r + " I appreciate your thoughtful approach."
        }
        
        enhancement_func = mood_enhancements.get(mood)
        if enhancement_func and len(response.split()) < 30:  # Only for shorter responses
            return enhancement_func(response)
        
        return response


class PersonalityMirroring:
    """Advanced personality mirroring and adaptation"""
    
    def __init__(self):
        self.personality_indicators = {
            'communication_patterns': {
                'question_frequency': 0.0,
                'exclamation_usage': 0.0,
                'sentence_length_preference': 0.0,
                'formality_level': 0.0
            },
            'response_preferences': {
                'detail_level': 0.0,  # Brief vs detailed responses
                'enthusiasm_level': 0.0,
                'supportiveness': 0.0,
                'directness': 0.0
            },
            'conversational_habits': {
                'topic_persistence': 0.0,
                'personal_sharing': 0.0,
                'humor_appreciation': 0.0
            }
        }
    
    def analyze_user_patterns(self, messages: List[str]) -> Dict[str, float]:
        """Analyze patterns in user's communication style"""
        if not messages:
            return {}
        
        total_messages = len(messages)
        combined_text = ' '.join(messages)
        
        # Question frequency
        question_count = sum(msg.count('?') for msg in messages)
        question_freq = question_count / total_messages
        
        # Exclamation usage
        exclamation_count = sum(msg.count('!') for msg in messages)
        exclamation_freq = exclamation_count / total_messages
        
        # Average sentence length
        word_count = len(combined_text.split())
        avg_length = word_count / total_messages
        
        # Formality indicators
        formal_words = ['however', 'therefore', 'furthermore', 'consequently']
        informal_words = ['yeah', 'cool', 'awesome', 'stuff', 'kinda']
        
        formal_count = sum(1 for word in formal_words if word in combined_text.lower())
        informal_count = sum(1 for word in informal_words if word in combined_text.lower())
        
        formality = (formal_count - informal_count) / max(total_messages, 1)
        
        return {
            'question_frequency': min(question_freq, 1.0),
            'exclamation_usage': min(exclamation_freq, 1.0),
            'avg_message_length': min(avg_length / 20.0, 1.0),  # Normalize to 0-1
            'formality_level': max(-1.0, min(formality, 1.0))
        }
    
    def adapt_response_style(self, base_response: str, user_patterns: Dict[str, float]) -> str:
        """Adapt response style to mirror user's communication patterns"""
        
        adapted_response = base_response
        
        # Mirror formality level
        formality = user_patterns.get('formality_level', 0.0)
        if formality > 0.3:
            # Make more formal
            adapted_response = self._increase_formality(adapted_response)
        elif formality < -0.3:
            # Make more casual
            adapted_response = self._increase_casualness(adapted_response)
        
        # Mirror enthusiasm level
        enthusiasm = user_patterns.get('exclamation_usage', 0.0)
        if enthusiasm > 0.2 and not adapted_response.endswith('!'):
            if '.' in adapted_response:
                adapted_response = adapted_response.replace('.', '!')
        
        # Mirror question engagement
        question_freq = user_patterns.get('question_frequency', 0.0)
        if question_freq > 0.3 and '?' not in adapted_response:
            adapted_response += " What do you think?"
        
        return adapted_response
    
    def _increase_formality(self, text: str) -> str:
        """Make text more formal"""
        replacements = {
            'cool': 'interesting',
            'awesome': 'excellent',
            'yeah': 'yes',
            'kinda': 'somewhat',
            'stuff': 'things'
        }
        
        for informal, formal in replacements.items():
            text = text.replace(informal, formal)
        
        return text
    
    def _increase_casualness(self, text: str) -> str:
        """Make text more casual"""
        replacements = {
            'excellent': 'awesome',
            'interesting': 'cool',
            'yes': 'yeah',
            'somewhat': 'kinda',
            'things': 'stuff'
        }
        
        for formal, casual in replacements.items():
            text = text.replace(formal, casual)
        
        return text
