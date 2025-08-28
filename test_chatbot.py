#!/usr/bin/env python3
"""
Comprehensive Test Suite for Adaptive AI Chatbot
"""

import unittest
import tempfile
import os
import shutil
from adaptive_chatbot import AdaptiveChatbot, PersonalityProfile, ConversationEntry
from advanced_features import (
    ConversationSummarizer, AdvancedMoodDetector, 
    ContextAwareResponseGenerator, PersonalityMirroring
)


class TestAdaptiveChatbot(unittest.TestCase):
    """Test the main AdaptiveChatbot class"""
    
    def setUp(self):
        """Set up test environment"""
        self.temp_dir = tempfile.mkdtemp()
        self.chatbot = AdaptiveChatbot(user_name="TestUser", data_dir=self.temp_dir)
    
    def tearDown(self):
        """Clean up test environment"""
        shutil.rmtree(self.temp_dir)
    
    def test_initialization(self):
        """Test chatbot initialization"""
        self.assertEqual(self.chatbot.user_name, "TestUser")
        self.assertIsInstance(self.chatbot.personality_profile, PersonalityProfile)
        self.assertTrue(os.path.exists(self.chatbot.db_path))
    
    def test_sentiment_analysis(self):
        """Test sentiment analysis"""
        positive_text = "I love this amazing technology!"
        negative_text = "I hate this terrible software."
        neutral_text = "The weather is okay today."
        
        pos_sentiment = self.chatbot._analyze_sentiment(positive_text)
        neg_sentiment = self.chatbot._analyze_sentiment(negative_text)
        neu_sentiment = self.chatbot._analyze_sentiment(neutral_text)
        
        self.assertGreater(pos_sentiment, 0)
        self.assertLess(neg_sentiment, 0)
        self.assertAlmostEqual(neu_sentiment, 0, delta=0.3)
    
    def test_topic_extraction(self):
        """Test topic extraction"""
        tech_message = "I love programming and coding with Python"
        topics = self.chatbot._extract_topics(tech_message)
        self.assertIn('technology', topics)
        
        general_message = "Hello there"
        topics = self.chatbot._extract_topics(general_message)
        self.assertIn('general', topics)
    
    def test_mood_indicators(self):
        """Test mood indicator extraction"""
        excited_message = "Wow! This is amazing!!!"
        moods = self.chatbot._extract_mood_indicators(excited_message)
        self.assertIn('excited', moods)
        
        questioning_message = "How does this work? Why is it like this?"
        moods = self.chatbot._extract_mood_indicators(questioning_message)
        self.assertIn('questioning', moods)
    
    def test_communication_style_analysis(self):
        """Test communication style analysis"""
        casual_message = "Yeah, that's cool stuff!"
        styles = self.chatbot._analyze_communication_style(casual_message)
        self.assertGreater(styles['casual'], 0)
        
        formal_message = "However, I believe this requires further consideration."
        styles = self.chatbot._analyze_communication_style(formal_message)
        self.assertGreater(styles['formal'], 0)
    
    def test_chat_functionality(self):
        """Test basic chat functionality"""
        user_message = "Hello, how are you today?"
        response = self.chatbot.chat(user_message)
        
        self.assertIsInstance(response, str)
        self.assertGreater(len(response), 0)
        
        # Check if conversation was saved
        summary = self.chatbot.get_personality_summary()
        self.assertGreater(summary['learning_confidence'], 0)
    
    def test_personality_learning(self):
        """Test personality learning over multiple interactions"""
        messages = [
            "I love technology and programming!",
            "Coding is awesome and exciting!",
            "Software development is fantastic!"
        ]
        
        for message in messages:
            self.chatbot.chat(message)
        
        summary = self.chatbot.get_personality_summary()
        
        # Should have learned about technology preference
        self.assertIn('technology', summary['preferred_topics'])
        
        # Should have increased learning confidence
        self.assertGreater(summary['learning_confidence'], 0.02)
    
    def test_profile_persistence(self):
        """Test that personality profile persists across sessions"""
        # First session
        self.chatbot.chat("I enjoy analytical discussions about science")
        original_summary = self.chatbot.get_personality_summary()
        
        # Create new chatbot instance (simulating restart)
        new_chatbot = AdaptiveChatbot(user_name="TestUser", data_dir=self.temp_dir)
        new_summary = new_chatbot.get_personality_summary()
        
        # Profiles should be similar
        self.assertEqual(original_summary['learning_confidence'], 
                        new_summary['learning_confidence'])
    
    def test_reset_learning(self):
        """Test learning data reset functionality"""
        self.chatbot.chat("Test message for learning")
        original_confidence = self.chatbot.get_personality_summary()['learning_confidence']
        
        self.chatbot.reset_learning()
        reset_confidence = self.chatbot.get_personality_summary()['learning_confidence']
        
        self.assertLess(reset_confidence, original_confidence)


