import os
import re
import requests
import urllib3
from bs4 import BeautifulSoup
from urllib.parse import urljoin

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

archive_url = "https://web.archive.org/web/20220810103311/https://www.cbse.gov.in/cbsenew/question-paper.html"
headers = {'User-Agent': 'Mozilla/5.0'}

from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

session = requests.Session()
retry = Retry(connect=5, read=5, backoff_factor=1)
adapter = HTTPAdapter(max_retries=retry)
session.mount('http://', adapter)
session.mount('https://', adapter)

print("Fetching archived question paper links...")
response = session.get(archive_url, headers=headers, verify=False, timeout=30)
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
    # Search for exactly a 4 digit year surrounded by slashes, e.g., /2020/ or /2019/
    # This also avoids confusing with the wayback machine timestamp /20220810103311/
    match = re.search(r'/(20[0-2]\d)/', url.upper())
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
    download_url = urljoin(archive_url, href)
    
    # The filename might have query params from wayback machine or trailing slashes, so we split by '/'
    # The real filename should end with .zip or .pdf
    filename = href.split('/')[-1]
    if '?' in filename:
        filename = filename.split('?')[0]
        
    # Target directory structure
    subject_dir = os.path.join(public_dir, subject)
    year_dir = os.path.join(subject_dir, f"{subject}_{year}")
    
    os.makedirs(year_dir, exist_ok=True)
    
    file_path = os.path.join(year_dir, filename)
    
    # We only download if it hasn't been downloaded already
    if not os.path.exists(file_path):
        print(f"Downloading {filename} to {year_dir}...")
        try:
            r = session.get(download_url, headers=headers, stream=True, verify=False, timeout=60)
            if r.status_code == 200:
                with open(file_path, 'wb') as f:
                    for chunk in r.iter_content(chunk_size=4096):
                        if chunk:
                            f.write(chunk)
                print(f"Saved {file_path}")
                count += 1
            else:
                print(f"Failed to download {download_url} - Status Code: {r.status_code}")
        except Exception as e:
            print(f"Error downloading {download_url}: {e}")
    else:
        # Avoid printing 'Already exists' for everything to keep output clean, unless it's a new year
        pass

print(f"All archived downloads completed! Downloaded {count} new files.")
