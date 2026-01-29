# ScrapingBee Job Scraper

Python script that uses ScrapingBee's AI extraction to scrape job listings from multiple websites with pagination support.

## ScrapingBee Features Used

### 1. AI Data Extraction (`ai_extract_rules`)
- Uses natural language descriptions to extract structured data
- No need to write CSS/XPath selectors
- Automatically adapts to different website structures
- Extracts: job title, company, location, job type, salary, posted date, description, URL

Example extraction rules:
```python
{
    "jobs": {
        "description": "all job listings on the page",
        "type": "list",
        "output": {
            "job_title": "the job title or position name",
            "company": "the company or employer name",
            ...
        }
    }
}
```

### 2. JavaScript Rendering (`render_js`)
- Executes JavaScript on the page before scraping
- Handles dynamic content loaded via AJAX/React/Vue
- Set to `True` for job boards with client-side rendering

### 3. Premium Proxies (`premium_proxy`)
- Rotates through high-quality proxy servers
- Avoids IP blocks and CAPTCHAs
- Better success rates for scraping

### 4. Wait Time (`wait`)
- Waits for specified milliseconds before scraping
- Allows time for dynamic content to load
- Set to 3000ms (3 seconds) in this project

## How Pagination is Handled

**Important:** ScrapingBee does NOT automatically handle pagination. You must implement pagination logic yourself.

### Our Pagination Strategy

1. **AI Extracts Next Page URL**
   - Along with job data, we also extract the next page link:
   ```python
   "next_page_url": {
       "description": "the URL or link to the next page of job listings",
       "type": "string"
   }
   ```

2. **Follow Pagination Links**
   - After scraping page 1, check if `next_page_url` exists
   - Convert relative URLs to absolute URLs using `urljoin()`
   - Make another request to the next page
   - Repeat until no more pages or max limit reached

3. **Configuration**
   - `MAX_PAGES_PER_SITE = 3` - Limits pages scraped per website
   - `DELAY_BETWEEN_REQUESTS = 2` - 2-second delay between requests

### Pagination Flow

```
Page 1 → Extract jobs + next_page_url
  ↓
Check if next_page_url exists
  ↓
Page 2 → Extract jobs + next_page_url
  ↓
Check if next_page_url exists
  ↓
Page 3 → Extract jobs + next_page_url
  ↓
Stop (max pages reached)
```

### Why Manual Pagination?

- ScrapingBee's AI extraction works on a **single page** at a time
- Each API call processes one URL
- You control pagination by making multiple API calls
- This gives you flexibility to:
  - Set page limits
  - Add delays between requests
  - Handle different pagination patterns (numbered pages, "next" buttons, infinite scroll)

## Usage

Install dependencies:
```bash
pip install -r requirements.txt
```

Set your API key in `.env`:
```
API_KEY=your_scrapingbee_api_key
```

Run the scraper:
```bash
python scrape_jobs.py
```

## Results

The scraper will:
- Scrape up to 3 pages per website
- Extract structured job data using AI
- Save results to `scraped_jobs.json`
- Display summary of jobs found

## API Costs

- Each page = 1 API request
- AI extraction adds 5 credits per request
- JavaScript rendering adds extra credits
- Premium proxy adds extra credits

Example: Scraping 3 pages = 3 requests with AI extraction costs.