class TestConversationSummarizer(unittest.TestCase):
    """Test ConversationSummarizer class"""
    
    def setUp(self):
        self.summarizer = ConversationSummarizer(max_history=5)
    
    def test_add_exchange(self):
        """Test adding conversation exchanges"""
        self.summarizer.add_exchange("Hello", "Hi there!")
        self.assertEqual(len(self.summarizer.conversation_buffer), 1)
    
    def test_context_summary(self):
        """Test context summary generation"""
        exchanges = [
            ("I love programming", "That's great!"),
            ("Python is my favorite language", "Python is amazing!"),
            ("I enjoy coding projects", "Projects are fun!")
        ]
        
        for user_msg, bot_msg in exchanges:
            self.summarizer.add_exchange(user_msg, bot_msg)
        
        summary = self.summarizer.get_context_summary()
        self.assertIsInstance(summary, str)
        self.assertGreater(len(summary), 0)
    
    def test_max_history_limit(self):
        """Test that conversation buffer respects max history limit"""
        for i in range(10):
            self.summarizer.add_exchange(f"Message {i}", f"Response {i}")
        
        self.assertEqual(len(self.summarizer.conversation_buffer), 5)


class TestAdvancedMoodDetector(unittest.TestCase):
    """Test AdvancedMoodDetector class"""
    
    def setUp(self):
        self.mood_detector = AdvancedMoodDetector()
    
    def test_excited_mood_detection(self):
        """Test detection of excited mood"""
        excited_text = "This is absolutely amazing!! Wow!"
        mood_scores = self.mood_detector.detect_mood(excited_text)
        self.assertGreater(mood_scores.get('excited', 0), 0.5)
    
    def test_frustrated_mood_detection(self):
        """Test detection of frustrated mood"""
        frustrated_text = "This is so annoying and frustrating! Ugh!"
        mood_scores = self.mood_detector.detect_mood(frustrated_text)
        self.assertGreater(mood_scores.get('frustrated', 0), 0.3)
    
    def test_curious_mood_detection(self):
        """Test detection of curious mood"""
        curious_text = "How does this work? Why is it like this? I wonder..."
        mood_scores = self.mood_detector.detect_mood(curious_text)
        self.assertGreater(mood_scores.get('curious', 0), 0.3)
    
    def test_dominant_mood(self):
        """Test getting dominant mood"""
        text = "I'm definitely sure about this. Absolutely certain!"
        mood, confidence = self.mood_detector.get_dominant_mood(text)
        self.assertEqual(mood, 'confident')
        self.assertGreater(confidence, 0)


