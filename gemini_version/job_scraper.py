import requests
from bs4 import BeautifulSoup
import time
import re
from urllib.parse import urljoin, urlparse
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import pandas as pd
from typing import List, Dict, Optional
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class JobScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        self.jobs = []
        self.driver = None  # Reusable driver instance
        
    def setup_selenium_driver(self):
        """Setup Chrome driver with options - reuse if already created"""
        if self.driver is not None:
            try:
                # Check if driver is still alive
                self.driver.current_url
                return self.driver
            except:
                # Driver is dead, create new one
                self.driver = None
        
        chrome_options = Options()
        chrome_options.add_argument("--headless=new")  # Use new headless mode
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        try:
            # Try to use system Chrome first (most reliable on Windows)
            self.driver = webdriver.Chrome(options=chrome_options)
            return self.driver
        except Exception as e:
            logger.warning(f"System Chrome failed: {e}. Trying ChromeDriverManager...")
            try:
                # Fallback: try ChromeDriverManager
                driver_path = ChromeDriverManager().install()
                # Verify the path is actually a chromedriver executable
                import os
                if os.path.exists(driver_path) and driver_path.endswith('.exe'):
                    service = Service(driver_path)
                    self.driver = webdriver.Chrome(service=service, options=chrome_options)
                    return self.driver
                else:
                    # If path is wrong, try to find the actual exe
                    driver_dir = os.path.dirname(driver_path)
                    actual_driver = os.path.join(driver_dir, 'chromedriver.exe')
                    if os.path.exists(actual_driver):
                        service = Service(actual_driver)
                        self.driver = webdriver.Chrome(service=service, options=chrome_options)
                        return self.driver
                    raise Exception(f"ChromeDriver executable not found at {driver_path}")
            except Exception as e2:
                logger.error(f"ChromeDriverManager failed: {e2}")
                # Try one more time with just basic options
                try:
                    chrome_options_basic = Options()
                    chrome_options_basic.add_argument("--headless")
                    self.driver = webdriver.Chrome(options=chrome_options_basic)
                    return self.driver
                except Exception as e3:
                    raise Exception(f"Could not initialize Chrome driver. Please ensure Chrome is installed. Error: {e3}")
    
    def close_driver(self):
        """Close the driver if it exists"""
        if self.driver is not None:
            try:
                self.driver.quit()
            except:
                pass
            self.driver = None

    def scrape_city_generic(self, url: str, city_name: str, location: str, keywords: List[str] = None) -> List[Dict]:
        """Generic method to scrape jobs from any city website"""
        jobs = []
        keywords = keywords or []
        try:
            driver = self.setup_selenium_driver()
            driver.get(url)
            time.sleep(4)
            
            # More specific selectors for actual job postings
            selectors = [
                "a[href*='/job']", "a[href*='/position']", "a[href*='/career']",
                ".job-title a", ".position-title a", "tr td a",
                "[class*='job'] a", "[class*='position'] a", "table a"
            ]
            
            job_links = set()
            
            for selector in selectors:
                try:
                    elements = driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        try:
                            title = element.text.strip()
                            href = element.get_attribute("href")
                            
                            if not href or not title:
                                continue
                            
                            if not self.is_valid_job_title(title):
                                continue
                            
                            if not href.startswith("http"):
                                href = urljoin(url, href)
                            
                            # Skip if it's the same page or a general listing page
                            if href == url or (url.split('/')[-1] in href.lower() and href.count('/') < 4):
                                continue
                            
                            job_links.add((title, href))
                        except:
                            continue
                except:
                    continue
            
            # Extract details for each job
            for title, job_url in list(job_links)[:30]:
                try:
                    description = self.extract_job_description(job_url, driver)
                    
                    # Filter by keywords if provided, but prioritize experience level matches
                    # Show jobs that match experience level even if they don't match other keywords
                    if keywords:
                        title_desc = (title + " " + description).lower()
                        
                        # Check for experience level keywords first (most important)
                        exp_keywords = ['entry', 'junior', 'associate', 'assistant', 'intern', 
                                       'trainee', 'graduate', 'mid', 'senior', 'experienced',
                                       'entry level', 'mid level', 'senior level']
                        has_exp_match = any(exp_kw in title_desc for exp_kw in exp_keywords 
                                          if any(exp_kw in kw.lower() for kw in keywords))
                        
                        # Check for any keyword match
                        has_keyword_match = any(kw.lower() in title_desc for kw in keywords)
                        
                        # Include job if:
                        # 1. It matches experience level keywords (always show these)
                        # 2. It matches any keyword (show these too)
                        # 3. We have few keywords (< 3) - be lenient
                        # 4. Description is substantial (might be relevant even without keyword match)
                        if not has_exp_match and not has_keyword_match:
                            # Only skip if we have many specific keywords and none match
                            # AND the description is too short (likely not a real job posting)
                            if len(keywords) > 5 and len(description) < 200:
                                continue
                            # If description is substantial, include it (might be relevant)
                            if len(description) < 100:
                                continue
                        
                        jobs.append({
                            'title': title,
                            'company': city_name,
                            'location': location,
                            'salary': 'Not specified',
                            'description': description,
                            'url': job_url,
                            'source': city_name
                        })
                except Exception as e:
                    logger.warning(f"Error processing {city_name} job {title}: {e}")
                    continue
            
        except Exception as e:
            logger.error(f"Error scraping {city_name}: {e}")
        
        return jobs

    def is_valid_job_title(self, title: str) -> bool:
        """Check if a title looks like an actual job posting"""
        if not title or len(title) < 5:
            return False
        
        title_lower = title.lower().strip()
        
        # Filter out navigation and general pages - more comprehensive list
        invalid_keywords = [
            'job opportunities', 'careers', 'employment', 'apply now',
            'view all', 'search', 'filter', 'sort', 'home', 'about',
            'contact', 'login', 'sign up', 'register', 'job board',
            'job listings', 'current openings', 'open positions',
            'job/volunteer', 'jobs / volunteer', 'job descriptions',
            'job openings', 'job interest', 'volunteer opportunities',
            'volunteer opportunities page', 'job interest card',
            'job posting', 'post a job', 'job search', 'find jobs',
            'browse jobs', 'all jobs', 'job categories', 'job types',
            'job alerts', 'create account', 'sign in', 'help', 'faq'
        ]
        
        # Check for exact matches or if title contains invalid keywords
        if any(keyword in title_lower for keyword in invalid_keywords):
            return False
        
        # Check if title is just generic words
        generic_titles = ['jobs', 'job', 'positions', 'openings', 'careers', 'employment']
        if title_lower in generic_titles or title_lower.replace('/', '').strip() in generic_titles:
            return False
        
        # Check if it looks like a job title (has some structure)
        words = title.split()
        if len(words) < 2:  # Too short
            return False
        
        # Check if it's just "Job" or "Jobs" with something generic
        if len(words) == 2 and words[0].lower() in ['job', 'jobs'] and words[1].lower() in ['page', 'list', 'board', 'site']:
            return False
        
        # Must contain at least one word that looks like a position/role
        # (not just "job", "jobs", "position", etc.)
        role_indicators = ['manager', 'director', 'coordinator', 'specialist', 'analyst',
                          'assistant', 'associate', 'officer', 'technician', 'engineer',
                          'developer', 'administrator', 'supervisor', 'clerk', 'agent',
                          'representative', 'dispatcher', 'operator', 'technician', 'intern',
                          'trainee', 'entry', 'junior', 'senior', 'lead', 'principal']
        
        # If it doesn't have role indicators, check if it has other meaningful words
        has_role = any(indicator in title_lower for indicator in role_indicators)
        if not has_role and len(words) < 3:
            # Very short titles without role indicators are likely invalid
            return False
        
        return True
    
    def extract_job_description(self, job_url: str, driver) -> str:
        """Extract job description from job detail page"""
        try:
            driver.get(job_url)
            time.sleep(2)
            
            # Try multiple selectors for job description
            description_selectors = [
                '.job-description', '.description', '.job-details',
                '[class*="description"]', '[class*="details"]',
                'article', 'main', '.content', '#content'
            ]
            
            for selector in description_selectors:
                try:
                    elements = driver.find_elements(By.CSS_SELECTOR, selector)
                    if elements:
                        # Get text from the first matching element
                        text = elements[0].text.strip()
                        if text and len(text) > 100:  # Valid description should be substantial
                            return text[:5000]  # Limit to 5000 chars
                except:
                    continue
            
            # Fallback: get all text from body
            try:
                body = driver.find_element(By.TAG_NAME, 'body')
                text = body.text.strip()
                if len(text) > 100:
                    return text[:5000]
            except:
                pass
            
            return 'No description available'
        except Exception as e:
            logger.warning(f"Error extracting description from {job_url}: {e}")
            return 'No description available'
    
    def scrape_city_tempe(self, keywords: List[str] = None) -> List[Dict]:
        """Scrape City of Tempe jobs"""
        return self.scrape_city_generic(
            "https://www.tempe.gov/government/human-resources/job-opportunities",
            "City of Tempe",
            "Tempe, AZ",
            keywords
        )

    def scrape_city_phoenix(self, keywords: List[str] = None) -> List[Dict]:
        """Scrape City of Phoenix jobs"""
        return self.scrape_city_generic(
            "https://www.phoenix.gov/hr/jobs",
            "City of Phoenix",
            "Phoenix, AZ",
            keywords
        )

    def scrape_city_mesa(self, keywords: List[str] = None) -> List[Dict]:
        """Scrape City of Mesa jobs"""
        return self.scrape_city_generic(
            "https://www.mesaaz.gov/residents/jobs",
            "City of Mesa",
            "Mesa, AZ",
            keywords
        )

    def scrape_apache_junction(self, keywords: List[str] = None) -> List[Dict]:
        """Scrape Apache Junction jobs"""
        return self.scrape_city_generic(
            "https://www.apachejunctionaz.gov/jobs",
            "Apache Junction",
            "Apache Junction, AZ",
            keywords
        )

    def scrape_city_scottsdale(self, keywords: List[str] = None) -> List[Dict]:
        """Scrape City of Scottsdale jobs"""
        return self.scrape_city_generic(
            "https://www.scottsdaleaz.gov/jobs",
            "City of Scottsdale",
            "Scottsdale, AZ",
            keywords
        )

    def scrape_cottonwood(self, keywords: List[str] = None) -> List[Dict]:
        """Scrape Cottonwood, AZ jobs"""
        return self.scrape_city_generic(
            "https://www.cottonwoodaz.gov/jobs",
            "Cottonwood, AZ",
            "Cottonwood, AZ",
            keywords
        )

    def scrape_pima_county(self, keywords: List[str] = None) -> List[Dict]:
        """Scrape Pima County jobs"""
        return self.scrape_city_generic(
            "https://www.pima.gov/jobs",
            "Pima County",
            "Pima County, AZ",
            keywords
        )

    def scrape_buckeye(self, keywords: List[str] = None) -> List[Dict]:
        """Scrape Buckeye, AZ jobs"""
        return self.scrape_city_generic(
            "https://www.buckeyeaz.gov/jobs",
            "Buckeye, AZ",
            "Buckeye, AZ",
            keywords
        )

    def scrape_goodyear(self, keywords: List[str] = None) -> List[Dict]:
        """Scrape Goodyear, AZ jobs"""
        return self.scrape_city_generic(
            "https://www.goodyearaz.gov/jobs",
            "Goodyear, AZ",
            "Goodyear, AZ",
            keywords
        )

    def scrape_snowflake(self, keywords: List[str] = None) -> List[Dict]:
        """Scrape Snowflake, AZ jobs"""
        return self.scrape_city_generic(
            "https://www.snowflakeaz.gov/jobs",
            "Snowflake, AZ",
            "Snowflake, AZ",
            keywords
        )

    def scrape_city_prescott(self, keywords: List[str] = None) -> List[Dict]:
        """Scrape City of Prescott jobs"""
        return self.scrape_city_generic(
            "https://www.prescott-az.gov/jobs",
            "City of Prescott",
            "Prescott, AZ",
            keywords
        )

    def scrape_flagstaff(self, keywords: List[str] = None) -> List[Dict]:
        """Scrape Flagstaff, AZ jobs"""
        return self.scrape_city_generic(
            "https://www.flagstaff.az.gov/jobs",
            "Flagstaff, AZ",
            "Flagstaff, AZ",
            keywords
        )

    def scrape_nogales(self, keywords: List[str] = None) -> List[Dict]:
        """Scrape Nogales, AZ jobs"""
        return self.scrape_city_generic(
            "https://www.nogalesaz.gov/jobs",
            "Nogales, AZ",
            "Nogales, AZ",
            keywords
        )

    def scrape_el_mirage(self, keywords: List[str] = None) -> List[Dict]:
        """Scrape El Mirage, AZ jobs"""
        return self.scrape_city_generic(
            "https://www.elmirageaz.gov/jobs",
            "El Mirage, AZ",
            "El Mirage, AZ",
            keywords
        )

    def scrape_avondale(self, keywords: List[str] = None) -> List[Dict]:
        """Scrape Avondale, AZ jobs"""
        return self.scrape_city_generic(
            "https://www.avondaleaz.gov/jobs",
            "Avondale, AZ",
            "Avondale, AZ",
            keywords
        )

    def scrape_all_sources(self, keywords: str = "", location: str = "", user_profile: Dict = None) -> List[Dict]:
        """Scrape all Arizona city government job sources with keyword filtering"""
        all_jobs = []
        
        # Convert keywords string to list
        keyword_list = []
        if keywords:
            keyword_list = [kw.strip() for kw in keywords.split(",") if kw.strip()]
        
        # Extract keywords from user profile if provided
        experience_keywords = []  # Track experience keywords separately
        if user_profile:
            # Add experience level keywords (most important for filtering)
            exp_level = user_profile.get('experience_level', '').lower()
            if exp_level in ['entry', 'junior']:
                experience_keywords = ['entry', 'entry level', 'junior', 'associate', 'assistant', 'intern', 'trainee', 'graduate']
                keyword_list.extend(experience_keywords)
            elif exp_level == 'mid':
                experience_keywords = ['mid', 'mid level', 'experienced', 'intermediate']
                keyword_list.extend(experience_keywords)
            elif exp_level == 'senior':
                experience_keywords = ['senior', 'lead', 'principal', 'experienced']
                keyword_list.extend(experience_keywords)
            
            # Add skills as keywords (but don't require all of them)
            if isinstance(user_profile.get('skills'), list):
                keyword_list.extend([s.lower() for s in user_profile['skills']])
            elif isinstance(user_profile.get('skills'), str):
                keyword_list.extend([s.strip().lower() for s in user_profile['skills'].split(",")])
            
            # Add interests as keywords
            if isinstance(user_profile.get('interests'), list):
                keyword_list.extend([i.lower() for i in user_profile['interests']])
            
            # Add industry keywords
            industry = user_profile.get('industry', '').lower()
            if industry:
                keyword_list.append(industry)
        
        # Remove duplicates and empty strings
        keyword_list = list(set([kw for kw in keyword_list if kw and len(kw) > 2]))
        
        logger.info(f"Starting job scraping with keywords: {keyword_list[:10]}...")  # Log first 10
        
        # Scrape all 15 cities - update to pass keywords
        cities = [
            ("City of Tempe", lambda: self.scrape_city_tempe(keyword_list)),
            ("City of Phoenix", lambda: self.scrape_city_phoenix(keyword_list)),
            ("City of Mesa", lambda: self.scrape_city_mesa(keyword_list)),
            ("Apache Junction", lambda: self.scrape_apache_junction(keyword_list)),
            ("City of Scottsdale", lambda: self.scrape_city_scottsdale(keyword_list)),
            ("Cottonwood", lambda: self.scrape_cottonwood(keyword_list)),
            ("Pima County", lambda: self.scrape_pima_county(keyword_list)),
            ("Buckeye", lambda: self.scrape_buckeye(keyword_list)),
            ("Goodyear", lambda: self.scrape_goodyear(keyword_list)),
            ("Snowflake", lambda: self.scrape_snowflake(keyword_list)),
            ("City of Prescott", lambda: self.scrape_city_prescott(keyword_list)),
            ("Flagstaff", lambda: self.scrape_flagstaff(keyword_list)),
            ("Nogales", lambda: self.scrape_nogales(keyword_list)),
            ("El Mirage", lambda: self.scrape_el_mirage(keyword_list)),
            ("Avondale", lambda: self.scrape_avondale(keyword_list)),
        ]
        
        try:
            for city_name, scrape_func in cities:
                try:
                    logger.info(f"Scraping {city_name}...")
                    city_jobs = scrape_func()
                    all_jobs.extend(city_jobs)
                    logger.info(f"Found {len(city_jobs)} matching jobs from {city_name}")
                    time.sleep(2)  # Be respectful with rate limiting
                except Exception as e:
                    logger.error(f"Error scraping {city_name}: {e}")
                    continue
        finally:
            # Always close the driver when done
            self.close_driver()
        
        logger.info(f"Total matching jobs found: {len(all_jobs)}")
        return all_jobs

    def filter_entry_level_jobs(self, jobs: List[Dict]) -> List[Dict]:
        """Filter jobs to focus on entry-level positions"""
        entry_level_keywords = [
            'entry level', 'junior', 'graduate', 'intern', 'trainee', 
            'associate', 'assistant', 'coordinator', 'analyst', '0-2 years',
            '1-2 years', 'fresh graduate', 'new graduate', 'recent graduate'
        ]
        
        filtered_jobs = []
        for job in jobs:
            title_lower = job['title'].lower()
            description_lower = job['description'].lower()
            
            # Check if job title or description contains entry-level keywords
            if any(keyword in title_lower or keyword in description_lower for keyword in entry_level_keywords):
                filtered_jobs.append(job)
        
        return filtered_jobs

    def save_to_csv(self, jobs: List[Dict], filename: str = "jobs.csv"):
        """Save jobs to CSV file"""
        if jobs:
            df = pd.DataFrame(jobs)
            df.to_csv(filename, index=False)
            logger.info(f"Jobs saved to {filename}")
        else:
            logger.warning("No jobs to save")

if __name__ == "__main__":
    scraper = JobScraper()
    jobs = scraper.scrape_all_sources()
    filtered_jobs = scraper.filter_entry_level_jobs(jobs)
    scraper.save_to_csv(filtered_jobs)
