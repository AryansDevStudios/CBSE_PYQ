import os
import re
import requests
import urllib3
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

archive_url = "https://web.archive.org/web/20220812024017/https://www.cbse.gov.in/cbsenew/marking-scheme.html"
headers = {'User-Agent': 'Mozilla/5.0'}

session = requests.Session()
retry = Retry(connect=5, read=5, backoff_factor=1)
adapter = HTTPAdapter(max_retries=retry)
session.mount('http://', adapter)
session.mount('https://', adapter)

print("Fetching archived marking scheme links...")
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
    match = re.search(r'/(20[0-2]\d(?:-COMPTT)?)/', url.upper())
    if match:
        return match.group(1).replace('-COMPTT', '')
    
    # Check for just 4 digits if nothing found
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
        
    # We still exclude COMPARTMENT string matching if it was explicitly COMPARTMENT except for 2021
    # But wait, earlier we included 2021 COMPTT explicitly.
    # We'll just allow COMPARTMENT for 2021, and exclude for others.
    year_found = get_year(href)
    if not year_found:
        continue
        
    if ('COMPARTMENT' in href_upper or 'COMPTT' in href_upper) and year_found != '2021':
        continue
        
    # Exclude Hindi Course B and English Communicative
    if 'COMMUNICATIVE' in href_upper or 'HINDI_B' in href_upper or 'COURSE_B' in href_upper:
        continue
        
    subject = get_subject_name(href_upper)
    if not subject:
        continue
        
    # Construct full URL
    download_url = urljoin(archive_url, href)
    
    filename = href.split('/')[-1]
    if '?' in filename:
        filename = filename.split('?')[0]
        
    # Target directory structure
    subject_dir = os.path.join(public_dir, subject)
    year_dir = os.path.join(subject_dir, f"{subject}_{year_found}_ms")
    
    os.makedirs(year_dir, exist_ok=True)
    
    file_path = os.path.join(year_dir, filename)
    
    if not os.path.exists(file_path):
        print(f"Downloading MS {filename} to {year_dir}...")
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

print(f"All archived MS downloads completed! Downloaded {count} new files.")
