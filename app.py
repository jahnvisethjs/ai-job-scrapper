import streamlit as st
import pandas as pd
from job_scraper import JobScraper
import time
from datetime import datetime
import plotly.express as px
import plotly.graph_objects as go

# Page configuration
st.set_page_config(
    page_title="Entry-Level Job Scraper",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .job-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
        border-left: 4px solid #1f77b4;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .job-title {
        font-size: 1.2rem;
        font-weight: bold;
        color: #2c3e50;
        margin-bottom: 0.5rem;
    }
    .job-company {
        font-size: 1rem;
        color: #7f8c8d;
        margin-bottom: 0.3rem;
    }
    .job-location {
        font-size: 0.9rem;
        color: #95a5a6;
        margin-bottom: 0.3rem;
    }
    .job-salary {
        font-size: 0.9rem;
        color: #27ae60;
        font-weight: bold;
        margin-bottom: 0.5rem;
    }
    .job-source {
        font-size: 0.8rem;
        color: #e74c3c;
        font-weight: bold;
    }
    .stButton > button {
        background-color: #1f77b4;
        color: white;
        border-radius: 5px;
        border: none;
        padding: 0.5rem 1rem;
        font-weight: bold;
    }
    .stButton > button:hover {
        background-color: #1565c0;
    }
    .metric-card {
        background-color: #ffffff;
        padding: 1rem;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'jobs_data' not in st.session_state:
    st.session_state.jobs_data = []
if 'scraping_in_progress' not in st.session_state:
    st.session_state.scraping_in_progress = False

def display_job_card(job):
    """Display a single job card with styling"""
    st.markdown(f"""
    <div class="job-card">
        <div class="job-title">{job['title']}</div>
        <div class="job-company">🏢 {job['company']}</div>
        <div class="job-location">📍 {job['location']}</div>
        <div class="job-salary">💰 {job['salary']}</div>
        <div class="job-source">📊 Source: {job['source']}</div>
    </div>
    """, unsafe_allow_html=True)
    
    # Job description
    if job['description'] != 'No description available':
        with st.expander("Job Description"):
            st.write(job['description'])
    
    # Job link button
    st.markdown(f"[🔗 Apply Now]({job['url']})")
    st.markdown("---")

def main():
    # Header
    st.markdown('<h1 class="main-header">💼 Entry-Level Job Scraper</h1>', unsafe_allow_html=True)
    
    # Sidebar for controls
    with st.sidebar:
        st.header("🔧 Search Controls")
        
        # Search parameters
        keywords = st.text_input(
            "Keywords", 
            value="entry level",
            help="Enter job search keywords (e.g., 'entry level software engineer')"
        )
        
        location = st.text_input(
            "Location", 
            value="United States",
            help="Enter job location"
        )
        
        # Source selection
        st.subheader("📊 Job Sources")
        scrape_indeed = st.checkbox("Indeed", value=True)
        scrape_linkedin = st.checkbox("LinkedIn", value=True)
        scrape_glassdoor = st.checkbox("Glassdoor", value=True)
        scrape_simplyhired = st.checkbox("SimplyHired", value=True)
        
        # Scrape button
        if st.button("🔍 Scrape Jobs", type="primary"):
            if not any([scrape_indeed, scrape_linkedin, scrape_glassdoor, scrape_simplyhired]):
                st.error("Please select at least one job source!")
            else:
                st.session_state.scraping_in_progress = True
                st.session_state.jobs_data = []
                
                # Create progress bar
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                scraper = JobScraper()
                all_jobs = []
                
                # Scrape selected sources
                sources = []
                if scrape_indeed:
                    sources.append(("Indeed", scraper.scrape_indeed(location, keywords)))
                if scrape_linkedin:
                    sources.append(("LinkedIn", scraper.scrape_linkedin(keywords)))
                if scrape_glassdoor:
                    sources.append(("Glassdoor", scraper.scrape_glassdoor(keywords)))
                if scrape_simplyhired:
                    sources.append(("SimplyHired", scraper.scrape_simplyhired(keywords)))
                
                # Update progress
                for i, (source_name, jobs) in enumerate(sources):
                    status_text.text(f"Scraping {source_name}...")
                    all_jobs.extend(jobs)
                    progress_bar.progress((i + 1) / len(sources))
                    time.sleep(0.5)  # Small delay for better UX
                
                # Filter entry-level jobs
                status_text.text("Filtering entry-level jobs...")
                filtered_jobs = scraper.filter_entry_level_jobs(all_jobs)
                
                # Update session state
                st.session_state.jobs_data = filtered_jobs
                st.session_state.scraping_in_progress = False
                
                # Complete progress
                progress_bar.progress(1.0)
                status_text.text("✅ Scraping completed!")
                
                # Show results summary
                st.success(f"Found {len(filtered_jobs)} entry-level jobs!")
                
                # Save to CSV
                if filtered_jobs:
                    df = pd.DataFrame(filtered_jobs)
                    csv = df.to_csv(index=False)
                    st.download_button(
                        label="📥 Download CSV",
                        data=csv,
                        file_name=f"entry_level_jobs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv"
                    )
    
    # Main content area
    if st.session_state.scraping_in_progress:
        st.info("🔄 Scraping jobs in progress... Please wait.")
        return
    
    if not st.session_state.jobs_data:
        st.info("👆 Use the sidebar to search for entry-level jobs!")
        st.markdown("""
        ### 🚀 How to use this app:
        1. **Enter keywords** - Specify what type of jobs you're looking for
        2. **Set location** - Choose your preferred job location
        3. **Select sources** - Pick which job websites to scrape
        4. **Click "Scrape Jobs"** - Start the scraping process
        5. **View results** - Browse through the found jobs and apply directly!
        
        ### 📊 Supported Job Sources:
        - **Indeed** - Popular job search engine
        - **LinkedIn** - Professional networking platform
        - **Glassdoor** - Company reviews and job listings
        - **SimplyHired** - Simple job search platform
        
        ### ✨ Features:
        - 🔍 **Smart filtering** - Automatically filters for entry-level positions
        - 📊 **Real-time scraping** - Gets the latest job postings
        - 💾 **CSV export** - Download results for offline use
        - 🔗 **Direct links** - Apply to jobs with one click
        - 📱 **Responsive design** - Works on all devices
        """)
        return
    
    # Display results
    jobs_data = st.session_state.jobs_data
    
    # Summary metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Jobs", len(jobs_data))
    
    with col2:
        unique_companies = len(set(job['company'] for job in jobs_data))
        st.metric("Unique Companies", unique_companies)
    
    with col3:
        sources_count = len(set(job['source'] for job in jobs_data))
        st.metric("Sources", sources_count)
    
    with col4:
        jobs_with_salary = len([job for job in jobs_data if job['salary'] != 'Not specified'])
        st.metric("Jobs with Salary", jobs_with_salary)
    
    # Filters
    st.subheader("🔍 Filter Results")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        # Company filter
        companies = sorted(list(set(job['company'] for job in jobs_data)))
        selected_companies = st.multiselect(
            "Filter by Company",
            companies,
            default=companies[:5] if len(companies) > 5 else companies
        )
    
    with col2:
        # Source filter
        sources = sorted(list(set(job['source'] for job in jobs_data)))
        selected_sources = st.multiselect(
            "Filter by Source",
            sources,
            default=sources
        )
    
    with col3:
        # Location filter
        locations = sorted(list(set(job['location'] for job in jobs_data)))
        selected_locations = st.multiselect(
            "Filter by Location",
            locations,
            default=locations[:5] if len(locations) > 5 else locations
        )
    
    # Apply filters
    filtered_jobs = jobs_data
    if selected_companies:
        filtered_jobs = [job for job in filtered_jobs if job['company'] in selected_companies]
    if selected_sources:
        filtered_jobs = [job for job in filtered_jobs if job['source'] in selected_sources]
    if selected_locations:
        filtered_jobs = [job for job in filtered_jobs if job['location'] in selected_locations]
    
    # Search within results
    search_term = st.text_input("🔍 Search within results", placeholder="Enter keywords to search in job titles...")
    if search_term:
        filtered_jobs = [job for job in filtered_jobs if search_term.lower() in job['title'].lower()]
    
    # Display filtered results
    st.subheader(f"📋 Job Listings ({len(filtered_jobs)} results)")
    
    if not filtered_jobs:
        st.warning("No jobs match your current filters. Try adjusting your search criteria.")
        return
    
    # Sort options
    sort_option = st.selectbox(
        "Sort by",
        ["Default", "Company A-Z", "Company Z-A", "Title A-Z", "Title Z-A", "Source"]
    )
    
    if sort_option == "Company A-Z":
        filtered_jobs.sort(key=lambda x: x['company'])
    elif sort_option == "Company Z-A":
        filtered_jobs.sort(key=lambda x: x['company'], reverse=True)
    elif sort_option == "Title A-Z":
        filtered_jobs.sort(key=lambda x: x['title'])
    elif sort_option == "Title Z-A":
        filtered_jobs.sort(key=lambda x: x['title'], reverse=True)
    elif sort_option == "Source":
        filtered_jobs.sort(key=lambda x: x['source'])
    
    # Display jobs
    for i, job in enumerate(filtered_jobs):
        display_job_card(job)
    
    # Analytics section
    if len(jobs_data) > 0:
        st.subheader("📊 Job Analytics")
        
        # Create DataFrame for analysis
        df = pd.DataFrame(jobs_data)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Jobs by source
            source_counts = df['source'].value_counts()
            fig_source = px.pie(
                values=source_counts.values,
                names=source_counts.index,
                title="Jobs by Source",
                color_discrete_sequence=px.colors.qualitative.Set3
            )
            st.plotly_chart(fig_source, use_container_width=True)
        
        with col2:
            # Top companies
            company_counts = df['company'].value_counts().head(10)
            fig_company = px.bar(
                x=company_counts.values,
                y=company_counts.index,
                orientation='h',
                title="Top 10 Companies by Job Count",
                color=company_counts.values,
                color_continuous_scale='Blues'
            )
            fig_company.update_layout(yaxis={'categoryorder': 'total ascending'})
            st.plotly_chart(fig_company, use_container_width=True)
        
        # Jobs by location
        location_counts = df['location'].value_counts().head(15)
        fig_location = px.bar(
            x=location_counts.index,
            y=location_counts.values,
            title="Jobs by Location (Top 15)",
            color=location_counts.values,
            color_continuous_scale='Viridis'
        )
        fig_location.update_xaxis(tickangle=45)
        st.plotly_chart(fig_location, use_container_width=True)

if __name__ == "__main__":
    main()
