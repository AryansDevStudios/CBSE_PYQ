import os
import re
import requests
import urllib3
from bs4 import BeautifulSoup
from urllib.parse import urljoin

# Disable insecure request warnings if verify=False is used
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

base_url = "https://www.cbse.gov.in/cbsenew/question-paper.html"
domain_url = "https://www.cbse.gov.in/cbsenew/"
headers = {'User-Agent': 'Mozilla/5.0'}

print("Fetching question paper links...")
response = requests.get(base_url, headers=headers, verify=False)
soup = BeautifulSoup(response.text, 'html.parser')

links = soup.find_all('a', href=True)

def get_subject_name(url):
    url_upper = url.upper()
    if 'HINDI' in url_upper:
        return 'Hindi'
    elif 'ENGLISH' in url_upper or 'ENGLNL' in url_upper or 'ENG_LNL' in url_upper:
        return 'English'
    elif 'MATH' in url_upper:
        return 'Mathematics'
    elif 'SOCIAL' in url_upper or 'SSC' in url_upper:
        return 'Social_Science'
    elif 'SCIENCE' in url_upper:
        return 'Science'
    return None

def get_year(url):
    # e.g., question-paper/2026/X/...
    match = re.search(r'question-paper/(\d{4})/', url.lower())
    if match:
        return match.group(1)
    return None

public_dir = os.path.join(os.getcwd(), 'public')

count = 0
for link in links:
    href = link['href']
    href_upper = href.upper()
    
    # Must be Class X
    if '/X/' not in href_upper:
        continue
        
    # Exclude compartment papers
    if 'COMPARTMENT' in href_upper or 'COMPTT' in href_upper:
        continue
        
    # Exclude Hindi Course B and English Communicative
    if 'COMMUNICATIVE' in href_upper or 'HINDI_B' in href_upper or 'COURSE_B' in href_upper:
        continue
        
    subject = get_subject_name(href_upper)
    if not subject:
        continue
        
    year = get_year(href)
    if not year:
        continue
        
    # Construct full URL
    download_url = urljoin(domain_url, href)
    filename = href.split('/')[-1]
    
    # Target directory structure
    subject_dir = os.path.join(public_dir, subject)
    year_dir = os.path.join(subject_dir, f"{subject}_{year}")
    
    os.makedirs(year_dir, exist_ok=True)
    
    file_path = os.path.join(year_dir, filename)
    
    if not os.path.exists(file_path):
        print(f"Downloading {filename} to {year_dir}...")
        try:
            r = requests.get(download_url, headers=headers, stream=True, verify=False)
            if r.status_code == 200:
                with open(file_path, 'wb') as f:
                    for chunk in r.iter_content(chunk_size=1024):
                        if chunk:
                            f.write(chunk)
                print(f"Saved {file_path}")
                count += 1
            else:
                print(f"Failed to download {download_url} - Status Code: {r.status_code}")
        except Exception as e:
            print(f"Error downloading {download_url}: {e}")
    else:
        print(f"Already exists: {file_path}")

print(f"All downloads completed! Downloaded {count} files.")
