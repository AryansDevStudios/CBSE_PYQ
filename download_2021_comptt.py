import os
import requests
import urllib3
from urllib.parse import urljoin
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

archive_url = "https://web.archive.org/web/20220810103311/https://www.cbse.gov.in/cbsenew/question-paper.html"
headers = {'User-Agent': 'Mozilla/5.0'}

session = requests.Session()
retry = Retry(connect=5, read=5, backoff_factor=1)
adapter = HTTPAdapter(max_retries=retry)
session.mount('http://', adapter)
session.mount('https://', adapter)

files_to_download = [
    ('English', 'ENGLISH_LITERATURE.zip'),
    ('Hindi', 'HINDI_A.zip'),
    ('Mathematics', 'MATHEMATICS_BASIC.zip'),
    ('Mathematics', 'MATHEMATICS_STD.zip'),
    ('Social_Science', 'SOCIAL_SCIENCE.zip')
]

public_dir = os.path.join(os.getcwd(), 'public')
count = 0

for subject, filename in files_to_download:
    url_path = f"question-paper/2021-COMPTT/X/{filename}"
    download_url = urljoin(archive_url, url_path)
    
    subject_dir = os.path.join(public_dir, subject)
    # The user wanted years, so we will use 2021
    year_dir = os.path.join(subject_dir, f"{subject}_2021")
    os.makedirs(year_dir, exist_ok=True)
    
    file_path = os.path.join(year_dir, filename)
    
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

print(f"\nCompleted downloading {count} 2021 compartment ZIP files.")
