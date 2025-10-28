import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse

from analysing import *  # Ensure you have your 'analysing' module available

# Function to get all internal links on a page using BeautifulSoup
def get_internal_links(url, soup):
    internal_links = set()
    # Find all <a> tags and extract the href attribute
    for link in soup.find_all('a', href=True):
        href = link['href']
        # Join relative URLs to the base URL
        full_url = urljoin(url, href)
        # Ensure the URL is internal (same domain)
        if urlparse(full_url).netloc == urlparse(url).netloc:
            internal_links.add(full_url)
    return internal_links

# Function to scrape data from a page and navigate through all internal links
def scrape_using_beautifulsoup(url, search_query):
    all_text = ''
    all_entities = []
    search_results = []
    visited_urls = set()  # Track visited URLs to avoid re-visiting
    pages_to_visit = [url]  # Initialize with the starting URL

    
    i = 1
    while pages_to_visit and i <= 20:
        current_url = pages_to_visit.pop(0)  # Get the next page to visit
        if current_url in visited_urls:
            continue  # Skip if we've already visited this page

        print(f"Visiting {current_url} the {i} page")
        visited_urls.add(current_url)
        headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        response = requests.get(current_url, headers=headers)

        if response.status_code != 200:
            print(f"Failed to fetch {current_url}")
            continue  # Skip the page if there's an issue fetching it

        # Parse the page with BeautifulSoup
        soup = BeautifulSoup(response.text, 'html.parser')

        # Extract all paragraphs
        paragraphs = soup.find_all('p')
        if paragraphs:
            search_query_lower = search_query.lower()  # Lowercase the search query once for reuse
            for paragraph in paragraphs:
                text = paragraph.get_text().strip()
                if text:
                    # Check if the paragraph contains the keyword (search query)
                    if search_query_lower in text.lower():
                        ltext = text.split('\u2026')
                        cleaned_list = [s.strip() for s in ltext if s.strip()]
                        ltext = ' '.join(cleaned_list)
                        print(ltext)
                        is_duplicate = False
                        for result in search_results:
                            lresult = result.split('\u2026')
                            cleaned_list = [s.strip() for s in lresult if s.strip()]
                            lresult = ' '.join(cleaned_list)
                            print(ltext.lower() in lresult.lower() or lresult.lower() in ltext.lower())
                            if ltext.lower() in lresult.lower() or lresult.lower() in ltext.lower():
                                if len(ltext) >= len(lresult):
                                    try:
                                        search_results.remove(lresult)
                                        search_results.append(ltext)
                                    except ValueError:
                                        print("Item not found in the list.")
                                    is_duplicate = True
                                    break
                        if not is_duplicate:
                            search_results.append(ltext)  # Add to search results

        # Get all internal links on the current page
        internal_links = get_internal_links(current_url, soup)

        # Add new internal links to the pages_to_visit list
        for link in internal_links:
            if link not in visited_urls:
                pages_to_visit.append(link)
        i += 1

    # After finishing all scraping, process the text and entities
    for result in search_results:
        all_text += result + ''
        # Extract entities from the text using spaCy
        entities = extract_entities(result)
        all_entities.extend(entities)
    print("TEXT:  ",search_results)
    return all_text, all_entities, search_results, extract_sentences(all_text)