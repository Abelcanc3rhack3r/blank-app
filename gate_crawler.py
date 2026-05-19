import time
import random
import json
import undetected_chromedriver as uc
from bs4 import BeautifulSoup

def run_crawler():
    # Target URLs that previously returned 403
    urls = [
        "https://www.gifted-school.com/about-us/",
        "https://www.gifted-school.com/our-accomplishments/",
        "https://www.gifted-school.com/academic-panel/",
        "https://www.gifted-school.com/programs-overview/",
        "https://www.gifted-school.com/admission-placement/",
        "https://www.gifted-school.com/high-ability/",
        "https://www.gifted-school.com/dsa/",
        "https://www.gifted-school.com/holidaycamps-p4-p6/",
        "https://www.gifted-school.com/holidaycamps-n1-p3/",
        "https://www.gifted-school.com/holidaycamps-new/",
        "https://www.gifted-school.com/afterschool/",
        "https://www.gifted-school.com/write-book/",
        "https://www.gifted-school.com/awards/",
        "https://www.gifted-school.com/testimonials/",
        "https://www.gifted-school.com/star-pupils/",
        "https://www.gifted-school.com/students-poems/",
        "https://www.gifted-school.com/students-creative-puzzles/",
        "https://www.gifted-school.com/blog/"
    ]

    scraped_data = {}
    
    print("Launching stealth browser...")
    options = uc.ChromeOptions()
    # options.add_argument('--headless') # Uncomment to run completely in the background
    driver = uc.Chrome(options=options)

    try:
        for index, url in enumerate(urls, start=1):
            print(f"[{index}/{len(urls)}] Scraping: {url}")
            
            # Navigate to the page
            driver.get(url)
            
            # Wait to bypass bot detection and allow dynamic content to load
            sleep_time = random.uniform(3.5, 6.5)
            time.sleep(sleep_time)
            
            # Extract HTML
            html = driver.page_source
            soup = BeautifulSoup(html, 'html.parser')
            
            # Extract Title
            page_title = soup.title.string.strip() if soup.title else "No Title Found"
            
            # Extract main readable text from paragraph tags
            paragraphs = soup.find_all('p')
            page_text = "\n".join([p.get_text(strip=True) for p in paragraphs if p.get_text(strip=True)])
            
            scraped_data[url] = {
                "title": page_title,
                "text": page_text
            }
            
            print(f" -> Success: {page_title}")

    except Exception as e:
        print(f"An error occurred during scraping: {e}")
        
    finally:
        print("\nClosing browser and saving data...")
        driver.quit()
        
        # Export the scraped dictionary to a JSON file
        output_file = "scraped_gate_data.json"
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(scraped_data, f, indent=4, ensure_ascii=False)
        print(f"Data successfully saved to {output_file}")

if __name__ == "__main__":
    run_crawler()
