import json
import requests
from bs4 import BeautifulSoup
import time

def scrape_for_chatbot(input_json, output_json):
    # Load the URLs discovered by the crawler
    try:
        with open(input_json, 'r', encoding='utf-8') as f:
            crawled_data = json.load(f)
    except FileNotFoundError:
        print(f"Error: {input_json} not found. Please run the crawler first.")
        return

    urls = list(crawled_data.keys())
    structured_data = []

    print(f"Found {len(urls)} URLs to scrape for structured content...")

    for url in urls:
        print(f"Deep scraping: {url}")
        try:
            response = requests.get(url, timeout=10)
            if 'text/html' not in response.headers.get('Content-Type', ''):
                continue
                
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Remove unwanted structural elements to isolate core content
            for element in soup(["nav", "footer", "script", "style", "header"]):
                element.extract()

            # Extract page title
            title = soup.title.string.strip() if soup.title and soup.title.string else "No Title"

            # Extract main paragraphs and semantic headers
            content_blocks = []
            for tag in soup.find_all(['h1', 'h2', 'h3', 'p']):
                text = tag.get_text(strip=True)
                if text:
                    content_blocks.append({
                        "type": tag.name,
                        "text": text
                    })

            # Only save if we found meaningful content blocks
            if content_blocks:
                structured_data.append({
                    "url": url,
                    "title": title,
                    "content": content_blocks
                })

            # Polite delay between requests
            time.sleep(1) 
            
        except requests.RequestException as e:
            print(f"Failed to scrape {url}: {e}")

    # Save structured data for the chatbot's knowledge base
    with open(output_json, 'w', encoding='utf-8') as f:
        json.dump(structured_data, f, ensure_ascii=False, indent=4)
        
    print(f"\nScraping complete. Structured data saved to {output_json}.")

if __name__ == "__main__":
    scrape_for_chatbot('gate_data.json', 'chatbot_docs.json')
