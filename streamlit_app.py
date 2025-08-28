#!/usr/bin/env python3
"""
Streamlit Web Interface for Adaptive AI Chatbot
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from adaptive_chatbot import AdaptiveChatbot
import json
import sqlite3
from datetime import datetime, timedelta

# Page configuration
st.set_page_config(
    page_title="Adaptive AI Chatbot",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

def init_session_state():
    """Initialize session state variables"""
    if 'user_name' not in st.session_state:
        st.session_state.user_name = ""
    if 'chatbot' not in st.session_state:
        st.session_state.chatbot = None
    if 'conversation_history' not in st.session_state:
        st.session_state.conversation_history = []
    if 'show_personality_analysis' not in st.session_state:
        st.session_state.show_personality_analysis = False

def create_personality_charts(personality_summary):
    """Create visualizations for personality analysis"""
    
    # Communication Style Chart
    comm_style = personality_summary.get('communication_style', {})
    if comm_style:
        fig_comm = go.Figure(data=[
            go.Bar(x=list(comm_style.keys()), y=list(comm_style.values()),
                  marker_color=['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4'])
        ])
        fig_comm.update_layout(
            title="Communication Style Profile",
            xaxis_title="Style",
            yaxis_title="Score",
            showlegend=False
        )
        st.plotly_chart(fig_comm, use_container_width=True)
    
    # Preferred Topics Chart
    topics = personality_summary.get('preferred_topics', {})
    if topics:
        fig_topics = px.pie(
            values=list(topics.values()), 
            names=list(topics.keys()),
            title="Preferred Discussion Topics"
        )
        st.plotly_chart(fig_topics, use_container_width=True)
    
    # Sentiment Tendencies
    sentiment = personality_summary.get('sentiment_tendencies', {})
    if sentiment:
        fig_sentiment = go.Figure(data=[
            go.Bar(x=list(sentiment.keys()), y=list(sentiment.values()),
                  marker_color=['#52D726', '#FFA500', '#FF4444'])
        ])
        fig_sentiment.update_layout(
            title="Sentiment Tendencies",
            xaxis_title="Sentiment",
            yaxis_title="Frequency",
            showlegend=False
        )
        st.plotly_chart(fig_sentiment, use_container_width=True)

def get_conversation_analytics(chatbot):
    """Get conversation analytics from database"""
    try:
        conn = sqlite3.connect(chatbot.db_path)
        
        # Get conversation count by day
        query = """
        SELECT DATE(timestamp) as date, COUNT(*) as count
        FROM conversations
        GROUP BY DATE(timestamp)
        ORDER BY date DESC
        LIMIT 30
        """
        
        df = pd.read_sql_query(query, conn)
        conn.close()
        
        return df
    except Exception as e:
        st.error(f"Error getting analytics: {e}")
        return pd.DataFrame()

def display_conversation_analytics(chatbot):
    """Display conversation analytics"""
    st.subheader("📊 Conversation Analytics")
    
    analytics_df = get_conversation_analytics(chatbot)
    
    if not analytics_df.empty:
        col1, col2 = st.columns(2)
        
        with col1:
            # Conversation frequency chart
            fig_freq = px.line(analytics_df, x='date', y='count', 
                             title="Daily Conversation Frequency")
            st.plotly_chart(fig_freq, use_container_width=True)
        
        with col2:
            # Total stats
            total_conversations = analytics_df['count'].sum()
            avg_per_day = analytics_df['count'].mean()
            
            st.metric("Total Conversations", total_conversations)
            st.metric("Average per Day", f"{avg_per_day:.1f}")
    else:
        st.info("Start chatting to see analytics!")

def main():
    """Main Streamlit application"""
    init_session_state()
    
    # Header
    st.title("🤖 Adaptive AI Chatbot")
    st.markdown("*A chatbot that learns your personality and becomes more like you over time*")
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Settings")
        
        # User name input
        user_name = st.text_input("Your Name", value=st.session_state.user_name, 
                                 placeholder="Enter your name")
        
        if user_name and user_name != st.session_state.user_name:
            st.session_state.user_name = user_name
            st.session_state.chatbot = AdaptiveChatbot(user_name=user_name)
            st.success(f"Chatbot initialized for {user_name}!")
        
        # Initialize chatbot if not done
        if not st.session_state.chatbot and user_name:
            st.session_state.chatbot = AdaptiveChatbot(user_name=user_name)
        
        if st.session_state.chatbot:
            st.divider()
            
            # Personality analysis toggle
            if st.button("🧠 View Personality Analysis"):
                st.session_state.show_personality_analysis = True
            
            # Reset learning data
            if st.button("🔄 Reset Learning Data", type="secondary"):
                if st.session_state.chatbot:
                    st.session_state.chatbot.reset_learning()
                    st.success("Learning data reset!")
                    st.rerun()
            
            st.divider()
            
            # Display learning progress
            if st.session_state.chatbot:
                summary = st.session_state.chatbot.get_personality_summary()
                confidence = summary.get('learning_confidence', 0)
                
                st.metric("Learning Confidence", f"{confidence:.0%}")
                st.progress(confidence)
                
                avg_msg_len = summary.get('avg_message_length', 0)
                if avg_msg_len > 0:
                    st.metric("Avg Message Length", f"{avg_msg_len:.1f} words")

    # Main content area
    if not st.session_state.chatbot:
        st.info("👋 Please enter your name in the sidebar to start chatting!")
        return
    
    # Tabs for different views
    tab1, tab2, tab3 = st.tabs(["💬 Chat", "🧠 Personality Analysis", "📊 Analytics"])
    
    with tab1:
        # Chat interface
        st.subheader(f"Chat with your AI companion")
        
        # Display conversation history
        chat_container = st.container()
        
        with chat_container:
            for i, (user_msg, bot_msg) in enumerate(st.session_state.conversation_history):
                # User message
                st.chat_message("user").write(user_msg)
                # Bot message
                st.chat_message("assistant").write(bot_msg)
        
        # Chat input
        user_input = st.chat_input("Type your message here...")
        
        if user_input:
            # Add user message to display immediately
            st.session_state.conversation_history.append((user_input, ""))
            
            # Get bot response
            bot_response = st.session_state.chatbot.chat(user_input)
            
            # Update the last entry with bot response
            st.session_state.conversation_history[-1] = (user_input, bot_response)
            
            # Rerun to update display
            st.rerun()
    
    with tab2:
        # Personality Analysis
        st.subheader("🧠 Personality Analysis")
        
        if st.session_state.chatbot:
            summary = st.session_state.chatbot.get_personality_summary()
            
            # Display key metrics
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Learning Confidence", 
                         f"{summary.get('learning_confidence', 0):.0%}")
            
            with col2:
                st.metric("Preferred Topics", 
                         len(summary.get('preferred_topics', {})))
            
            with col3:
                st.metric("Avg Message Length", 
                         f"{summary.get('avg_message_length', 0):.1f} words")
            
            st.divider()
            
            # Create personality visualizations
            if summary.get('learning_confidence', 0) > 0:
                create_personality_charts(summary)
            else:
                st.info("Chat more to see personality analysis!")
            
            # Display raw personality data
            with st.expander("🔍 Raw Personality Data"):
                st.json(summary)
        else:
            st.info("Please start chatting to see personality analysis!")
    
    with tab3:
        # Analytics
        if st.session_state.chatbot:
            display_conversation_analytics(st.session_state.chatbot)
        else:
            st.info("Please start chatting to see analytics!")
    
    # Footer
    st.divider()
    st.markdown("""
    <div style='text-align: center; color: gray;'>
        🤖 Adaptive AI Chatbot - Learning and adapting to your personality
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
