import streamlit as st
import pandas as pd
from ai_job_agent import AIJobAgent, JobMatch
import asyncio
import json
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

# Page configuration
st.set_page_config(
    page_title="AI-Powered Job Scraper",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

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
    }
    .job-title {
        font-size: 1.3rem;
        font-weight: bold;
        margin-bottom: 0.5rem;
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
        font-size: 1.5rem;
        font-weight: bold;
        text-align: center;
        background: rgba(255,255,255,0.2);
        padding: 0.5rem;
        border-radius: 10px;
        margin: 0.5rem 0;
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

def display_ai_job_card(job_match: JobMatch):
    """Display an AI-enhanced job card with match analysis"""
    job = job_match.job_data
    
    # Determine match score color
    if job_match.match_score >= 80:
        score_color = "#28a745"  # Green
    elif job_match.match_score >= 60:
        score_color = "#ffc107"  # Yellow
    else:
        score_color = "#dc3545"  # Red
    
    st.markdown(f"""
    <div class="ai-job-card">
        <div class="job-title">{job['title']}</div>
        <div class="job-company">🏢 {job['company']}</div>
        <div class="job-location">📍 {job['location']}</div>
        <div class="match-score" style="color: {score_color};">🤖 AI Match: {job_match.match_score}/100</div>
        
        <div class="ai-insights">
            <strong>🎯 AI Summary:</strong><br>
            {job_match.ai_summary}
        </div>
        
        <div class="ai-insights">
            <strong>✅ Why This Matches:</strong><br>
            {''.join([f'<span class="match-reason">{reason}</span>' for reason in job_match.match_reasons[:3]])}
        </div>
        
        <div class="ai-insights">
            <strong>⚠️ Skill Gaps:</strong><br>
            {''.join([f'<span class="skill-gap">{gap}</span>' for gap in job_match.skill_gaps[:3]])}
        </div>
        
        <div class="ai-insights">
            <strong>💡 Recommendations:</strong><br>
            {''.join([f'<span class="recommendation">{rec}</span>' for rec in job_match.recommendations[:3]])}
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Job description
    if job['description'] != 'No description available':
        with st.expander("📋 Job Description"):
            st.write(job['description'])
    
    # AI-generated application tips
    with st.expander("🤖 AI Application Tips"):
        tips = st.session_state.ai_agent.generate_application_tips(job, st.session_state.user_profile)
        for i, tip in enumerate(tips, 1):
            st.write(f"{i}. {tip}")
    
    # Job link button
    st.markdown(f"[🚀 Apply Now]({job['url']})")
    
    # Feedback section
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button(f"👍 Good Match", key=f"good_{job['title']}"):
            st.success("Thanks for the feedback! This helps improve recommendations.")
    with col2:
        if st.button(f"👎 Not Relevant", key=f"bad_{job['title']}"):
            st.warning("Thanks for the feedback! We'll improve future recommendations.")
    with col3:
        if st.button(f"💾 Save Job", key=f"save_{job['title']}"):
            st.info("Job saved to your favorites!")
    
    st.markdown("---")

def show_homepage():
    """Display homepage with features overview"""
    st.markdown('<h1 class="main-header">🤖 AI-Powered Job Scraper</h1>', unsafe_allow_html=True)
    
    st.markdown("""
    <div style="text-align: center; margin: 2rem 0;">
        <h2>Find Your Perfect Job Match with AI</h2>
        <p style="font-size: 1.2rem; color: #666;">Intelligent job matching powered by artificial intelligence</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Features section
    st.markdown("## ✨ Key Features")
    
    col1, col2, col3 = st.columns(3)
    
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
        ### 🔍 Multi-Source Search
        - Indeed
        - LinkedIn
        - Glassdoor
        - SimplyHired
        """)
    
    with col3:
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
    st.markdown('<h1 class="main-header">🔐 Login</h1>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.subheader("Login to Your Account")
        username = st.text_input("Username", key="login_username")
        password = st.text_input("Password", type="password", key="login_password")
        
        if st.button("Login", type="primary", use_container_width=True):
            if username and password:
                success, message, user_data = verify_credentials(username, password)
                if success:
                    st.session_state.logged_in = True
                    st.session_state.current_user = user_data
                    st.session_state.user_profile = user_data.get('profile', {})
                    # Load saved API key if exists
                    saved_api_key = get_user_api_key(username)
                    if saved_api_key:
                        st.session_state.api_key = saved_api_key
                    
                    # Check if profile is complete
                    if not user_data.get('profile_complete', False):
                        st.session_state.page = 'onboarding'
                    else:
                        st.session_state.page = 'dashboard'
                        # Auto-load jobs for returning users
                        if st.session_state.api_key and st.session_state.user_profile:
                            load_user_jobs()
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
                st.info("💡 Next: Enter your OpenAI API key to start using AI features")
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
    col1, col2, col3 = st.columns([3, 1, 1])
    with col1:
        st.markdown('<h1 class="main-header">🤖 Your Job Matches</h1>', unsafe_allow_html=True)
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("⚙️ Update Profile", use_container_width=True):
            st.session_state.page = 'profile'
            st.rerun()
    with col3:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🚪 Logout", use_container_width=True):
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
        st.header("🤖 AI Configuration")
        
        # Initialize API key in session state
        if 'api_key' not in st.session_state:
            st.session_state.api_key = ""
            # Try to load saved API key for this user
            saved_key = get_user_api_key(username)
            if saved_key:
                st.session_state.api_key = saved_key
        
        # Check for API key in environment variables first (optional fallback)
        env_api_key = os.getenv("OPENAI_API_KEY")
        if env_api_key and not st.session_state.api_key:
            st.session_state.api_key = env_api_key
        
        # API Key input field
        api_key_input = st.text_input(
            "🔑 OpenAI API Key",
            value=st.session_state.api_key,
            type="password",
            help="Enter your OpenAI API key. Get one at https://platform.openai.com/api-keys",
            placeholder="sk-..."
        )
        
        # Update session state when API key changes
        if api_key_input != st.session_state.api_key:
            st.session_state.api_key = api_key_input
            # Save API key to user profile
            if st.session_state.api_key:
                save_user_api_key(username, st.session_state.api_key)
            # Reset AI agent if API key changes
            if st.session_state.ai_agent:
                st.session_state.ai_agent = None
        
        # Initialize or update AI agent
        if st.session_state.api_key:
            if not st.session_state.ai_agent:
                try:
                    st.session_state.ai_agent = AIJobAgent(st.session_state.api_key)
                    st.success("✅ AI Agent initialized!")
                except Exception as e:
                    st.error(f"❌ Error initializing AI agent: {e}")
                    st.info("💡 Please check your API key and try again")
            else:
                st.success("✅ AI Agent ready!")
        else:
            st.warning("⚠️ Please enter your OpenAI API key to use AI features")
            st.info("💡 Get your API key at: https://platform.openai.com/api-keys")
            if env_api_key:
                st.info("💡 Or set OPENAI_API_KEY in your .env file for automatic loading")
        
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
        
        # AI Search Controls
        st.subheader("🔍 AI Search")
        
        if st.button("🤖 Start AI Job Search", type="primary"):
            if not st.session_state.ai_agent:
                st.error("❌ Please enter your OpenAI API key in the field above!")
            elif not st.session_state.user_profile:
                st.error("❌ Please update your profile first!")
            else:
                st.session_state.scraping_in_progress = True
                st.session_state.job_matches = []
                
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
                    
                    # Run async function
                    job_matches = asyncio.run(
                        st.session_state.ai_agent.intelligent_job_search(st.session_state.user_profile)
                    )
                    
                    status_text.text("🧠 AI is calculating match scores...")
                    progress_bar.progress(0.8)
                    
                    st.session_state.job_matches = job_matches
                    st.session_state.scraping_in_progress = False
                    
                    progress_bar.progress(1.0)
                    status_text.text("✅ AI search completed!")
                    
                    st.success(f"🎉 Found {len(job_matches)} AI-matched jobs!")
                    
                except Exception as e:
                    st.error(f"❌ Error during AI search: {e}")
                    st.session_state.scraping_in_progress = False
    
    # Main content area - Show matched jobs for returning users
    if st.session_state.scraping_in_progress:
        st.markdown('<div class="ai-status">🤖 AI is working its magic... Please wait while we find your perfect matches!</div>', unsafe_allow_html=True)
        return
    
    # Display matched jobs if available
    if st.session_state.job_matches:
        display_job_matches()
    else:
        # No jobs yet - show instructions
        if st.session_state.api_key and st.session_state.user_profile:
            st.info("💡 Click 'Start AI Job Search' in the sidebar to find your perfect job matches!")
        else:
            st.info("💡 Please enter your OpenAI API key and complete your profile to start finding jobs!")
    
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
    
    # Filters
    col1, col2 = st.columns(2)
    with col1:
        min_score = st.slider("Minimum Match Score", 0, 100, 60)
        filtered_matches = [m for m in job_matches if m.match_score >= min_score]
    with col2:
        search_term = st.text_input("🔍 Search jobs", placeholder="Enter keywords...")
        if search_term:
            filtered_matches = [m for m in filtered_matches if search_term.lower() in m.job_data['title'].lower() or search_term.lower() in m.job_data['company'].lower()]
    
    # Display jobs
    if not filtered_matches:
        st.warning("No jobs match your filters. Try adjusting your criteria.")
        return
    
    for job_match in filtered_matches:
        display_ai_job_card(job_match)


def show_profile_update():
    """Show profile update page"""
    username = st.session_state.current_user['username']
    
    st.markdown('<h1 class="main-header">⚙️ Update Profile</h1>', unsafe_allow_html=True)
    
    if st.button("← Back to Dashboard"):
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
    if current_profile.get('resume_path'):
        st.info(f"Current resume: {os.path.basename(current_profile.get('resume_path', ''))}")
    
    uploaded_file = st.file_uploader(
        "Upload new resume (PDF, DOC, or DOCX)",
        type=['pdf', 'doc', 'docx'],
        key="resume_update"
    )
    
    if uploaded_file is not None:
        os.makedirs("resumes", exist_ok=True)
        resume_filename = f"{username}_{uploaded_file.name}"
        resume_path = os.path.join("resumes", resume_filename)
        with open(resume_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        st.success(f"✅ Resume uploaded: {uploaded_file.name}")
        current_profile['resume_path'] = resume_path
    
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
            if st.button("← Back to Dashboard"):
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
        - Calculates match scores (0-100) for each job
        - Identifies skill gaps and provides recommendations
        
        #### 🎯 **Smart Search**
        - Generates optimal keywords based on your profile
        - Optimizes scraping strategy for better results
        - Learns from your feedback to improve recommendations
        
        #### 📊 **Market Analysis**
        - Analyzes job market trends
        - Identifies hot job markets and top companies
        - Provides salary insights and skill demand patterns
        
        #### 💡 **Personalized Tips**
        - AI-generated application tips for each job
        - Career advice based on your goals
        - Skill development recommendations
        
        #### 🔄 **Continuous Learning**
        - Learns from your feedback
        - Improves recommendations over time
        - Adapts to your preferences and career growth
        """)
        return
    
    # Display AI-enhanced results
    job_matches = st.session_state.job_matches
    
    # AI Summary Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total AI Matches", len(job_matches))
    
    with col2:
        high_matches = len([m for m in job_matches if m.match_score >= 80])
        st.metric("High Matches (80+)", high_matches)
    
    with col3:
        avg_score = sum(m.match_score for m in job_matches) / len(job_matches)
        st.metric("Avg Match Score", f"{avg_score:.1f}")
    
    with col4:
        unique_companies = len(set(m.job_data['company'] for m in job_matches))
        st.metric("Unique Companies", unique_companies)
    
    # AI Filters
    st.subheader("🤖 AI-Powered Filters")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        # Match score filter
        min_score = st.slider("Minimum Match Score", 0, 100, 60)
        filtered_matches = [m for m in job_matches if m.match_score >= min_score]
    
    with col2:
        # Company filter
        companies = sorted(list(set(m.job_data['company'] for m in job_matches)))
        selected_companies = st.multiselect(
            "Filter by Company",
            companies,
            default=companies[:5] if len(companies) > 5 else companies
        )
        if selected_companies:
            filtered_matches = [m for m in filtered_matches if m.job_data['company'] in selected_companies]
    
    with col3:
        # Source filter
        sources = sorted(list(set(m.job_data['source'] for m in job_matches)))
        selected_sources = st.multiselect(
            "Filter by Source",
            sources,
            default=sources
        )
        if selected_sources:
            filtered_matches = [m for m in filtered_matches if m.job_data['source'] in selected_sources]
    
    # Search within results
    search_term = st.text_input("🔍 Search within AI results", placeholder="Enter keywords...")
    if search_term:
        filtered_matches = [m for m in filtered_matches if search_term.lower() in m.job_data['title'].lower()]
    
    # Display filtered results
    st.subheader(f"🤖 AI-Matched Jobs ({len(filtered_matches)} results)")
    
    if not filtered_matches:
        st.warning("No jobs match your current AI filters. Try adjusting your criteria.")
        return
    
    # Sort options
    sort_option = st.selectbox(
        "Sort by",
        ["AI Match Score", "Company A-Z", "Company Z-A", "Title A-Z", "Title Z-A"]
    )
    
    if sort_option == "AI Match Score":
        filtered_matches.sort(key=lambda x: x.match_score, reverse=True)
    elif sort_option == "Company A-Z":
        filtered_matches.sort(key=lambda x: x.job_data['company'])
    elif sort_option == "Company Z-A":
        filtered_matches.sort(key=lambda x: x.job_data['company'], reverse=True)
    elif sort_option == "Title A-Z":
        filtered_matches.sort(key=lambda x: x.job_data['title'])
    elif sort_option == "Title Z-A":
        filtered_matches.sort(key=lambda x: x.job_data['title'], reverse=True)
    
    # Display AI-enhanced job cards
    for job_match in filtered_matches:
        display_ai_job_card(job_match)
    
    # AI Analytics
    if len(job_matches) > 0:
        st.subheader("🤖 AI Analytics")
        
        # Create DataFrame for analysis
        df = pd.DataFrame([
            {
                'title': m.job_data['title'],
                'company': m.job_data['company'],
                'location': m.job_data['location'],
                'source': m.job_data['source'],
                'match_score': m.match_score
            }
            for m in job_matches
        ])
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Match score distribution
            fig_score = px.histogram(
                df, 
                x='match_score',
                title="AI Match Score Distribution",
                color_discrete_sequence=['#667eea'],
                nbins=20
            )
            fig_score.update_layout(xaxis_title="Match Score", yaxis_title="Number of Jobs")
            st.plotly_chart(fig_score, use_container_width=True)
        
        with col2:
            # Top companies by average match score
            company_scores = df.groupby('company')['match_score'].mean().sort_values(ascending=False).head(10)
            fig_company = px.bar(
                x=company_scores.values,
                y=company_scores.index,
                orientation='h',
                title="Top Companies by AI Match Score",
                color=company_scores.values,
                color_continuous_scale='Viridis'
            )
            fig_company.update_layout(yaxis={'categoryorder': 'total ascending'})
            st.plotly_chart(fig_company, use_container_width=True)
        
        # Match score by source
        source_scores = df.groupby('source')['match_score'].mean()
        fig_source = px.bar(
            x=source_scores.index,
            y=source_scores.values,
            title="Average AI Match Score by Source",
            color=source_scores.values,
            color_continuous_scale='Blues'
        )
        st.plotly_chart(fig_source, use_container_width=True)

if __name__ == "__main__":
    main()
