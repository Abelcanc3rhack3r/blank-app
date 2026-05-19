import time
import random
import undetected_chromedriver as uc

print("Starting stealth browser session...")
# This automatically manages the chromedriver download/cache for you
options = uc.ChromeOptions()
driver = uc.Chrome(options=options)

try:
    url = "https://www.gifted-school.com/about-us/"
    print(f"Navigating to: {url}")
    driver.get(url)
    
    # Wait for the cloud security verification/JS to settle
    time.sleep(random.uniform(4.0, 7.0))
    
    print("\n--- Page Details Received ---")
    print(f"Title: {driver.title}")
    print(f"Current URL: {driver.current_url}")
    
finally:
    print("\nClosing browser...")
    driver.quit()