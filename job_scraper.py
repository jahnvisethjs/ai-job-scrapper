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
        
    def setup_selenium_driver(self):
        """Setup Chrome driver with options"""
        chrome_options = Options()
        chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
        return driver

    def scrape_indeed(self, location: str = "United States", keywords: str = "entry level") -> List[Dict]:
        """Scrape Indeed for entry-level jobs"""
        jobs = []
        try:
            # Indeed search URL
            search_url = f"https://www.indeed.com/jobs?q={keywords}&l={location}&sort=date"
            
            driver = self.setup_selenium_driver()
            driver.get(search_url)
            
            # Wait for job listings to load
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CLASS_NAME, "job_seen_beacon"))
            )
            
            # Scroll to load more jobs
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2)
            
            # Find job cards
            job_cards = driver.find_elements(By.CSS_SELECTOR, "[data-jk]")
            
            for card in job_cards[:20]:  # Limit to first 20 jobs
                try:
                    # Extract job title
                    title_element = card.find_element(By.CSS_SELECTOR, "h2 a span")
                    title = title_element.text.strip()
                    
                    # Extract company
                    company_element = card.find_element(By.CSS_SELECTOR, "[data-testid='company-name']")
                    company = company_element.text.strip()
                    
                    # Extract location
                    location_element = card.find_element(By.CSS_SELECTOR, "[data-testid='job-location']")
                    job_location = location_element.text.strip()
                    
                    # Extract job link
                    link_element = card.find_element(By.CSS_SELECTOR, "h2 a")
                    job_url = link_element.get_attribute("href")
                    
                    # Extract salary if available
                    salary = "Not specified"
                    try:
                        salary_element = card.find_element(By.CSS_SELECTOR, "[data-testid='attribute_snippet_testid']")
                        salary = salary_element.text.strip()
                    except:
                        pass
                    
                    # Extract job description snippet
                    description = "No description available"
                    try:
                        desc_element = card.find_element(By.CSS_SELECTOR, ".job-snippet")
                        description = desc_element.text.strip()
                    except:
                        pass
                    
                    jobs.append({
                        'title': title,
                        'company': company,
                        'location': job_location,
                        'salary': salary,
                        'description': description,
                        'url': job_url,
                        'source': 'Indeed'
                    })
                    
                except Exception as e:
                    logger.warning(f"Error parsing Indeed job card: {e}")
                    continue
            
            driver.quit()
            
        except Exception as e:
            logger.error(f"Error scraping Indeed: {e}")
            
        return jobs

    def scrape_linkedin(self, keywords: str = "entry level") -> List[Dict]:
        """Scrape LinkedIn for entry-level jobs"""
        jobs = []
        try:
            # LinkedIn search URL
            search_url = f"https://www.linkedin.com/jobs/search/?keywords={keywords}&f_TPR=r86400&f_E=1"
            
            driver = self.setup_selenium_driver()
            driver.get(search_url)
            
            # Wait for job listings to load
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CLASS_NAME, "jobs-search__results-list"))
            )
            
            # Find job cards
            job_cards = driver.find_elements(By.CSS_SELECTOR, ".jobs-search-results__list-item")
            
            for card in job_cards[:15]:  # Limit to first 15 jobs
                try:
                    # Extract job title
                    title_element = card.find_element(By.CSS_SELECTOR, ".job-card-list__title")
                    title = title_element.text.strip()
                    
                    # Extract company
                    company_element = card.find_element(By.CSS_SELECTOR, ".job-card-container__company-name")
                    company = company_element.text.strip()
                    
                    # Extract location
                    location_element = card.find_element(By.CSS_SELECTOR, ".job-card-container__metadata-item")
                    job_location = location_element.text.strip()
                    
                    # Extract job link
                    link_element = card.find_element(By.CSS_SELECTOR, ".job-card-list__title")
                    job_url = link_element.get_attribute("href")
                    
                    # Extract job description snippet
                    description = "No description available"
                    try:
                        desc_element = card.find_element(By.CSS_SELECTOR, ".job-card-container__metadata-wrapper")
                        description = desc_element.text.strip()
                    except:
                        pass
                    
                    jobs.append({
                        'title': title,
                        'company': company,
                        'location': job_location,
                        'salary': 'Not specified',
                        'description': description,
                        'url': job_url,
                        'source': 'LinkedIn'
                    })
                    
                except Exception as e:
                    logger.warning(f"Error parsing LinkedIn job card: {e}")
                    continue
            
            driver.quit()
            
        except Exception as e:
            logger.error(f"Error scraping LinkedIn: {e}")
            
        return jobs

    def scrape_glassdoor(self, keywords: str = "entry level") -> List[Dict]:
        """Scrape Glassdoor for entry-level jobs"""
        jobs = []
        try:
            # Glassdoor search URL
            search_url = f"https://www.glassdoor.com/Job/jobs.htm?sc.keyword={keywords}&jobType=fulltime&fromAge=1"
            
            driver = self.setup_selenium_driver()
            driver.get(search_url)
            
            # Wait for job listings to load
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CLASS_NAME, "react-job-listing"))
            )
            
            # Find job cards
            job_cards = driver.find_elements(By.CSS_SELECTOR, ".react-job-listing")
            
            for card in job_cards[:15]:  # Limit to first 15 jobs
                try:
                    # Extract job title
                    title_element = card.find_element(By.CSS_SELECTOR, "[data-test='job-title']")
                    title = title_element.text.strip()
                    
                    # Extract company
                    company_element = card.find_element(By.CSS_SELECTOR, "[data-test='employer-name']")
                    company = company_element.text.strip()
                    
                    # Extract location
                    location_element = card.find_element(By.CSS_SELECTOR, "[data-test='job-location']")
                    job_location = location_element.text.strip()
                    
                    # Extract job link
                    link_element = card.find_element(By.CSS_SELECTOR, "[data-test='job-link']")
                    job_url = link_element.get_attribute("href")
                    
                    # Extract salary if available
                    salary = "Not specified"
                    try:
                        salary_element = card.find_element(By.CSS_SELECTOR, "[data-test='detailSalary']")
                        salary = salary_element.text.strip()
                    except:
                        pass
                    
                    jobs.append({
                        'title': title,
                        'company': company,
                        'location': job_location,
                        'salary': salary,
                        'description': 'No description available',
                        'url': job_url,
                        'source': 'Glassdoor'
                    })
                    
                except Exception as e:
                    logger.warning(f"Error parsing Glassdoor job card: {e}")
                    continue
            
            driver.quit()
            
        except Exception as e:
            logger.error(f"Error scraping Glassdoor: {e}")
            
        return jobs

    def scrape_simplyhired(self, keywords: str = "entry level") -> List[Dict]:
        """Scrape SimplyHired for entry-level jobs"""
        jobs = []
        try:
            # SimplyHired search URL
            search_url = f"https://www.simplyhired.com/search?q={keywords}&l=&jobAge=1"
            
            response = self.session.get(search_url)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find job cards
            job_cards = soup.find_all('div', class_='SerpJob-jobCard')
            
            for card in job_cards[:15]:  # Limit to first 15 jobs
                try:
                    # Extract job title and link
                    title_element = card.find('a', class_='SerpJob-link')
                    title = title_element.text.strip()
                    job_url = urljoin(search_url, title_element['href'])
                    
                    # Extract company
                    company_element = card.find('span', class_='JobPosting-labelWithIcon')
                    company = company_element.text.strip() if company_element else "Not specified"
                    
                    # Extract location
                    location_element = card.find('span', class_='JobPosting-labelWithIcon')
                    job_location = "Not specified"
                    if location_element:
                        location_spans = card.find_all('span', class_='JobPosting-labelWithIcon')
                        if len(location_spans) > 1:
                            job_location = location_spans[1].text.strip()
                    
                    # Extract salary if available
                    salary = "Not specified"
                    salary_element = card.find('div', class_='SerpJob-metaInfo')
                    if salary_element:
                        salary_text = salary_element.text.strip()
                        if '$' in salary_text:
                            salary = salary_text
                    
                    jobs.append({
                        'title': title,
                        'company': company,
                        'location': job_location,
                        'salary': salary,
                        'description': 'No description available',
                        'url': job_url,
                        'source': 'SimplyHired'
                    })
                    
                except Exception as e:
                    logger.warning(f"Error parsing SimplyHired job card: {e}")
                    continue
                    
        except Exception as e:
            logger.error(f"Error scraping SimplyHired: {e}")
            
        return jobs

    def scrape_all_sources(self, keywords: str = "entry level", location: str = "United States") -> List[Dict]:
        """Scrape all job sources and return combined results"""
        all_jobs = []
        
        logger.info("Starting job scraping from all sources...")
        
        # Scrape Indeed
        logger.info("Scraping Indeed...")
        indeed_jobs = self.scrape_indeed(location, keywords)
        all_jobs.extend(indeed_jobs)
        
        # Scrape LinkedIn
        logger.info("Scraping LinkedIn...")
        linkedin_jobs = self.scrape_linkedin(keywords)
        all_jobs.extend(linkedin_jobs)
        
        # Scrape Glassdoor
        logger.info("Scraping Glassdoor...")
        glassdoor_jobs = self.scrape_glassdoor(keywords)
        all_jobs.extend(glassdoor_jobs)
        
        # Scrape SimplyHired
        logger.info("Scraping SimplyHired...")
        simplyhired_jobs = self.scrape_simplyhired(keywords)
        all_jobs.extend(simplyhired_jobs)
        
        logger.info(f"Total jobs found: {len(all_jobs)}")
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
