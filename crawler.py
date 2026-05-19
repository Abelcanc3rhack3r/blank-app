import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import json
import time

def crawl_site(base_url, max_pages=50):
    visited = set()
    queue = [base_url]
    scraped_data = {}
    domain = urlparse(base_url).netloc

    print(f"Starting crawl of {base_url}...")

    while queue and len(visited) < max_pages:
        url = queue.pop(0)
        
        if url in visited:
            continue
            
        print(f"Scraping: {url}")
        try:
            # Fetch the page
            response = requests.get(url, timeout=10)
            
            # Only process HTML pages
            if 'text/html' not in response.headers.get('Content-Type', ''):
                visited.add(url)
                continue
                
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract text: remove scripts, styles, and layout elements to get clean content
            for script in soup(["script", "style", "nav", "footer"]):
                script.extract()
            
            text = soup.get_text(separator=' ', strip=True)
            scraped_data[url] = text
            visited.add(url)
            
            # Find new links to explore
            for link in soup.find_all('a', href=True):
                href = link['href']
                full_url = urljoin(base_url, href)
                
                # Normalize URL (remove trailing fragments)
                full_url = full_url.split('#')[0]
                
                # Check if it belongs to the same domain and is unvisited
                if urlparse(full_url).netloc == domain and full_url not in visited and full_url not in queue:
                    queue.append(full_url)
                    
            # Polite crawling delay
            time.sleep(1)
            
        except requests.RequestException as e:
            print(f"Failed to scrape {url}: {e}")
            visited.add(url)
            
    # Save the extracted data to JSON
    output_file = 'gate_data.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(scraped_data, f, ensure_ascii=False, indent=4)
        
    print(f"\nCrawl finished. Scraped {len(scraped_data)} pages.")
    print(f"Data saved to {output_file}.")

if __name__ == "__main__":
    # Base URL for GATE
    target_url = 'https://www.gifted-school.com/'
    crawl_site(target_url, max_pages=50)
