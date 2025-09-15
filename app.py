import streamlit as st
import base64
from law_agent import get_law_agent
from datetime import datetime
import random

# Page configuration
st.set_page_config(
    page_title="Pakistan Legal AI Assistant",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS with floating bubbles and robot theme
def set_custom_css():
    st.markdown("""
    <style>
    .main {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    
    .stApp {
        background: linear-gradient(135deg, #0f0c29, #302b63, #24243e);
        color: white;
    }
    
    .chat-message {
        padding: 1.5rem;
        border-radius: 1rem;
        margin-bottom: 1rem;
        display: flex;
        align-items: flex-start;
    }
    
    .chat-message.user {
        background-color: rgba(255, 255, 255, 0.1);
        border-left: 4px solid #ff6b6b;
    }
    
    .chat-message.assistant {
        background-color: rgba(255, 255, 255, 0.05);
        border-left: 4px solid #4ecdc4;
    }
    
    .bubble {
        position: fixed;
        background: rgba(255, 255, 255, 0.1);
        border-radius: 50%;
        animation: float 6s ease-in-out infinite;
        z-index: -1;
    }
    
    @keyframes float {
        0%, 100% { transform: translateY(0px) rotate(0deg); }
        50% { transform: translateY(-20px) rotate(180deg); }
    }
    
    .robot-container {
        position: fixed;
        bottom: 20px;
        right: 20px;
        z-index: 1000;
    }
    
    .robot {
        width: 100px;
        height: 120px;
        background: linear-gradient(45deg, #ff6b6b, #4ecdc4);
        border-radius: 50% 50% 40% 40%;
        position: relative;
        animation: robot-float 3s ease-in-out infinite;
    }
    
    @keyframes robot-float {
        0%, 100% { transform: translateY(0px); }
        50% { transform: translateY(-10px); }
    }
    
    .robot-eye {
        position: absolute;
        width: 15px;
        height: 15px;
        background: white;
        border-radius: 50%;
        top: 40px;
    }
    
    .robot-eye.left { left: 30px; }
    .robot-eye.right { right: 30px; }
    
    .robot-mouth {
        position: absolute;
        width: 30px;
        height: 5px;
        background: white;
        border-radius: 10px;
        bottom: 30px;
        left: 35px;
    }
    
    .title-text {
        font-size: 3rem;
        font-weight: bold;
        background: linear-gradient(45deg, #ff6b6b, #4ecdc4, #45b7d1);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 2rem;
    }
    
    .subtitle-text {
        text-align: center;
        color: #ccc;
        margin-bottom: 3rem;
    }
    </style>
    """, unsafe_allow_html=True)

def create_floating_bubbles():
    """Create floating bubbles in the background"""
    bubbles_html = ""
    for _ in range(15):
        size = random.randint(20, 100)
        left = random.randint(0, 100)
        animation_delay = random.uniform(0, 5)
        duration = random.uniform(3, 8)
        
        bubbles_html += f"""
        <div class="bubble" style="
            width: {size}px;
            height: {size}px;
            left: {left}%;
            top: {random.randint(0, 100)}%;
            animation-delay: {animation_delay}s;
            animation-duration: {duration}s;
        "></div>
        """
    st.markdown(bubbles_html, unsafe_allow_html=True)

def create_robot():
    """Create floating robot assistant"""
    robot_html = """
    <div class="robot-container">
        <div class="robot">
            <div class="robot-eye left"></div>
            <div class="robot-eye right"></div>
            <div class="robot-mouth"></div>
        </div>
    </div>
    """
    st.markdown(robot_html, unsafe_allow_html=True)

def initialize_session_state():
    """Initialize session state variables"""
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    if 'law_agent' not in st.session_state:
        st.session_state.law_agent = get_law_agent()

def display_chat_message(role, content):
    """Display a chat message"""
    with st.chat_message(role):
        st.markdown(content)

def display_chat_history():
    """Display the chat history"""
    for message in st.session_state.chat_history:
        display_chat_message(message['role'], message['content'])

def handle_query(query):
    """Handle user query and generate response"""
    if not query.strip():
        return "Please enter a valid legal question."
    
    # Add user message to chat history
    st.session_state.chat_history.append({
        'role': 'user',
        'content': query,
        'timestamp': datetime.now().isoformat()
    })
    
    # Get response from law agent
    try:
        response = st.session_state.law_agent.analyze_query(query)
        
        # Format the response
        response_text = f"**🔍 Legal Analysis for: '{query}'**\n\n"
        response_text += response['analysis'] + "\n\n"
        
        if response['results']:
            response_text += "**📋 Relevant Legal Provisions:**\n"
            for i, result in enumerate(response['results'], 1):
                response_text += f"{i}. **{result['section']}** ({result['document']}) - "
                response_text += f"*Score: {result['score']}/100*\n"
                response_text += f"   *Excerpt: {result['excerpt'][:150]}...*\n\n"
        
        response_text += "**💡 Recommendations:**\n"
        for i, rec in enumerate(response['recommendations'], 1):
            response_text += f"{i}. {rec}\n"
        
        # Add assistant message to chat history
        st.session_state.chat_history.append({
            'role': 'assistant',
            'content': response_text,
            'timestamp': datetime.now().isoformat()
        })
        
        return response_text
        
    except Exception as e:
        error_msg = f"Sorry, I encountered an error processing your query: {str(e)}"
        st.session_state.chat_history.append({
            'role': 'assistant',
            'content': error_msg,
            'timestamp': datetime.now().isoformat()
        })
        return error_msg

def main():
    """Main Streamlit application"""
    set_custom_css()
    create_floating_bubbles()
    create_robot()
    initialize_session_state()
    
    # Header section
    st.markdown('<h1 class="title-text">⚖️ Pakistan Legal AI Assistant</h1>', unsafe_allow_html=True)
    st.markdown('<p class="subtitle-text">Your intelligent legal research companion powered by AI</p>', unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.header("⚖️ Legal Resources")
        st.info("""
        **Available Documents:**
        - Pakistan Penal Code
        - Constitution of Pakistan
        - Other legal documents
        """)
        
        st.header("💡 Quick Queries")
        quick_queries = [
            "What is the punishment for murder?",
            "Laws about property theft",
            "Constitutional rights",
            "Illegal land occupation laws",
            "Cyber crime penalties"
        ]
        
        for query in quick_queries:
            if st.button(f"🔍 {query}"):
                st.session_state.quick_query = query
    
    # Main chat interface
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        # Display chat history
        display_chat_history()
        
        # Quick query handling
        if 'quick_query' in st.session_state:
            handle_query(st.session_state.quick_query)
            del st.session_state.quick_query
            st.rerun()
        
        # User input
        user_query = st.chat_input("Ask your legal question here...")
        
        if user_query:
            # Display user message immediately
            display_chat_message("user", user_query)
            
            # Generate and display response
            with st.spinner("🔍 Analyzing legal provisions..."):
                response = handle_query(user_query)
                display_chat_message("assistant", response)
            
            # Rerun to update chat history display
            st.rerun()

if __name__ == "__main__":
    main()