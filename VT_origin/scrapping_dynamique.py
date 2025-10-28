from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from urllib.parse import urljoin, urlparse

from analysing import *

# Function to initialize the Selenium WebDriver
def init_selenium_driver():
    options = Options()
    options.add_argument("--headless")  # Run the browser in headless mode
    options.add_argument("--log-level=3")  # Suppress unnecessary log messages
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    return driver

# Function to get all internal links on a page
def get_internal_links(driver, url):
    # Get all <a> tags from the page
    links = driver.find_elements(By.TAG_NAME, 'a')
    internal_links = set()

    for link in links:
        href = link.get_attribute('href')
        if href:
            # Join relative URLs to the base URL
            full_url = urljoin(url, href)
            # Ensure the URL is internal (same domain)
            if urlparse(full_url).netloc == urlparse(url).netloc:
                internal_links.add(full_url)

    return internal_links

# Function to scrape data from a page and navigate through all internal links
def scrape_using_selenium(url, search_query):
    driver = init_selenium_driver()
    driver.get(url)

    all_text = ''
    all_entities = []
    search_results = []
    visited_urls = set()  # Track visited URLs to avoid re-visiting

    # Start scraping the current page
    pages_to_visit = [url]  # Initialize with the starting URL
    i = 1
    while pages_to_visit and i <= 20:
        current_url = pages_to_visit.pop(0)  # Get the next page to visit
        if current_url in visited_urls:
            continue  # Skip if we've already visited this page

        print(f"Visiting {current_url} the {i} page")
        visited_urls.add(current_url)

        driver.get(current_url)

        # Wait for the content to load
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )

        search_query_lower = search_query.lower()  # Lowercase the search query once for reuse
        # Wait for the <p> to load
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.TAG_NAME, "p"))
        )
        # Now that the content is expanded, scrape the entire text
        paragraphs = driver.find_elements(By.TAG_NAME, 'p')
        if(paragraphs):
            for paragraph in paragraphs:
                text = paragraph.text.strip()
                if text:
                    # Check if the paragraph contains the keyword (search query)
                    if search_query_lower in text.lower():
                        ltext = text.split('.')
                        cleaned_list = [s.strip() for s in ltext if s.strip()] 
                        ltext = ' '.join(cleaned_list)
                        print(ltext)
                        is_duplicate = False
                        for result in search_results:
                            lresult = result.split('.')
                            cleaned_list = [s.strip() for s in lresult if s.strip()] 
                            lresult = ' '.join(cleaned_list)

                            if(ltext.lower() in lresult.lower() or lresult.lower() in ltext.lower()):
                                if(len(text)>=len(result)):
                                    try: 
                                        search_results.remove(result)
                                        search_results.append(text)
                                    except ValueError: 
                                        print("Item not found in the list.")
                                is_duplicate = True
                                break
                        if(not is_duplicate):
                            search_results.append(text)  # Add to search results

                    

        # Get all internal links on the current page
        internal_links = get_internal_links(driver, current_url)

        # Add new internal links to the pages_to_visit list
        for link in internal_links:
            if link not in visited_urls:
                pages_to_visit.append(link)
        i += 1

    driver.quit()
    for result in search_results:
        all_text += result + ''
        # Extract entities from the text using spaCy
        entities = extract_entities(result)
        all_entities.extend(entities)
    return all_text, all_entities, search_results, extract_sentences(all_text)