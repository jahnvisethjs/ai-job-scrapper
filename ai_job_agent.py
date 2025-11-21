import openai
from typing import List, Dict, Optional, Any
import json
import logging
from dataclasses import dataclass
from datetime import datetime, timedelta
import asyncio
import aiohttp
from job_scraper import JobScraper

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class JobMatch:
    """Represents a job with AI-generated match score and insights"""
    job_data: Dict[str, Any]
    match_score: float
    match_reasons: List[str]
    skill_gaps: List[str]
    recommendations: List[str]
    ai_summary: str

class AIJobAgent:
    """AI-powered job matching and analysis agent"""
    
    def __init__(self, openai_api_key: str):
        self.client = openai.OpenAI(api_key=openai_api_key)
        self.job_scraper = JobScraper()
        self.user_profile = {}
        self.job_history = []
        
    def set_user_profile(self, profile: Dict[str, Any]):
        """Set user profile for personalized matching"""
        self.user_profile = profile
        
    def analyze_job_description(self, job_description: str) -> Dict[str, Any]:
        """Use AI to analyze job description and extract key information"""
        try:
            prompt = f"""
            Analyze this job description and extract:
            1. Required skills (technical and soft skills)
            2. Experience level (entry, mid, senior)
            3. Job type (full-time, part-time, contract, etc.)
            4. Salary range (if mentioned)
            5. Remote work options
            6. Company culture indicators
            7. Growth opportunities
            
            Job Description: {job_description}
            
            Return as JSON format.
            """
            
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3
            )
            
            return json.loads(response.choices[0].message.content)
            
        except Exception as e:
            logger.error(f"Error analyzing job description: {e}")
            return {}
    
    def calculate_match_score(self, job_data: Dict[str, Any], user_profile: Dict[str, Any]) -> JobMatch:
        """Calculate AI-powered match score between job and user profile"""
        try:
            # Analyze job description
            job_analysis = self.analyze_job_description(job_data.get('description', ''))
            
            # Create matching prompt
            prompt = f"""
            Calculate a match score (0-100) between this job and user profile.
            
            Job Details:
            - Title: {job_data.get('title', '')}
            - Company: {job_data.get('company', '')}
            - Location: {job_data.get('location', '')}
            - Description: {job_data.get('description', '')}
            - Analysis: {json.dumps(job_analysis, indent=2)}
            
            User Profile:
            - Skills: {user_profile.get('skills', [])}
            - Experience Level: {user_profile.get('experience_level', 'entry')}
            - Preferred Job Type: {user_profile.get('job_type', 'full-time')}
            - Preferred Location: {user_profile.get('location', '')}
            - Career Goals: {user_profile.get('career_goals', '')}
            - Salary Expectations: {user_profile.get('salary_expectations', '')}
            
            Provide:
            1. Match score (0-100)
            2. Match reasons (why it's a good fit)
            3. Skill gaps (what's missing)
            4. Recommendations (how to improve chances)
            5. AI summary (brief overview)
            
            Return as JSON format.
            """
            
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3
            )
            
            match_data = json.loads(response.choices[0].message.content)
            
            return JobMatch(
                job_data=job_data,
                match_score=match_data.get('match_score', 0),
                match_reasons=match_data.get('match_reasons', []),
                skill_gaps=match_data.get('skill_gaps', []),
                recommendations=match_data.get('recommendations', []),
                ai_summary=match_data.get('ai_summary', '')
            )
            
        except Exception as e:
            logger.error(f"Error calculating match score: {e}")
            return JobMatch(
                job_data=job_data,
                match_score=0,
                match_reasons=[],
                skill_gaps=[],
                recommendations=[],
                ai_summary="Error analyzing job match"
            )
    
    def generate_smart_keywords(self, user_profile: Dict[str, Any]) -> List[str]:
        """Generate intelligent search keywords based on user profile"""
        try:
            prompt = f"""
            Generate 5-10 smart search keywords for job searching based on this user profile:
            
            User Profile:
            - Skills: {user_profile.get('skills', [])}
            - Experience Level: {user_profile.get('experience_level', 'entry')}
            - Industry: {user_profile.get('industry', '')}
            - Career Goals: {user_profile.get('career_goals', '')}
            
            Consider:
            - Entry-level variations
            - Industry-specific terms
            - Skill-based keywords
            - Career progression terms
            
            Return as a JSON array of strings.
            """
            
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7
            )
            
            return json.loads(response.choices[0].message.content)
            
        except Exception as e:
            logger.error(f"Error generating keywords: {e}")
            return ["entry level", "junior", "graduate"]
    
    def optimize_scraping_strategy(self, user_profile: Dict[str, Any]) -> Dict[str, Any]:
        """AI-powered scraping strategy optimization"""
        try:
            prompt = f"""
            Optimize job scraping strategy for this user profile:
            
            User Profile:
            - Skills: {user_profile.get('skills', [])}
            - Experience Level: {user_profile.get('experience_level', 'entry')}
            - Industry: {user_profile.get('industry', '')}
            - Location: {user_profile.get('location', '')}
            - Job Type Preference: {user_profile.get('job_type', 'full-time')}
            
            Provide optimization strategy including:
            1. Best time to scrape (when jobs are posted)
            2. Optimal keywords to use
            3. Which job sites to prioritize
            4. Filtering criteria
            5. Frequency recommendations
            
            Return as JSON format.
            """
            
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3
            )
            
            return json.loads(response.choices[0].message.content)
            
        except Exception as e:
            logger.error(f"Error optimizing strategy: {e}")
            return {}
    
    def generate_application_tips(self, job_data: Dict[str, Any], user_profile: Dict[str, Any]) -> List[str]:
        """Generate personalized application tips for specific jobs"""
        try:
            prompt = f"""
            Generate personalized application tips for this job based on user profile:
            
            Job: {job_data.get('title', '')} at {job_data.get('company', '')}
            Description: {job_data.get('description', '')}
            
            User Profile:
            - Skills: {user_profile.get('skills', [])}
            - Experience Level: {user_profile.get('experience_level', 'entry')}
            - Career Goals: {user_profile.get('career_goals', '')}
            
            Provide 5-7 specific, actionable tips for applying to this job.
            Return as JSON array of strings.
            """
            
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7
            )
            
            return json.loads(response.choices[0].message.content)
            
        except Exception as e:
            logger.error(f"Error generating application tips: {e}")
            return ["Research the company", "Tailor your resume", "Prepare for interviews"]
    
    def analyze_market_trends(self, jobs_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze job market trends from scraped data"""
        try:
            # Aggregate job data
            companies = [job.get('company', '') for job in jobs_data]
            locations = [job.get('location', '') for job in jobs_data]
            salaries = [job.get('salary', '') for job in jobs_data if job.get('salary') != 'Not specified']
            
            prompt = f"""
            Analyze these job market trends and provide insights:
            
            Job Data Summary:
            - Total Jobs: {len(jobs_data)}
            - Companies: {list(set(companies))[:20]}
            - Locations: {list(set(locations))[:20]}
            - Salaries: {salaries[:20]}
            
            Provide analysis on:
            1. Hot job markets (locations with most opportunities)
            2. Top hiring companies
            3. Salary trends
            4. Skill demand patterns
            5. Market recommendations
            
            Return as JSON format.
            """
            
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3
            )
            
            return json.loads(response.choices[0].message.content)
            
        except Exception as e:
            logger.error(f"Error analyzing market trends: {e}")
            return {}
    
    async def intelligent_job_search(self, user_profile: Dict[str, Any]) -> List[JobMatch]:
        """AI-powered intelligent job search"""
        try:
            # Generate smart keywords
            keywords = self.generate_smart_keywords(user_profile)
            
            # Optimize scraping strategy
            strategy = self.optimize_scraping_strategy(user_profile)
            
            # Scrape jobs with multiple keyword variations
            all_jobs = []
            for keyword in keywords[:3]:  # Limit to top 3 keywords
                jobs = self.job_scraper.scrape_all_sources(keyword, user_profile.get('location', 'United States'))
                all_jobs.extend(jobs)
            
            # Remove duplicates
            unique_jobs = []
            seen_titles = set()
            for job in all_jobs:
                if job['title'] not in seen_titles:
                    unique_jobs.append(job)
                    seen_titles.add(job['title'])
            
            # Calculate match scores for all jobs
            job_matches = []
            for job in unique_jobs:
                match = self.calculate_match_score(job, user_profile)
                job_matches.append(match)
            
            # Sort by match score
            job_matches.sort(key=lambda x: x.match_score, reverse=True)
            
            return job_matches
            
        except Exception as e:
            logger.error(f"Error in intelligent job search: {e}")
            return []
    
    def learn_from_feedback(self, job_match: JobMatch, user_feedback: str):
        """Learn from user feedback to improve future recommendations"""
        try:
            prompt = f"""
            Analyze user feedback and update recommendation strategy:
            
            Job: {job_match.job_data.get('title', '')} at {job_match.job_data.get('company', '')}
            Match Score: {job_match.match_score}
            User Feedback: {user_feedback}
            
            Provide insights on:
            1. What went wrong/right with the match
            2. How to improve future recommendations
            3. Updated user profile suggestions
            
            Return as JSON format.
            """
            
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3
            )
            
            return json.loads(response.choices[0].message.content)
            
        except Exception as e:
            logger.error(f"Error learning from feedback: {e}")
            return {}

# Example usage
if __name__ == "__main__":
    # Initialize AI agent (you'll need to set your OpenAI API key)
    agent = AIJobAgent(openai_api_key="your-api-key-here")
    
    # Set user profile
    user_profile = {
        "skills": ["Python", "JavaScript", "SQL", "Machine Learning"],
        "experience_level": "entry",
        "industry": "Technology",
        "location": "United States",
        "job_type": "full-time",
        "career_goals": "Become a data scientist",
        "salary_expectations": "$50,000-$70,000"
    }
    
    agent.set_user_profile(user_profile)
    
    # Run intelligent job search
    matches = asyncio.run(agent.intelligent_job_search(user_profile))
    
    print(f"Found {len(matches)} job matches")
    for match in matches[:5]:  # Show top 5 matches
        print(f"\nJob: {match.job_data['title']}")
        print(f"Company: {match.job_data['company']}")
        print(f"Match Score: {match.match_score}/100")
        print(f"AI Summary: {match.ai_summary}")
        print(f"Match Reasons: {', '.join(match.match_reasons)}")
        print(f"Skill Gaps: {', '.join(match.skill_gaps)}")
        print("-" * 50)