class TestPersonalityMirroring(unittest.TestCase):
    """Test PersonalityMirroring class"""
    
    def setUp(self):
        self.mirroring = PersonalityMirroring()
    
    def test_analyze_user_patterns(self):
        """Test analysis of user communication patterns"""
        messages = [
            "Yeah, that's cool stuff!",
            "Awesome! I love this!",
            "This is kinda interesting, don't you think?"
        ]
        
        patterns = self.mirroring.analyze_user_patterns(messages)
        
        self.assertIn('question_frequency', patterns)
        self.assertIn('exclamation_usage', patterns)
        self.assertIn('formality_level', patterns)
        
        # Should detect casual style
        self.assertLess(patterns['formality_level'], 0)
    
    def test_formality_adaptation(self):
        """Test formality level adaptation"""
        formal_response = "That is quite interesting."
        casual_patterns = {'formality_level': -0.5}
        
        adapted = self.mirroring.adapt_response_style(formal_response, casual_patterns)
        self.assertIn('cool', adapted.lower())
    
    def test_enthusiasm_mirroring(self):
        """Test enthusiasm level mirroring"""
        base_response = "That's great."
        enthusiastic_patterns = {'exclamation_usage': 0.5}
        
        adapted = self.mirroring.adapt_response_style(base_response, enthusiastic_patterns)
        self.assertTrue(adapted.endswith('!'))


class TestIntegration(unittest.TestCase):
    """Integration tests for the complete system"""
    
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.chatbot = AdaptiveChatbot(user_name="IntegrationTest", data_dir=self.temp_dir)
    
    def tearDown(self):
        shutil.rmtree(self.temp_dir)
    
    def test_conversation_flow(self):
        """Test a complete conversation flow"""
        conversation = [
            "Hello! I'm excited to learn about AI!",
            "Can you tell me how machine learning works?",
            "That's fascinating! I love technology topics.",
            "What about neural networks? How do they work?",
            "This is awesome! Thanks for explaining!"
        ]
        
        responses = []
        for message in conversation:
            response = self.chatbot.chat(message)
            responses.append(response)
        
        # All responses should be strings
        self.assertTrue(all(isinstance(r, str) for r in responses))
        
        # Should have learned preferences
        summary = self.chatbot.get_personality_summary()
        self.assertIn('technology', summary['preferred_topics'])
        self.assertGreater(summary['learning_confidence'], 0.04)
    
    def test_personality_adaptation_over_time(self):
        """Test that the bot adapts its responses over time"""
        # Establish a pattern of formal communication
        formal_messages = [
            "I would like to discuss the implications of artificial intelligence.",
            "Furthermore, I believe that machine learning presents significant opportunities.",
            "However, we must consider the ethical ramifications carefully."
        ]
        
        responses = []
        for message in formal_messages:
            response = self.chatbot.chat(message)
            responses.append(response)
        
        # Later responses should show more formal language
        summary = self.chatbot.get_personality_summary()
        
        # Should have detected formal communication style
        self.assertGreater(summary['communication_style']['formal'], 0.1)


def run_performance_tests():
    """Run performance tests to ensure the system scales well"""
    import time
    
    print("Running performance tests...")
    
    temp_dir = tempfile.mkdtemp()
    chatbot = AdaptiveChatbot(user_name="PerformanceTest", data_dir=temp_dir)
    
    # Test response time for multiple messages
    messages = [f"Test message number {i} about various topics" for i in range(100)]
    
    start_time = time.time()
    for message in messages:
        chatbot.chat(message)
    end_time = time.time()
    
    avg_response_time = (end_time - start_time) / len(messages)
    print(f"Average response time: {avg_response_time:.4f} seconds")
    
    # Test memory usage doesn't grow excessively
    import psutil
    process = psutil.Process()
    memory_usage = process.memory_info().rss / 1024 / 1024  # MB
    print(f"Memory usage: {memory_usage:.2f} MB")
    
    shutil.rmtree(temp_dir)
    print("Performance tests completed.")


if __name__ == '__main__':
    # Run unit tests
    print("Running unit tests...")
    unittest.main(argv=[''], verbosity=2, exit=False)
    
    # Run performance tests
    print("\n" + "="*50)
    run_performance_tests()
    
    print("\nAll tests completed!")
