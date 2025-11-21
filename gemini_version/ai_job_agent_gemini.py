import google.generativeai as genai
from typing import List, Dict, Optional, Any
import json
import logging
from dataclasses import dataclass
from datetime import datetime
import asyncio
import sys
import os

# Add parent directory to path to import job_scraper
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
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

class AIJobAgentGemini:
    """AI-powered job matching and analysis agent using Google Gemini"""
    
    def __init__(self, gemini_api_key: str):
        """Initialize Gemini AI client"""
        genai.configure(api_key=gemini_api_key)
        self.model = genai.GenerativeModel('gemini-2.5-flash')  # Using Gemini 1.5 Flash (stable, better free tier)
        self.job_scraper = JobScraper()
        self.user_profile = {}
        self.job_history = []
        
    def set_user_profile(self, profile: Dict[str, Any]):
        """Set user profile for personalized matching"""
        self.user_profile = profile
    
    def _calculate_basic_match_score(self, job: Dict[str, Any], user_profile: Dict[str, Any]) -> float:
        """Calculate a basic match score without AI (fallback method)"""
        score = 50.0  # Base score
        
        # Check if job title matches user skills/interests
        job_title = job.get('title', '').lower()
        job_desc = job.get('description', '').lower()
        
        user_skills = [s.lower() for s in user_profile.get('skills', [])]
        user_interests = [i.lower() for i in user_profile.get('interests', [])]
        
        # Add points for skill matches
        for skill in user_skills:
            if skill in job_title or skill in job_desc:
                score += 10
        
        # Add points for interest matches
        for interest in user_interests:
            if interest in job_title or interest in job_desc:
                score += 5
        
        # Check experience level
        exp_level = user_profile.get('experience_level', 'entry').lower()
        if exp_level in ['entry', 'junior']:
            if any(term in job_title for term in ['entry', 'junior', 'associate', 'assistant', 'intern']):
                score += 15
        
        # Cap at 100
        return min(score, 100.0)
    
    def _call_gemini(self, prompt: str, temperature: float = 0.3, max_retries: int = 3) -> str:
        """Helper method to call Gemini API with retry logic for rate limits"""
        import time
        
        for attempt in range(max_retries):
            try:
                response = self.model.generate_content(
                    prompt,
                    generation_config=genai.types.GenerationConfig(
                        temperature=temperature,
                    )
                )
                return response.text
            except Exception as e:
                error_str = str(e)
                
                # Check if it's a rate limit error (429)
                if "429" in error_str or "quota" in error_str.lower() or "rate limit" in error_str.lower():
                    # Extract retry delay from error if available
                    retry_delay = 15  # Default 15 seconds
                    if "retry in" in error_str.lower():
                        try:
                            # Try to extract the retry delay from the error message
                            import re
                            match = re.search(r'retry in ([\d.]+)s', error_str.lower())
                            if match:
                                retry_delay = float(match.group(1)) + 2  # Add 2 seconds buffer
                        except:
                            pass
                    
                    if attempt < max_retries - 1:
                        logger.warning(f"Rate limit hit. Retrying in {retry_delay:.1f} seconds... (Attempt {attempt + 1}/{max_retries})")
                        time.sleep(retry_delay)
                        continue
                    else:
                        logger.error(f"Rate limit exceeded after {max_retries} attempts. Please wait and try again later.")
                        raise Exception(f"API quota/rate limit exceeded. Please wait a few minutes and try again. Error: {error_str[:200]}")
                else:
                    # For other errors, log and raise immediately
                    logger.error(f"Error calling Gemini API: {e}")
                    raise
        
        raise Exception("Failed to call Gemini API after retries")
    
    def _parse_json_response(self, text: str) -> Dict[str, Any]:
        """Parse JSON from Gemini response, handling markdown code blocks"""
        try:
            # Remove markdown code blocks if present
            text = text.strip()
            if text.startswith("```json"):
                text = text[7:]
            elif text.startswith("```"):
                text = text[3:]
            if text.endswith("```"):
                text = text[:-3]
            text = text.strip()
            
            return json.loads(text)
        except json.JSONDecodeError as e:
            logger.error(f"Error parsing JSON response: {e}")
            logger.error(f"Response text: {text[:500]}")
            return {}
    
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
            
            Return ONLY valid JSON format with no markdown or code blocks. Use this structure:
            {{
                "required_skills": ["skill1", "skill2"],
                "experience_level": "entry",
                "job_type": "full-time",
                "salary_range": "if mentioned",
                "remote_work": true/false,
                "company_culture": "description",
                "growth_opportunities": "description"
            }}
            """
            
            response_text = self._call_gemini(prompt, temperature=0.3)
            return self._parse_json_response(response_text)
            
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
            - Description: {job_data.get('description', '')[:1000]}
            - Analysis: {json.dumps(job_analysis, indent=2)}
            
            User Profile:
            - Skills: {user_profile.get('skills', [])}
            - Experience Level: {user_profile.get('experience_level', 'entry')}
            - Preferred Job Type: {user_profile.get('job_type', 'full-time')}
            - Preferred Location: {user_profile.get('location', '')}
            - Interests: {user_profile.get('interests', [])}
            - Has Bachelor's: {user_profile.get('has_bachelors', False)}
            - Career Goals: {user_profile.get('career_goals', '')}
            - Salary Expectations: {user_profile.get('salary_expectations', '')}
            
            Provide:
            1. match_score: number (0-100)
            2. match_reasons: array of strings (why it's a good fit)
            3. skill_gaps: array of strings (what's missing)
            4. recommendations: array of strings (how to improve chances)
            5. ai_summary: string (brief overview)
            
            Return ONLY valid JSON format with no markdown or code blocks:
            {{
                "match_score": 85,
                "match_reasons": ["reason1", "reason2"],
                "skill_gaps": ["gap1", "gap2"],
                "recommendations": ["rec1", "rec2"],
                "ai_summary": "Brief summary"
            }}
            """
            
            response_text = self._call_gemini(prompt, temperature=0.3)
            match_data = self._parse_json_response(response_text)
            
            return JobMatch(
                job_data=job_data,
                match_score=float(match_data.get('match_score', 0)),
                match_reasons=match_data.get('match_reasons', []),
                skill_gaps=match_data.get('skill_gaps', []),
                recommendations=match_data.get('recommendations', []),
                ai_summary=match_data.get('ai_summary', 'No summary available')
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
            - Interests: {user_profile.get('interests', [])}
            - Career Goals: {user_profile.get('career_goals', '')}
            
            Consider:
            - Entry-level variations
            - Industry-specific terms
            - Skill-based keywords
            - Career progression terms
            
            Return ONLY a JSON array of strings with no markdown or code blocks:
            ["keyword1", "keyword2", "keyword3"]
            """
            
            response_text = self._call_gemini(prompt, temperature=0.7)
            keywords = self._parse_json_response(response_text)
            
            if isinstance(keywords, list):
                return keywords
            return ["entry level", "junior", "graduate"]
            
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
            
            Return ONLY valid JSON format with no markdown or code blocks.
            """
            
            response_text = self._call_gemini(prompt, temperature=0.3)
            return self._parse_json_response(response_text)
            
        except Exception as e:
            logger.error(f"Error optimizing strategy: {e}")
            return {}
    
    def generate_application_tips(self, job_data: Dict[str, Any], user_profile: Dict[str, Any]) -> List[str]:
        """Generate personalized application tips for specific jobs"""
        try:
            prompt = f"""
            Generate personalized application tips for this job based on user profile:
            
            Job: {job_data.get('title', '')} at {job_data.get('company', '')}
            Description: {job_data.get('description', '')[:1000]}
            
            User Profile:
            - Skills: {user_profile.get('skills', [])}
            - Experience Level: {user_profile.get('experience_level', 'entry')}
            - Career Goals: {user_profile.get('career_goals', '')}
            
            Provide 5-7 specific, actionable tips for applying to this job.
            Return ONLY a JSON array of strings with no markdown or code blocks:
            ["tip1", "tip2", "tip3"]
            """
            
            response_text = self._call_gemini(prompt, temperature=0.7)
            tips = self._parse_json_response(response_text)
            
            if isinstance(tips, list):
                return tips
            return ["Research the company", "Tailor your resume", "Prepare for interviews"]
            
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
            
            Return ONLY valid JSON format with no markdown or code blocks.
            """
            
            response_text = self._call_gemini(prompt, temperature=0.3)
            return self._parse_json_response(response_text)
            
        except Exception as e:
            logger.error(f"Error analyzing market trends: {e}")
            return {}
    
    async def intelligent_job_search(self, user_profile: Dict[str, Any]) -> List[JobMatch]:
        """AI-powered intelligent job search"""
        try:
            # Generate smart keywords (with fallback if API fails)
            try:
                keywords = self.generate_smart_keywords(user_profile)
                logger.info(f"Generated keywords: {keywords}")
            except Exception as e:
                logger.warning(f"Failed to generate keywords with AI: {e}. Using default keywords.")
                keywords = ["entry level", "junior", "graduate"]
            
            # Optimize scraping strategy (non-blocking, continue even if it fails)
            try:
                strategy = self.optimize_scraping_strategy(user_profile)
            except Exception as e:
                logger.warning(f"Failed to optimize strategy: {e}. Continuing with default strategy.")
                strategy = {}
            
            # Scrape jobs with user profile for keyword filtering
            logger.info("Starting job scraping from Arizona city government websites...")
            all_jobs = self.job_scraper.scrape_all_sources("", user_profile.get('location', 'United States'), user_profile)
            logger.info(f"Scraped {len(all_jobs)} total jobs matching user profile")
            
            # Remove duplicates
            unique_jobs = []
            seen_titles = set()
            for job in all_jobs:
                if job['title'] not in seen_titles:
                    unique_jobs.append(job)
                    seen_titles.add(job['title'])
            
            logger.info(f"Found {len(unique_jobs)} unique jobs")
            
            # Calculate match scores for all jobs
            job_matches = []
            for i, job in enumerate(unique_jobs, 1):
                logger.info(f"Analyzing job {i}/{len(unique_jobs)}: {job['title']}")
                try:
                    match = self.calculate_match_score(job, user_profile)
                    job_matches.append(match)
                except Exception as e:
                    logger.warning(f"Error calculating match score for job {job['title']}: {e}. Creating basic match...")
                    # Create a basic match even if AI analysis fails
                    basic_score = self._calculate_basic_match_score(job, user_profile)
                    job_matches.append(JobMatch(
                        job_data=job,
                        match_score=basic_score,
                        match_reasons=["Job found in search"],
                        skill_gaps=[],
                        recommendations=["Review job description for details"],
                        ai_summary=f"Job found: {job.get('title', 'Unknown')} at {job.get('company', 'Unknown')}"
                    ))
            
            # Sort by match score
            job_matches.sort(key=lambda x: x.match_score, reverse=True)
            
            logger.info(f"Successfully processed {len(job_matches)} job matches")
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
            
            Return ONLY valid JSON format with no markdown or code blocks.
            """
            
            response_text = self._call_gemini(prompt, temperature=0.3)
            return self._parse_json_response(response_text)
            
        except Exception as e:
            logger.error(f"Error learning from feedback: {e}")
            return {}

# Example usage
if __name__ == "__main__":
    # Initialize AI agent (you'll need to set your Gemini API key)
    agent = AIJobAgentGemini(gemini_api_key="your-gemini-api-key-here")
    
    # Set user profile
    user_profile = {
        "skills": ["Python", "JavaScript", "SQL", "Machine Learning"],
        "experience_level": "entry",
        "industry": "Technology",
        "location": "United States",
        "job_type": "full-time",
        "career_goals": "Become a data scientist",
        "salary_expectations": "$50,000-$70,000",
        "interests": ["Data Science", "Machine Learning"],
        "has_bachelors": True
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

