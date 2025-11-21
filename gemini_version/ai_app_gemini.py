import streamlit as st
import pandas as pd
from ai_job_agent_gemini import AIJobAgentGemini as AIJobAgent, JobMatch
import asyncio
import json
import time
from datetime import datetime
import plotly.express as px
import plotly.graph_objects as go
import os
from dotenv import load_dotenv
from auth import (
    verify_credentials, 
    create_user, 
    get_user_by_username,
    update_user_profile,
    save_user_api_key,
    get_user_api_key,
    mark_profile_complete,
    save_resume_path
)

# Load environment variables
load_dotenv()

# Set Gemini API Key - Get from environment variable only (for security)
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")  # Set GEMINI_API_KEY in .env file

# Page configuration
st.set_page_config(
    page_title="AI-Powered Job Scraper",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Function to get theme CSS
def get_theme_css(dark_mode):
    if dark_mode:
        return """
<style>
    /* Dark Theme */
    .stApp {
        background-color: #0e1117 !important;
        color: #fafafa !important;
    }
    .main .block-container {
        background-color: #0e1117 !important;
    }
    [data-testid="stSidebar"] {
        background-color: #0e1117 !important;
    }
    h1, h2, h3, h4, h5, h6 {
        color: #fafafa !important;
    }
    p, span, div, label, .stMarkdown {
        color: #fafafa !important;
    }
    .stTextInput > div > div > input {
        background-color: #262730 !important;
        color: #fafafa !important;
    }
    .stTextArea > div > div > textarea {
        background-color: #262730 !important;
        color: #fafafa !important;
    }
    .stSelectbox > div > div > select {
        background-color: #262730 !important;
        color: #fafafa !important;
    }
    .stMultiSelect > div > div > div {
        background-color: #262730 !important;
        color: #fafafa !important;
    }
    .stInfo {
        background-color: #1e3a5f !important;
        color: #b3d9ff !important;
    }
    .stSuccess {
        background-color: #1e5f3a !important;
        color: #b3ffd9 !important;
    }
    .stWarning {
        background-color: #5f4a1e !important;
        color: #ffd9b3 !important;
    }
    .stError {
        background-color: #5f1e1e !important;
        color: #ffb3b3 !important;
    }
    .job-card-container {
        background: #1e1e1e !important;
        border: 1px solid #333 !important;
        color: #fafafa !important;
    }
    .expanded-content {
        border-top: 1px solid #333 !important;
    }
</style>
"""
    else:
        return """
<style>
    /* Light Theme - Default Streamlit theme */
</style>
"""
    
# Apply theme CSS
st.markdown(get_theme_css(st.session_state.dark_mode), unsafe_allow_html=True)

# Custom CSS for AI-enhanced styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .ai-job-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 15px;
        margin: 1rem 0;
        box-shadow: 0 8px 32px rgba(0,0,0,0.1);
        border: 1px solid rgba(255,255,255,0.2);
        cursor: pointer;
        transition: transform 0.2s, box-shadow 0.2s;
    }
    .ai-job-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 12px 40px rgba(0,0,0,0.15);
    }
    .job-card-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 0.5rem;
    }
    .job-title {
        font-size: 1.3rem;
        font-weight: bold;
        margin-bottom: 0.5rem;
        flex: 1;
    }
    .job-company {
        font-size: 1rem;
        opacity: 0.9;
        margin-bottom: 0.3rem;
    }
    .job-location {
        font-size: 0.9rem;
        opacity: 0.8;
        margin-bottom: 0.3rem;
    }
    .match-score {
        font-size: 1.2rem;
        font-weight: bold;
        background: rgba(255,255,255,0.2);
        padding: 0.4rem 0.8rem;
        border-radius: 10px;
        white-space: nowrap;
    }
    .job-card-collapsed {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 1rem;
    }
    .job-card-info {
        flex: 1;
    }
    .job-card-score {
        margin-left: 1rem;
    }
    .ai-insights {
        background: rgba(255,255,255,0.1);
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
    }
    .skill-gap {
        background: rgba(255,193,7,0.3);
        padding: 0.3rem 0.6rem;
        border-radius: 15px;
        margin: 0.2rem;
        display: inline-block;
        font-size: 0.8rem;
    }
    .match-reason {
        background: rgba(40,167,69,0.3);
        padding: 0.3rem 0.6rem;
        border-radius: 15px;
        margin: 0.2rem;
        display: inline-block;
        font-size: 0.8rem;
    }
    .recommendation {
        background: rgba(0,123,255,0.3);
        padding: 0.3rem 0.6rem;
        border-radius: 15px;
        margin: 0.2rem;
        display: inline-block;
        font-size: 0.8rem;
    }
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 10px;
        border: none;
        padding: 0.7rem 1.5rem;
        font-weight: bold;
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
    }
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(0,0,0,0.3);
    }
    .profile-section {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 15px;
        margin: 1rem 0;
    }
    .ai-status {
        background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
        margin: 1rem 0;
    }
    /* Job card styling */
    .job-card-container {
        background: white;
        border-radius: 12px;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        border: 1px solid #e0e0e0;
        transition: box-shadow 0.2s;
    }
    .job-card-container:hover {
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    }
    .job-card-content {
        display: flex;
        gap: 1.5rem;
    }
    .job-card-left {
        flex: 1;
    }
    .job-card-right {
        width: 180px;
        flex-shrink: 0;
    }
    .job-title-large {
        font-size: 1.4rem;
        font-weight: 600;
        color: #1a1a1a;
        margin-bottom: 0.5rem;
        line-height: 1.3;
    }
    .job-company-info {
        font-size: 0.95rem;
        color: #666;
        margin-bottom: 0.8rem;
    }
    .job-meta-item {
        display: inline-flex;
        align-items: center;
        font-size: 0.9rem;
        color: #555;
        margin-right: 1.5rem;
        margin-bottom: 0.5rem;
    }
    .job-meta-item svg, .job-meta-item::before {
        margin-right: 0.4rem;
    }
    .match-score-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 12px;
        padding: 1.5rem;
        text-align: center;
        color: white;
        height: fit-content;
    }
    .match-score-circle {
        width: 100px;
        height: 100px;
        margin: 0 auto 1rem;
        position: relative;
        display: flex;
        align-items: center;
        justify-content: center;
    }
    .match-score-circle svg {
        position: absolute;
        top: 0;
        left: 0;
    }
    .match-score-percentage {
        position: relative;
        z-index: 1;
        font-size: 1.5rem;
        font-weight: bold;
        color: white;
    }
    .match-score-text {
        font-size: 1.8rem;
        font-weight: bold;
        margin-bottom: 0.5rem;
    }
    .match-score-label {
        font-size: 0.9rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    .apply-button {
        background: #28a745;
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.7rem 2rem;
        font-weight: 600;
        font-size: 0.95rem;
        cursor: pointer;
        width: 100%;
        margin-top: 1rem;
        transition: background 0.2s;
    }
    .apply-button:hover {
        background: #218838;
    }
    .expanded-content {
        margin-top: 1.5rem;
        padding-top: 1.5rem;
        border-top: 1px solid #e0e0e0;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'page' not in st.session_state:
    st.session_state.page = 'homepage'  # homepage, login, onboarding, dashboard
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'current_user' not in st.session_state:
    st.session_state.current_user = None
if 'ai_agent' not in st.session_state:
    st.session_state.ai_agent = None
if 'user_profile' not in st.session_state:
    st.session_state.user_profile = {}
if 'job_matches' not in st.session_state:
    st.session_state.job_matches = []
if 'scraping_in_progress' not in st.session_state:
    st.session_state.scraping_in_progress = False
if 'onboarding_step' not in st.session_state:
    st.session_state.onboarding_step = 1
if 'dark_mode' not in st.session_state:
    st.session_state.dark_mode = False

def display_ai_job_card(job_match: JobMatch):
    """Display an AI-enhanced job card with match analysis"""
    job = job_match.job_data
    
    # Determine match score label and color
    if job_match.match_score >= 80:
        match_label = "STRONG MATCH"
        score_color = "#28a745"  # Green
        card_gradient = "linear-gradient(135deg, #28a745 0%, #20c997 100%)"
    elif job_match.match_score >= 60:
        match_label = "GOOD MATCH"
        score_color = "#17a2b8"  # Blue
        card_gradient = "linear-gradient(135deg, #17a2b8 0%, #667eea 100%)"
    else:
        match_label = "FAIR MATCH"
        score_color = "#ffc107"  # Yellow
        card_gradient = "linear-gradient(135deg, #ffc107 0%, #ff9800 100%)"
    
    # Create a unique key for this job's expander
    job_key = f"job_{job['title']}_{job['company']}".replace(" ", "_").replace("/", "_").replace("'", "").replace('"', "")[:80]
    
    # Calculate circular progress (0-100)
    score_percentage = int(job_match.match_score)
    
    # Create the collapsed card view
    card_html = f"""
    <div class="job-card-container">
        <div class="job-card-content">
            <div class="job-card-left">
                <div class="job-title-large">{job['title']}</div>
                <div class="job-company-info">🏢 {job['company']}</div>
                <div style="display: flex; flex-wrap: wrap; gap: 1rem; margin-top: 0.5rem;">
                    <div class="job-meta-item">📍 {job.get('location', 'Location not specified')}</div>
                </div>
            </div>
            <div class="job-card-right">
                <div class="match-score-card" style="background: {card_gradient};">
                    <div class="match-score-circle">
                        <svg width="100" height="100" style="transform: rotate(-90deg); position: absolute; top: 0; left: 0;">
                            <circle cx="50" cy="50" r="45" stroke="rgba(255,255,255,0.3)" stroke-width="8" fill="none"/>
                            <circle cx="50" cy="50" r="45" stroke="white" stroke-width="8" fill="none"
                                    stroke-dasharray="{2 * 3.14159 * 45}"
                                    stroke-dashoffset="{2 * 3.14159 * 45 * (1 - score_percentage / 100)}"
                                    stroke-linecap="round"/>
                        </svg>
                        <div class="match-score-percentage">{score_percentage}%</div>
                    </div>
                    <div class="match-score-label">{match_label}</div>
                </div>
                <a href="{job['url']}" target="_blank" style="text-decoration: none;">
                    <button class="apply-button">APPLY NOW</button>
                </a>
            </div>
        </div>
    </div>
    """
    
    # Display the card
    st.markdown(card_html, unsafe_allow_html=True)
    
    # Collapsible section for additional details
    with st.expander("View Details", expanded=False):
        st.markdown('<div class="expanded-content">', unsafe_allow_html=True)
        
        # Job Description
        if job['description'] != 'No description available':
            st.markdown("### 📋 Job Description")
            st.write(job['description'])
        else:
            st.info("No job description available")
        
        st.markdown("---")
        
        # Skills Required (extract from description or use AI analysis)
        st.markdown("### 💼 Skills Required")
        try:
            # Try to extract skills from job analysis
            job_analysis = st.session_state.ai_agent.analyze_job_description(job.get('description', ''))
            required_skills = job_analysis.get('required_skills', [])
            if required_skills:
                for skill in required_skills[:10]:  # Show top 10 skills
                    st.markdown(f"- {skill}")
            else:
                st.info("Skills information not available for this position.")
        except:
            st.info("Skills information not available for this position.")
        
        st.markdown("---")
        
        # AI Application Tips
        st.markdown("### 🤖 AI Application Tips")
        try:
            tips = st.session_state.ai_agent.generate_application_tips(job, st.session_state.user_profile)
            for i, tip in enumerate(tips, 1):
                st.markdown(f"**{i}.** {tip}")
        except Exception as e:
            st.warning("Unable to generate AI application tips at this time.")
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)

def show_homepage():
    """Display homepage with features overview"""
    # Theme toggle in sidebar for homepage
    with st.sidebar:
        col1, col2 = st.columns([1, 1])
        with col1:
            st.write("**Theme:**")
        with col2:
            dark_mode = st.toggle("🌙 Dark", value=st.session_state.dark_mode, key="theme_toggle_home")
            if dark_mode != st.session_state.dark_mode:
                st.session_state.dark_mode = dark_mode
                st.rerun()
    
    st.markdown('<h1 class="main-header">🤖 AI-Powered Job Scraper</h1>', unsafe_allow_html=True)
    
    st.markdown("""
    <div style="text-align: center; margin: 2rem 0;">
        <h2>Find Your Perfect Job Match with AI</h2>
        <p style="font-size: 1.2rem; color: #666;">Intelligent job matching powered by artificial intelligence</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Features section
    st.markdown("## ✨ Key Features")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        ### 🎯 Smart Matching
        - AI-powered job matching
        - Personalized recommendations
        - Match scores for each job
        - Skill gap analysis
        """)
    
    with col2:
        st.markdown("""
        ### 💡 Career Insights
        - Application tips
        - Market trends
        - Career guidance
        - Skill recommendations
        """)
    
    st.markdown("---")
    
    # CTA buttons
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔑 Login", use_container_width=True, type="primary"):
            st.session_state.page = 'login'
            st.rerun()
    with col2:
        if st.button("📝 Create Account", use_container_width=True):
            st.session_state.page = 'signup'
            st.rerun()


def show_login_page():
    """Display login page"""
    # Theme toggle in sidebar
    with st.sidebar:
        col1, col2 = st.columns([1, 1])
        with col1:
            st.write("**Theme:**")
        with col2:
            dark_mode = st.toggle("🌙 Dark", value=st.session_state.dark_mode, key="theme_toggle_login")
            if dark_mode != st.session_state.dark_mode:
                st.session_state.dark_mode = dark_mode
                st.rerun()
    
    st.markdown('<h1 class="main-header">🔐 Login</h1>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.subheader("Login to Your Account")
        with st.form("login_form", clear_on_submit=False):
            username = st.text_input("Username", key="login_username")
            password = st.text_input("Password", type="password", key="login_password")
            
            submitted = st.form_submit_button("Login", type="primary", use_container_width=True)
            
            if submitted:
                if username and password:
                    success, message, user_data = verify_credentials(username, password)
                    if success:
                        st.session_state.logged_in = True
                        st.session_state.current_user = user_data
                        st.session_state.user_profile = user_data.get('profile', {})
                        # Set API key from code
                        st.session_state.api_key = GEMINI_API_KEY
                        
                        # Check if profile is complete
                        if not user_data.get('profile_complete', False):
                            st.session_state.page = 'onboarding'
                        else:
                            st.session_state.page = 'dashboard'
                            # Don't auto-load jobs - user must click the button
                        st.rerun()
                    else:
                        st.error("❌ " + message)
                else:
                    st.warning("⚠️ Please enter both username and password")
        
        if st.button("← Back to Homepage"):
            st.session_state.page = 'homepage'
            st.rerun()


def show_signup_page():
    """Display signup page"""
    # Theme toggle in sidebar
    with st.sidebar:
        col1, col2 = st.columns([1, 1])
        with col1:
            st.write("**Theme:**")
        with col2:
            dark_mode = st.toggle("🌙 Dark", value=st.session_state.dark_mode, key="theme_toggle_signup")
            if dark_mode != st.session_state.dark_mode:
                st.session_state.dark_mode = dark_mode
                st.rerun()
    
    st.markdown('<h1 class="main-header">📝 Create Account</h1>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.subheader("Create New Account")
        new_username = st.text_input("Username", key="signup_username", help="Choose a unique username")
        new_email = st.text_input("Email", key="signup_email", help="Your email address")
        new_password = st.text_input("Password", type="password", key="signup_password", help="At least 6 characters")
        confirm_password = st.text_input("Confirm Password", type="password", key="signup_confirm_password")
        
        if st.button("Create Account", type="primary", use_container_width=True):
            if not new_username or not new_email or not new_password:
                st.warning("⚠️ Please fill in all fields")
            elif new_password != confirm_password:
                st.error("❌ Passwords do not match")
            elif len(new_password) < 6:
                st.error("❌ Password must be at least 6 characters")
            else:
                success, message, user_data = create_user(new_username, new_email, new_password)
                if success:
                    st.session_state.logged_in = True
                    st.session_state.current_user = user_data
                    st.session_state.user_profile = user_data.get('profile', {})
                    st.session_state.page = 'onboarding'
                    st.session_state.onboarding_step = 1
                    st.success("✅ " + message)
                    st.rerun()
                else:
                    st.error("❌ " + message)
        
        if st.button("← Back to Homepage"):
            st.session_state.page = 'homepage'
            st.rerun()


def show_onboarding():
    """Display onboarding flow for new users"""
    username = st.session_state.current_user['username']
    step = st.session_state.onboarding_step
    
    st.markdown(f'<h1 class="main-header">👋 Welcome, {username}!</h1>', unsafe_allow_html=True)
    st.markdown(f"**Step {step} of 4** - Let's set up your profile")
    
    if step == 1:
        # Step 1: Interests
        st.subheader("🎯 What are your interests?")
        st.write("Select the areas you're interested in (you can select multiple):")
        
        interests_options = [
            "Software Development", "Data Science", "Machine Learning", "Web Development",
            "Mobile Development", "DevOps", "Cybersecurity", "Cloud Computing",
            "UI/UX Design", "Product Management", "Marketing", "Sales",
            "Finance", "Healthcare", "Education", "Consulting"
        ]
        
        selected_interests = st.multiselect(
            "Select your interests",
            interests_options,
            default=st.session_state.user_profile.get('interests', [])
        )
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Next →", type="primary", use_container_width=True):
                st.session_state.user_profile['interests'] = selected_interests
                st.session_state.onboarding_step = 2
                st.rerun()
    
    elif step == 2:
        # Step 2: Locations
        st.subheader("📍 Where would you like to work?")
        st.write("Enter preferred locations (one per line or comma-separated):")
        
        locations_input = st.text_area(
            "Locations",
            value=", ".join(st.session_state.user_profile.get('locations', [])) if st.session_state.user_profile.get('locations') else "",
            placeholder="New York, NY\nSan Francisco, CA\nRemote",
            help="Enter multiple locations, one per line or separated by commas"
        )
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("← Back", use_container_width=True):
                st.session_state.onboarding_step = 1
                st.rerun()
        with col2:
            if st.button("Next →", type="primary", use_container_width=True):
                # Parse locations
                locations = []
                if locations_input:
                    # Split by newline or comma
                    for loc in locations_input.replace('\n', ',').split(','):
                        loc = loc.strip()
                        if loc:
                            locations.append(loc)
                st.session_state.user_profile['locations'] = locations
                st.session_state.onboarding_step = 3
                st.rerun()
    
    elif step == 3:
        # Step 3: Bachelor's degree
        st.subheader("🎓 Education")
        st.write("Do you have a Bachelor's degree?")
        
        has_bachelors = st.toggle(
            "I have a Bachelor's degree",
            value=st.session_state.user_profile.get('has_bachelors', False)
        )
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("← Back", use_container_width=True):
                st.session_state.onboarding_step = 2
                st.rerun()
        with col2:
            if st.button("Next →", type="primary", use_container_width=True):
                st.session_state.user_profile['has_bachelors'] = has_bachelors
                st.session_state.onboarding_step = 4
                st.rerun()
    
    elif step == 4:
        # Step 4: Resume upload
        st.subheader("📄 Upload Your Resume")
        st.write("Upload your resume (PDF, DOC, or DOCX):")
        
        uploaded_file = st.file_uploader(
            "Choose a file",
            type=['pdf', 'doc', 'docx'],
            key="resume_upload"
        )
        
        if uploaded_file is not None:
            # Create resumes directory if it doesn't exist
            os.makedirs("resumes", exist_ok=True)
            
            # Save file
            resume_filename = f"{username}_{uploaded_file.name}"
            resume_path = os.path.join("resumes", resume_filename)
            
            with open(resume_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
            
            st.success(f"✅ Resume uploaded: {uploaded_file.name}")
            st.session_state.user_profile['resume_path'] = resume_path
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("← Back", use_container_width=True):
                st.session_state.onboarding_step = 3
                st.rerun()
        with col2:
            if st.button("Complete Setup", type="primary", use_container_width=True):
                # Save profile
                update_user_profile(username, st.session_state.user_profile)
                mark_profile_complete(username)
                
                # Update current user
                st.session_state.current_user['profile'] = st.session_state.user_profile
                st.session_state.current_user['profile_complete'] = True
                
                st.success("✅ Profile setup complete!")
                st.session_state.page = 'dashboard'
                st.rerun()


def load_user_jobs():
    """Auto-load jobs for returning users"""
    if not st.session_state.api_key:
        return
    
    try:
        if not st.session_state.ai_agent:
            st.session_state.ai_agent = AIJobAgent(st.session_state.api_key)
        
        if st.session_state.user_profile:
            st.session_state.scraping_in_progress = True
            job_matches = asyncio.run(
                st.session_state.ai_agent.intelligent_job_search(st.session_state.user_profile)
            )
            st.session_state.job_matches = job_matches
            st.session_state.scraping_in_progress = False
    except Exception as e:
        st.error(f"Error loading jobs: {e}")
        st.session_state.scraping_in_progress = False


def show_dashboard():
    """Show main dashboard with matched jobs for returning users"""
    username = st.session_state.current_user['username']
    
    # Header with logout button
    col1, col2 = st.columns([4, 1])
    with col1:
        st.markdown('<h1 class="main-header">🤖 Your Job Matches</h1>', unsafe_allow_html=True)
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🚪 Logout", use_container_width=True, key="logout_btn"):
            st.session_state.logged_in = False
            st.session_state.current_user = None
            st.session_state.user_profile = {}
            st.session_state.api_key = ""
            st.session_state.ai_agent = None
            st.session_state.job_matches = []
            st.session_state.page = 'homepage'
            st.rerun()
    
    # Show current user info
    st.info(f"👤 Logged in as: **{username}** ({st.session_state.current_user.get('email', '')})")
    
    # Sidebar for AI configuration
    with st.sidebar:
        # Theme Toggle
        col1, col2 = st.columns([1, 1])
        with col1:
            st.write("**Theme:**")
        with col2:
            dark_mode = st.toggle("🌙 Dark", value=st.session_state.dark_mode, key="theme_toggle_dashboard")
            if dark_mode != st.session_state.dark_mode:
                st.session_state.dark_mode = dark_mode
                st.rerun()
        
        st.markdown("---")
        st.header("🤖 AI Configuration")
        
        # Initialize API key in session state from code
        if 'api_key' not in st.session_state:
            st.session_state.api_key = GEMINI_API_KEY
        
        # Initialize or update AI agent
        if st.session_state.api_key:
            if not st.session_state.ai_agent:
                try:
                    st.session_state.ai_agent = AIJobAgent(st.session_state.api_key)
                    st.success("✅ AI Agent initialized!")
                except Exception as e:
                    st.error(f"❌ Error initializing AI agent: {e}")
                    st.info("💡 Please check the API key configuration in the code")
            else:
                st.success("✅ AI Agent ready!")
        else:
            st.error("⚠️ Gemini API key not configured. Please set GEMINI_API_KEY in .env file or in the code.")
        
        st.markdown("---")
        
        # User Profile Section
        st.subheader("👤 Your Profile")
        
        # Load existing profile data
        current_profile = st.session_state.user_profile
        
        # Skills
        skills_input = st.text_area(
            "Your Skills (comma-separated)",
            value=", ".join(current_profile.get('skills', [])) if isinstance(current_profile.get('skills'), list) else current_profile.get('skills', ''),
            placeholder="Python, JavaScript, SQL, Machine Learning, Communication",
            help="List your technical and soft skills"
        )
        
        # Experience Level
        experience_level = st.selectbox(
            "Experience Level",
            ["entry", "junior", "mid", "senior"],
            index=["entry", "junior", "mid", "senior"].index(current_profile.get('experience_level', 'entry')) if current_profile.get('experience_level') in ["entry", "junior", "mid", "senior"] else 0,
            help="Your current experience level"
        )
        
        # Industry
        industry = st.text_input(
            "Industry",
            value=current_profile.get('industry', ''),
            placeholder="Technology, Finance, Healthcare, etc.",
            help="Your target industry"
        )
        
        # Location
        location = st.text_input(
            "Preferred Location",
            value=current_profile.get('location', 'United States'),
            help="Where you want to work"
        )
        
        # Job Type
        job_type = st.selectbox(
            "Job Type Preference",
            ["full-time", "part-time", "contract", "internship", "any"],
            index=["full-time", "part-time", "contract", "internship", "any"].index(current_profile.get('job_type', 'full-time')) if current_profile.get('job_type') in ["full-time", "part-time", "contract", "internship", "any"] else 0,
            help="Your preferred job type"
        )
        
        # Career Goals
        career_goals = st.text_area(
            "Career Goals",
            value=current_profile.get('career_goals', ''),
            placeholder="Become a data scientist, Lead a team, Start my own company",
            help="Describe your career aspirations"
        )
        
        # Salary Expectations
        salary_expectations = st.text_input(
            "Salary Expectations",
            value=current_profile.get('salary_expectations', ''),
            placeholder="$50,000-$70,000",
            help="Your expected salary range"
        )
        
        # Resume Upload
        st.markdown("---")
        st.subheader("📄 Resume")
        
        if current_profile.get('resume_path') and os.path.exists(current_profile.get('resume_path', '')):
            resume_filename = os.path.basename(current_profile.get('resume_path', ''))
            st.success(f"✅ Current Resume: **{resume_filename}**")
            st.info("Click the button below to upload a new resume and replace the current one.")
        else:
            st.info("No resume uploaded yet. Upload your resume below.")
        
        # Button to trigger file uploader
        if st.button("📤 Upload/Update Resume", key="upload_resume_btn_sidebar", use_container_width=True):
            st.session_state.show_resume_uploader_sidebar = True
        
        # Show file uploader when button is clicked
        if st.session_state.get('show_resume_uploader_sidebar', False):
            uploaded_resume = st.file_uploader(
                "Select resume file (PDF, DOC, or DOCX)",
                type=['pdf', 'doc', 'docx'],
                key="resume_upload_sidebar",
                help="Upload your resume file"
            )
            
            if uploaded_resume is not None:
                os.makedirs("resumes", exist_ok=True)
                resume_filename = f"{username}_{uploaded_resume.name}"
                resume_path = os.path.join("resumes", resume_filename)
                with open(resume_path, "wb") as f:
                    f.write(uploaded_resume.getbuffer())
                st.success(f"✅ Resume uploaded successfully: {uploaded_resume.name}")
                current_profile['resume_path'] = resume_path
                save_resume_path(username, resume_path)
                st.session_state.show_resume_uploader_sidebar = False
                st.rerun()
        
        # Update user profile
        if st.button("💾 Update Profile"):
            new_profile = {
                "skills": [skill.strip() for skill in skills_input.split(",") if skill.strip()],
                "experience_level": experience_level,
                "industry": industry,
                "location": location,
                "job_type": job_type,
                "career_goals": career_goals,
                "salary_expectations": salary_expectations
            }
            
            # Include resume path if it exists
            if current_profile.get('resume_path'):
                new_profile['resume_path'] = current_profile['resume_path']
            
            # Update session state
            st.session_state.user_profile = new_profile
            
            # Save to JSON file
            success, message = update_user_profile(username, new_profile)
            if success:
                if st.session_state.ai_agent:
                    st.session_state.ai_agent.set_user_profile(new_profile)
                st.success("✅ " + message)
            else:
                st.error("❌ " + message)
        
        st.markdown("---")
    
    # Main content area - Show matched jobs for returning users
    if st.session_state.scraping_in_progress:
        st.markdown('<div class="ai-status">🤖 AI is working its magic... Please wait while we find your perfect matches!</div>', unsafe_allow_html=True)
        
        # Create progress bar
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        try:
            # Run AI job search
            status_text.text("🤖 AI is analyzing your profile...")
            progress_bar.progress(0.2)
            
            status_text.text("🔍 AI is generating smart keywords...")
            progress_bar.progress(0.4)
            
            status_text.text("🌐 Scraping job websites...")
            progress_bar.progress(0.6)
            
            # Show which sites are being scraped
            cities = [
                "City of Tempe", "City of Phoenix", "City of Mesa", "Apache Junction",
                "City of Scottsdale", "Cottonwood", "Pima County", "Buckeye",
                "Goodyear", "Snowflake", "City of Prescott", "Flagstaff",
                "Nogales", "El Mirage", "Avondale"
            ]
            
            sites_container = st.empty()
            with sites_container.container():
                st.markdown("### 🌐 Scraping City Websites:")
                for city in cities:
                    st.markdown(f"  - 🔄 {city}...")
            
            # Run async function
            job_matches = asyncio.run(
                st.session_state.ai_agent.intelligent_job_search(st.session_state.user_profile)
            )
            
            # Update site status to show completion
            with sites_container.container():
                st.markdown("### ✅ Completed Scraping:")
                jobs_by_city = {}
                for job in [m.job_data for m in job_matches]:
                    city = job.get('source', 'Unknown')
                    jobs_by_city[city] = jobs_by_city.get(city, 0) + 1
                
                for city in cities:
                    count = jobs_by_city.get(city, 0)
                    if count > 0:
                        st.markdown(f"  - ✅ {city}: {count} jobs found")
                    else:
                        st.markdown(f"  - ⚠️ {city}: No jobs found")
            
            status_text.text("🧠 AI is calculating match scores...")
            progress_bar.progress(0.8)
            
            st.session_state.job_matches = job_matches
            st.session_state.scraping_in_progress = False
            
            progress_bar.progress(1.0)
            status_text.text("✅ AI search completed!")
            
            # Clear progress indicators
            progress_bar.empty()
            status_text.empty()
            sites_container.empty()
            
            st.success(f"🎉 Found {len(job_matches)} AI-matched jobs!")
            st.balloons()  # Celebrate!
            st.rerun()
            
        except Exception as e:
            st.error(f"❌ Error during AI search: {e}")
            st.session_state.scraping_in_progress = False
            progress_bar.empty()
            status_text.empty()
            if 'sites_container' in locals():
                sites_container.empty()
        return
    
    # Display matched jobs if available
    if st.session_state.job_matches:
        display_job_matches()
    else:
        # No jobs yet - show centered start button
        st.markdown("<br>", unsafe_allow_html=True)
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            st.markdown("<div style='text-align: center;'>", unsafe_allow_html=True)
            if st.button("🤖 Start AI Job Search", type="primary", use_container_width=True, key="start_search_btn"):
                if not st.session_state.api_key:
                    st.error("❌ Gemini API key not configured. Please set GEMINI_API_KEY in .env file or in the code.")
                elif not st.session_state.ai_agent:
                    st.error("❌ AI Agent not initialized. Please check the API key configuration.")
                elif not st.session_state.user_profile:
                    st.error("❌ Please update your profile in the sidebar first!")
                else:
                    st.session_state.scraping_in_progress = True
                    st.session_state.job_matches = []
                    st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)
            
            if not st.session_state.api_key:
                st.error("⚠️ Gemini API key not configured. Please set GEMINI_API_KEY in .env file or in the code.")
            elif not st.session_state.user_profile:
                st.info("💡 Please complete your profile in the sidebar to start finding jobs!")
            else:
                st.info("💡 Click the button above to start your AI-powered job search!")
    
    return


def display_job_matches():
    """Display job matches with match scores"""
    job_matches = st.session_state.job_matches
    
    # Sort by match score (highest first)
    job_matches = sorted(job_matches, key=lambda x: x.match_score, reverse=True)
    
    # AI Summary Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Matches", len(job_matches))
    
    with col2:
        high_matches = len([m for m in job_matches if m.match_score >= 80])
        st.metric("High Matches (80+)", high_matches)
    
    with col3:
        avg_score = sum(m.match_score for m in job_matches) / len(job_matches) if job_matches else 0
        st.metric("Avg Match Score", f"{avg_score:.1f}")
    
    with col4:
        unique_companies = len(set(m.job_data['company'] for m in job_matches))
        st.metric("Unique Companies", unique_companies)
    
    st.markdown("---")
    st.subheader(f"🎯 Top Matched Jobs ({len(job_matches)} results)")
    
    # Filters and Sort
    col1, col2, col3 = st.columns(3)
    with col1:
        min_score = st.slider("Minimum Match Score", 0, 100, 0, help="Filter jobs by minimum match score. Set to 0 to see all jobs.")
        filtered_matches = [m for m in job_matches if m.match_score >= min_score]
    with col2:
        search_term = st.text_input("🔍 Search jobs", placeholder="Enter keywords...")
        if search_term:
            filtered_matches = [m for m in filtered_matches if search_term.lower() in m.job_data['title'].lower() or search_term.lower() in m.job_data['company'].lower()]
    with col3:
        sort_option = st.selectbox(
            "Sort by",
            ["Match Score (High to Low)", "Match Score (Low to High)", "Company A-Z", "Company Z-A", "Title A-Z", "Title Z-A"],
            key="sort_jobs"
        )
        
        # Apply sorting
        if sort_option == "Match Score (High to Low)":
            filtered_matches = sorted(filtered_matches, key=lambda x: x.match_score, reverse=True)
        elif sort_option == "Match Score (Low to High)":
            filtered_matches = sorted(filtered_matches, key=lambda x: x.match_score, reverse=False)
        elif sort_option == "Company A-Z":
            filtered_matches = sorted(filtered_matches, key=lambda x: x.job_data['company'])
        elif sort_option == "Company Z-A":
            filtered_matches = sorted(filtered_matches, key=lambda x: x.job_data['company'], reverse=True)
        elif sort_option == "Title A-Z":
            filtered_matches = sorted(filtered_matches, key=lambda x: x.job_data['title'])
        elif sort_option == "Title Z-A":
            filtered_matches = sorted(filtered_matches, key=lambda x: x.job_data['title'], reverse=True)
    
    # Display jobs - show all jobs with match scores, even if filters reduce the list
    if not filtered_matches:
        if job_matches:
            st.warning(f"No jobs match your current filters (showing {len(job_matches)} total jobs found). Try adjusting the minimum match score or search term.")
            # Show all jobs anyway if filters are too strict
            st.info("💡 Showing all jobs below (adjust filters to refine results):")
            filtered_matches = job_matches
        else:
            st.warning("No jobs were found. Please try again or adjust your profile.")
            return
    
    for job_match in filtered_matches:
        display_ai_job_card(job_match)


def show_profile_update():
    """Show profile update page"""
    username = st.session_state.current_user['username']
    
    st.markdown('<h1 class="main-header">⚙️ Update Profile</h1>', unsafe_allow_html=True)
    
    if st.button("← Back to Dashboard", key="back_to_dashboard_top"):
        st.session_state.page = 'dashboard'
        st.rerun()
    
    current_profile = st.session_state.user_profile
    
    # Interests
    st.subheader("🎯 Interests")
    interests_options = [
        "Software Development", "Data Science", "Machine Learning", "Web Development",
        "Mobile Development", "DevOps", "Cybersecurity", "Cloud Computing",
        "UI/UX Design", "Product Management", "Marketing", "Sales",
        "Finance", "Healthcare", "Education", "Consulting"
    ]
    selected_interests = st.multiselect(
        "Select your interests",
        interests_options,
        default=current_profile.get('interests', [])
    )
    
    # Locations
    st.subheader("📍 Preferred Locations")
    locations_input = st.text_area(
        "Locations",
        value=", ".join(current_profile.get('locations', [])) if current_profile.get('locations') else "",
        placeholder="New York, NY\nSan Francisco, CA\nRemote"
    )
    
    # Bachelor's degree
    st.subheader("🎓 Education")
    has_bachelors = st.toggle(
        "I have a Bachelor's degree",
        value=current_profile.get('has_bachelors', False)
    )
    
    # Resume
    st.subheader("📄 Resume")
    
    if current_profile.get('resume_path') and os.path.exists(current_profile.get('resume_path', '')):
        resume_filename = os.path.basename(current_profile.get('resume_path', ''))
        st.success(f"✅ Current Resume: **{resume_filename}**")
        st.info("Click the button below to upload a new resume and replace the current one.")
    else:
        st.info("No resume uploaded yet. Upload your resume below.")
    
    # Button to trigger file uploader
    if st.button("📤 Upload/Update Resume", key="upload_resume_btn_update", use_container_width=True):
        st.session_state.show_resume_uploader_update = True
    
    # Show file uploader when button is clicked
    if st.session_state.get('show_resume_uploader_update', False):
        uploaded_file = st.file_uploader(
            "Select resume file (PDF, DOC, or DOCX)",
            type=['pdf', 'doc', 'docx'],
            key="resume_update",
            help="Upload your resume file"
        )
        
        if uploaded_file is not None:
            os.makedirs("resumes", exist_ok=True)
            resume_filename = f"{username}_{uploaded_file.name}"
            resume_path = os.path.join("resumes", resume_filename)
            with open(resume_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
            st.success(f"✅ Resume uploaded successfully: {uploaded_file.name}")
            current_profile['resume_path'] = resume_path
            save_resume_path(username, resume_path)
            st.session_state.show_resume_uploader_update = False
            st.rerun()
    
    # Skills and other fields
    st.subheader("💼 Additional Information")
    skills_input = st.text_area(
        "Skills (comma-separated)",
        value=", ".join(current_profile.get('skills', [])) if isinstance(current_profile.get('skills'), list) else current_profile.get('skills', ''),
        placeholder="Python, JavaScript, SQL"
    )
    
    experience_level = st.selectbox(
        "Experience Level",
        ["entry", "junior", "mid", "senior"],
        index=["entry", "junior", "mid", "senior"].index(current_profile.get('experience_level', 'entry')) if current_profile.get('experience_level') in ["entry", "junior", "mid", "senior"] else 0
    )
    
    industry = st.text_input("Industry", value=current_profile.get('industry', ''))
    career_goals = st.text_area("Career Goals", value=current_profile.get('career_goals', ''))
    
    if st.button("💾 Save Changes", type="primary", use_container_width=True):
        # Parse locations
        locations = []
        if locations_input:
            for loc in locations_input.replace('\n', ',').split(','):
                loc = loc.strip()
                if loc:
                    locations.append(loc)
        
        updated_profile = {
            **current_profile,
            "interests": selected_interests,
            "locations": locations,
            "has_bachelors": has_bachelors,
            "skills": [skill.strip() for skill in skills_input.split(",") if skill.strip()],
            "experience_level": experience_level,
            "industry": industry,
            "career_goals": career_goals
        }
        
        success, message = update_user_profile(username, updated_profile)
        if success:
            st.session_state.user_profile = updated_profile
            st.session_state.current_user['profile'] = updated_profile
            st.success("✅ Profile updated!")
            st.info("💡 Your job matches will be updated on the dashboard")
            if st.button("← Back to Dashboard", key="back_to_dashboard_bottom"):
                st.session_state.page = 'dashboard'
                st.rerun()
        else:
            st.error("❌ " + message)


def main():
    # Route to appropriate page
    if st.session_state.page == 'homepage':
        show_homepage()
    elif st.session_state.page == 'login':
        show_login_page()
    elif st.session_state.page == 'signup':
        show_signup_page()
    elif st.session_state.page == 'onboarding':
        show_onboarding()
    elif st.session_state.page == 'profile':
        show_profile_update()
    elif st.session_state.page == 'dashboard':
        show_dashboard()
    else:
        # Default to homepage
        st.session_state.page = 'homepage'
        show_homepage()

if __name__ == "__main__":
    main()