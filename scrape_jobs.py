import os
import json
import time
from urllib.parse import urljoin
from dotenv import load_dotenv
from scrapingbee import ScrapingBeeClient

load_dotenv()

API_KEY = os.getenv('API_KEY')
client = ScrapingBeeClient(api_key=API_KEY)

MAX_PAGES_PER_SITE = 3
DELAY_BETWEEN_REQUESTS = 2

URLS = [
    "https://apna.co/jobs",
    "https://apply.careers.microsoft.com/careers",
    "https://careers.oxfordshire.gov.uk/"
]

EXTRACT_RULES = {
    "jobs": {
        "description": "all job listings on the page",
        "type": "list",
        "output": {
            "job_title": "the job title or position name",
            "company": "the company or employer name",
            "location": "the job location or work location",
            "job_type": "the employment type (full-time, part-time, contract, etc)",
            "salary": "the salary or compensation if available",
            "posted_date": "when the job was posted",
            "description": "a brief job description or summary",
            "url": "the direct link or URL to the job posting"
        }
    },
    "next_page_url": {
        "description": "the URL or link to the next page of job listings (pagination link, next button)",
        "type": "string"
    }
}

def scrape_page(url, page_num=1):
    print(f"Scraping page {page_num}: {url[:80]}...")
    
    try:
        response = client.get(
            url,
            params={
                'ai_extract_rules': EXTRACT_RULES,
                'render_js': True,
                'premium_proxy': True,
                'wait': 3000,
            }
        )
        
        if response.status_code == 200:
            data = json.loads(response.content)
            jobs = data.get('jobs', [])
            next_page = data.get('next_page_url', None)
            print(f"Page {page_num}: Found {len(jobs)} jobs")
            return jobs, next_page
        else:
            print(f"Page {page_num}: Failed (Status {response.status_code})")
            return [], None
            
    except Exception as e:
        print(f"Page {page_num}: Error - {str(e)}")
        return [], None

def scrape_jobs_with_pagination(base_url):
    print(f"\nScraping: {base_url}")
    
    all_jobs = []
    current_url = base_url
    page_count = 0
    
    try:
        while current_url and page_count < MAX_PAGES_PER_SITE:
            page_count += 1
            jobs, next_page_url = scrape_page(current_url, page_count)
            
            if jobs:
                all_jobs.extend(jobs)
            
            if next_page_url and page_count < MAX_PAGES_PER_SITE:
                if next_page_url.startswith('/'):
                    current_url = urljoin(base_url, next_page_url)
                elif next_page_url.startswith('http'):
                    current_url = next_page_url
                else:
                    current_url = urljoin(base_url, next_page_url)
                
                print(f"Next page found, continuing...")
                time.sleep(DELAY_BETWEEN_REQUESTS)
            else:
                if page_count >= MAX_PAGES_PER_SITE:
                    print(f"Reached maximum pages limit ({MAX_PAGES_PER_SITE})")
                else:
                    print(f"No more pages to scrape")
                break
        
        print(f"Completed: {page_count} page(s), {len(all_jobs)} total jobs\n")
        
        return {
            'url': base_url,
            'status': 'success',
            'pages_scraped': page_count,
            'jobs_count': len(all_jobs),
            'jobs': all_jobs
        }
        
    except Exception as e:
        print(f"Error scraping {base_url}: {str(e)}\n")
        return {
            'url': base_url,
            'status': 'error',
            'error': str(e),
            'pages_scraped': page_count,
            'jobs_count': len(all_jobs),
            'jobs': all_jobs
        }

def main():
    print("\nScrapingBee Job Scraper with Pagination - Starting...\n")
    
    if not API_KEY:
        print("Error: API_KEY not found in .env file")
        return
    
    print(f"API Key loaded successfully")
    print(f"Scraping {len(URLS)} websites")
    print(f"Max pages per site: {MAX_PAGES_PER_SITE}")
    
    all_results = []
    
    for url in URLS:
        result = scrape_jobs_with_pagination(url)
        all_results.append(result)
    
    output_file = 'scraped_jobs.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(all_results, f, indent=2, ensure_ascii=False)
    
    print(f"\nScraping Complete!")
    print(f"Results saved to: {output_file}")
    
    total_jobs = sum(result['jobs_count'] for result in all_results)
    total_pages = sum(result.get('pages_scraped', 0) for result in all_results)
    successful_scrapes = sum(1 for result in all_results if result['status'] == 'success')
    
    print(f"\nSummary:")
    print(f"  Total websites scraped: {len(URLS)}")
    print(f"  Successful scrapes: {successful_scrapes}")
    print(f"  Total pages scraped: {total_pages}")
    print(f"  Total jobs found: {total_jobs}")
    
    print(f"\nDetailed Results:")
    for result in all_results:
        status = "Success" if result['status'] == 'success' else "Failed"
        pages_info = f"{result.get('pages_scraped', 0)} page(s)"
        print(f"  [{status}] {result['url']}: {result['jobs_count']} jobs from {pages_info}")

if __name__ == "__main__":
    main()
