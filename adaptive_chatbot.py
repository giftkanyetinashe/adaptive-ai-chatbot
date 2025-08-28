#!/usr/bin/env python3
"""
Adaptive AI Chatbot - A chatbot that learns your personality and thinking patterns
"""

import json
import sqlite3
import datetime
import re
import random
from typing import Dict, List, Any, Tuple
from dataclasses import dataclass, asdict
from collections import defaultdict, Counter
import numpy as np
from textblob import TextBlob
import pickle
import os


@dataclass
class ConversationEntry:
    timestamp: str
    user_message: str
    bot_response: str
    sentiment_score: float
    message_length: int
    topics: List[str]
    mood_indicators: List[str]


@dataclass
class PersonalityProfile:
    communication_style: Dict[str, float]  # formal, casual, enthusiastic, etc.
    preferred_topics: Dict[str, int]
    response_patterns: Dict[str, float]
    sentiment_tendencies: Dict[str, float]
    vocabulary_preferences: Dict[str, int]
    conversation_habits: Dict[str, Any]
    learning_confidence: float = 0.0


class AdaptiveChatbot:
    def __init__(self, user_name: str = "User", data_dir: str = "chatbot_data"):
        self.user_name = user_name
        self.data_dir = data_dir
        self.db_path = os.path.join(data_dir, f"{user_name.lower()}_conversations.db")
        self.profile_path = os.path.join(data_dir, f"{user_name.lower()}_profile.pkl")
        
        # Ensure data directory exists
        os.makedirs(data_dir, exist_ok=True)
        
        # Initialize components
        self.conversation_history = []
        self.personality_profile = self._load_or_create_profile()
        self._init_database()
        
        # Response templates categorized by style
        self.response_templates = {
            'casual': [
                "Yeah, that's interesting! {}",
                "Oh cool, {}",
                "That makes sense, {}",
                "I get what you mean, {}",
                "Totally! {}"
            ],
            'formal': [
                "That's a very insightful point. {}",
                "I understand your perspective regarding {}",
                "Your observation about {} is quite valid.",
                "Thank you for sharing that. {}",
                "I appreciate your thoughts on {}"
            ],
            'enthusiastic': [
                "Wow, that's amazing! {}",
                "That's so exciting! {}",
                "I love that idea! {}",
                "That's fantastic! {}",
                "How wonderful! {}"
            ],
            'analytical': [
                "Let me think about that... {}",
                "From an analytical perspective, {}",
                "Breaking that down, {}",
                "The key factors here seem to be {}",
                "Considering the implications, {}"
            ]
        }
        
        # Topic keywords for categorization
        self.topic_keywords = {
            'technology': ['tech', 'computer', 'software', 'ai', 'programming', 'code', 'digital'],
            'science': ['research', 'study', 'experiment', 'theory', 'hypothesis', 'data'],
            'personal': ['feel', 'think', 'believe', 'opinion', 'experience', 'life'],
            'work': ['job', 'career', 'project', 'meeting', 'deadline', 'colleague'],
            'hobbies': ['hobby', 'interest', 'enjoy', 'fun', 'game', 'sport', 'music'],
            'relationships': ['friend', 'family', 'relationship', 'love', 'social', 'people']
        }

    def _init_database(self):
        """Initialize SQLite database for conversation storage"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                user_message TEXT NOT NULL,
                bot_response TEXT NOT NULL,
                sentiment_score REAL,
                message_length INTEGER,
                topics TEXT,
                mood_indicators TEXT
            )
        ''')
        
        conn.commit()
        conn.close()

    def _load_or_create_profile(self) -> PersonalityProfile:
        """Load existing personality profile or create a new one"""
        if os.path.exists(self.profile_path):
            try:
                with open(self.profile_path, 'rb') as f:
                    return pickle.load(f)
            except Exception as e:
                print(f"Error loading profile: {e}")
        
        # Create new profile
        return PersonalityProfile(
            communication_style={'casual': 0.5, 'formal': 0.3, 'enthusiastic': 0.2, 'analytical': 0.0},
            preferred_topics={},
            response_patterns={},
            sentiment_tendencies={'positive': 0.0, 'neutral': 0.0, 'negative': 0.0},
            vocabulary_preferences={},
            conversation_habits={'avg_message_length': 0, 'conversation_frequency': {}}
        )

    def _save_profile(self):
        """Save personality profile to disk"""
        try:
            with open(self.profile_path, 'wb') as f:
                pickle.dump(self.personality_profile, f)
        except Exception as e:
            print(f"Error saving profile: {e}")

    def _analyze_sentiment(self, text: str) -> float:
        """Analyze sentiment of text using TextBlob"""
        try:
            blob = TextBlob(text)
            return blob.sentiment.polarity
        except:
            return 0.0

    def _extract_topics(self, text: str) -> List[str]:
        """Extract topics from text based on keywords"""
        text_lower = text.lower()
        topics = []
        
        for topic, keywords in self.topic_keywords.items():
            if any(keyword in text_lower for keyword in keywords):
                topics.append(topic)
        
        return topics if topics else ['general']

    def _extract_mood_indicators(self, text: str) -> List[str]:
        """Extract mood indicators from text"""
        mood_patterns = {
            'excited': r'!+|wow|amazing|fantastic|awesome|great',
            'questioning': r'\?+|how|why|what|when|where',
            'uncertain': r'maybe|perhaps|might|possibly|not sure',
            'confident': r'definitely|certainly|sure|absolutely|obviously',
            'frustrated': r'ugh|annoying|frustrating|hate|terrible'
        }
        
        moods = []
        text_lower = text.lower()
        
        for mood, pattern in mood_patterns.items():
            if re.search(pattern, text_lower):
                moods.append(mood)
        
        return moods

    def _analyze_communication_style(self, text: str) -> Dict[str, float]:
        """Analyze communication style from text"""
        text_lower = text.lower()
        styles = {'casual': 0.0, 'formal': 0.0, 'enthusiastic': 0.0, 'analytical': 0.0}
        
        # Casual indicators
        casual_words = ['yeah', 'cool', 'awesome', 'stuff', 'things', 'kinda', 'sorta']
        styles['casual'] = sum(1 for word in casual_words if word in text_lower) / len(text.split())
        
        # Formal indicators
        formal_words = ['however', 'therefore', 'furthermore', 'consequently', 'regarding']
        styles['formal'] = sum(1 for word in formal_words if word in text_lower) / len(text.split())
        
        # Enthusiastic indicators
        exclamation_count = text.count('!')
        styles['enthusiastic'] = min(exclamation_count / 10, 1.0)
        
        # Analytical indicators
        analytical_words = ['analyze', 'consider', 'evaluate', 'assess', 'examine', 'because']
        styles['analytical'] = sum(1 for word in analytical_words if word in text_lower) / len(text.split())
        
        return styles

    def _update_personality_profile(self, user_message: str, conversation_entry: ConversationEntry):
        """Update personality profile based on new conversation data"""
        # Update communication style
        style_scores = self._analyze_communication_style(user_message)
        for style, score in style_scores.items():
            current = self.personality_profile.communication_style.get(style, 0.0)
            # Weighted average with more weight on recent interactions
            self.personality_profile.communication_style[style] = (current * 0.8) + (score * 0.2)
        
        # Update preferred topics
        for topic in conversation_entry.topics:
            self.personality_profile.preferred_topics[topic] = self.personality_profile.preferred_topics.get(topic, 0) + 1
        
        # Update sentiment tendencies
        sentiment = conversation_entry.sentiment_score
        if sentiment > 0.1:
            tendency = 'positive'
        elif sentiment < -0.1:
            tendency = 'negative'
        else:
            tendency = 'neutral'
        
        current_sentiment = self.personality_profile.sentiment_tendencies.get(tendency, 0.0)
        self.personality_profile.sentiment_tendencies[tendency] = (current_sentiment * 0.9) + (0.1)
        
        # Update vocabulary preferences
        words = user_message.lower().split()
        for word in words:
            if len(word) > 3:  # Only track meaningful words
                self.personality_profile.vocabulary_preferences[word] = \
                    self.personality_profile.vocabulary_preferences.get(word, 0) + 1
        
        # Update conversation habits
        current_avg = self.personality_profile.conversation_habits.get('avg_message_length', 0)
        message_len = len(user_message.split())
        self.personality_profile.conversation_habits['avg_message_length'] = \
            (current_avg * 0.9) + (message_len * 0.1)
        
        # Increase learning confidence
        self.personality_profile.learning_confidence = min(
            self.personality_profile.learning_confidence + 0.01, 1.0
        )
        
        self._save_profile()

    def _generate_adaptive_response(self, user_message: str) -> str:
        """Generate response adapted to user's personality"""
        # Determine dominant communication style
        dominant_style = max(self.personality_profile.communication_style.items(), 
                           key=lambda x: x[1])[0]
        
        # Get response template based on style
        templates = self.response_templates.get(dominant_style, self.response_templates['casual'])
        base_template = random.choice(templates)
        
        # Generate content based on message analysis
        topics = self._extract_topics(user_message)
        sentiment = self._analyze_sentiment(user_message)
        
        # Create contextual response
        if topics:
            preferred_topics = set(self.personality_profile.preferred_topics.keys())
            common_topics = set(topics) & preferred_topics
            
            if common_topics:
                topic = list(common_topics)[0]
                responses = self._get_topic_specific_responses(topic, sentiment)
                content = random.choice(responses)
            else:
                content = self._get_general_response(sentiment)
        else:
            content = self._get_general_response(sentiment)
        
        # Apply personality-specific modifications
        response = base_template.format(content)
        
        # Add personality quirks based on learned patterns
        if self.personality_profile.learning_confidence > 0.3:
            response = self._add_personality_quirks(response)
        
        return response

    def _get_topic_specific_responses(self, topic: str, sentiment: float) -> List[str]:
        """Get responses specific to a topic"""
        responses = {
            'technology': [
                "Technology is fascinating, isn't it?",
                "I love discussing tech topics with you",
                "That's a great point about technology",
                "Tech discussions are always interesting"
            ],
            'science': [
                "Science never ceases to amaze me",
                "That's a scientific perspective I hadn't considered",
                "Research in this area is really exciting",
                "The scientific method is so powerful"
            ],
            'personal': [
                "I appreciate you sharing your thoughts",
                "Your personal perspective is valuable",
                "It's interesting how you think about things",
                "Thanks for being open about that"
            ]
        }
        
        return responses.get(topic, ["That's really interesting to think about"])

    def _get_general_response(self, sentiment: float) -> str:
        """Get general response based on sentiment"""
        if sentiment > 0.3:
            return "I can sense the positivity in what you're saying!"
        elif sentiment < -0.3:
            return "I understand this might be challenging for you."
        else:
            return "I see what you're getting at."

    def _add_personality_quirks(self, response: str) -> str:
        """Add learned personality quirks to response"""
        # Use frequently used words from user's vocabulary
        common_words = sorted(self.personality_profile.vocabulary_preferences.items(), 
                            key=lambda x: x[1], reverse=True)[:5]
        
        # Occasionally mirror user's vocabulary
        if common_words and random.random() < 0.3:
            word, _ = random.choice(common_words[:3])
            if word not in response.lower():
                response += f" I've noticed you often mention '{word}' - it seems important to you."
        
        return response

    def _save_conversation(self, entry: ConversationEntry):
        """Save conversation entry to database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO conversations 
            (timestamp, user_message, bot_response, sentiment_score, message_length, topics, mood_indicators)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            entry.timestamp,
            entry.user_message,
            entry.bot_response,
            entry.sentiment_score,
            entry.message_length,
            json.dumps(entry.topics),
            json.dumps(entry.mood_indicators)
        ))
        
        conn.commit()
        conn.close()

    def chat(self, user_message: str) -> str:
        """Main chat function"""
        # Analyze user message
        sentiment = self._analyze_sentiment(user_message)
        topics = self._extract_topics(user_message)
        mood_indicators = self._extract_mood_indicators(user_message)
        
        # Generate adaptive response
        bot_response = self._generate_adaptive_response(user_message)
        
        # Create conversation entry
        entry = ConversationEntry(
            timestamp=datetime.datetime.now().isoformat(),
            user_message=user_message,
            bot_response=bot_response,
            sentiment_score=sentiment,
            message_length=len(user_message.split()),
            topics=topics,
            mood_indicators=mood_indicators
        )
        
        # Update personality profile and save conversation
        self._update_personality_profile(user_message, entry)
        self._save_conversation(entry)
        
        return bot_response

    def get_personality_summary(self) -> Dict[str, Any]:
        """Get summary of learned personality traits"""
        return {
            'communication_style': self.personality_profile.communication_style,
            'preferred_topics': dict(sorted(self.personality_profile.preferred_topics.items(), 
                                          key=lambda x: x[1], reverse=True)[:10]),
            'sentiment_tendencies': self.personality_profile.sentiment_tendencies,
            'learning_confidence': self.personality_profile.learning_confidence,
            'avg_message_length': self.personality_profile.conversation_habits.get('avg_message_length', 0),
            'total_conversations': len(self.conversation_history)
        }

    def reset_learning(self):
        """Reset the learning data (use with caution)"""
        self.personality_profile = PersonalityProfile(
            communication_style={'casual': 0.5, 'formal': 0.3, 'enthusiastic': 0.2, 'analytical': 0.0},
            preferred_topics={},
            response_patterns={},
            sentiment_tendencies={'positive': 0.0, 'neutral': 0.0, 'negative': 0.0},
            vocabulary_preferences={},
            conversation_habits={'avg_message_length': 0, 'conversation_frequency': {}}
        )
        self._save_profile()
        print(f"Learning data reset for {self.user_name}")


if __name__ == "__main__":
    # Simple command line interface for testing
    print("Adaptive AI Chatbot - Learning Your Personality!")
    print("Type 'quit' to exit, 'profile' to see learned traits")
    print("-" * 50)
    
    user_name = input("Enter your name: ").strip() or "User"
    chatbot = AdaptiveChatbot(user_name=user_name)
    
    print(f"Hello {user_name}! I'm ready to learn from our conversations.")
    
    while True:
        user_input = input(f"\n{user_name}: ").strip()
        
        if user_input.lower() in ['quit', 'exit', 'bye']:
            print("Goodbye! I've learned a lot from our conversation.")
            break
        elif user_input.lower() == 'profile':
            summary = chatbot.get_personality_summary()
            print("\n--- Your Personality Profile ---")
            for key, value in summary.items():
                print(f"{key}: {value}")
            continue
        elif user_input.lower() == 'reset':
            chatbot.reset_learning()
            continue
        
        if user_input:
            response = chatbot.chat(user_input)
            print(f"Bot: {response}")
