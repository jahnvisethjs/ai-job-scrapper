#!/usr/bin/env python3
"""
Simple test script to verify the job scraper functionality
"""

import sys
import os
from job_scraper import JobScraper

def test_scraper():
    """Test the job scraper with a simple search"""
    print("🧪 Testing Job Scraper...")
    
    try:
        # Initialize scraper
        scraper = JobScraper()
        print("✅ Scraper initialized successfully")
        
        # Test with a simple search (limited to avoid long execution)
        print("🔍 Testing SimplyHired scraper (fastest)...")
        jobs = scraper.scrape_simplyhired("entry level")
        
        if jobs:
            print(f"✅ Found {len(jobs)} jobs from SimplyHired")
            print("📋 Sample job:")
            sample_job = jobs[0]
            print(f"   Title: {sample_job['title']}")
            print(f"   Company: {sample_job['company']}")
            print(f"   Location: {sample_job['location']}")
            print(f"   Source: {sample_job['source']}")
        else:
            print("⚠️  No jobs found (this might be normal)")
        
        print("✅ Test completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

if __name__ == "__main__":
    success = test_scraper()
    sys.exit(0 if success else 1)
