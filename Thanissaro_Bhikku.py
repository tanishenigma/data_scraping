import json
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

# The main index page
url = "https://www.accesstoinsight.org/lib/authors/thanissaro/index.html"

headers = {
    'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}

print(f"Fetching index: {url}...")
response = requests.get(url, headers=headers)

if response.status_code != 200:
    print(f"Failed to load index. Status: {response.status_code}")
    exit()

soup = BeautifulSoup(response.text, 'html.parser')
section_links = soup.select('a[href*="Section"]')
id=0
all_data = []

print(f"Found {len(section_links)} sections. Starting extraction...")

for link in section_links:
    href = link.get('href')
    full_url = urljoin(url, href)
    
    print(f"Processing: {href}...", end=" ", flush=True)
    
    try:
        page_res = requests.get(full_url, headers=headers)
        if page_res.status_code == 200:
            page_soup = BeautifulSoup(page_res.text, 'html.parser')
            
            id=id+1
            # 1. Get Title
            title_tag = page_soup.find('h1')
            title = title_tag.get_text(strip=True) if title_tag else "No Title"
            
            # 2. Get Subtitle
            subtitle_tag = page_soup.find('div', class_='subtitle')
            subtitle = subtitle_tag.get_text(strip=True) if subtitle_tag else ""
            
            # 3. Get Paragraphs (only from the main content area)
            # We target <p> tags inside the <main> tag to avoid nav/footer text
            content_area = page_soup.find('main', id='content')
            paragraphs = []
            if content_area:
                paragraphs = [p.get_text(strip=True) for p in content_area.find_all('p')]
            
						
            # Combine into a dictionary
            section_data = {
                "source_url": full_url,
                "id":id,
                "title": title,
                "subtitle": subtitle,
                "paragraphs": paragraphs
            }
            
            all_data.append(section_data)
            print("Done.")
        else:
            print(f"Skipped (Status {page_res.status_code})")
            
    except Exception as e:
        print(f"Error: {e}")

# Save everything to a JSON file
with open('essays_data.json', 'w', encoding='utf-8') as f:
    json.dump(all_data, f, ensure_ascii=False, indent=4)

print(f"\nSuccess! Extracted {len(all_data)} essays to 'essays_data.json'.")