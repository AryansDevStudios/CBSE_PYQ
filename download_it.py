import os
import re
import shutil
import zipfile
import subprocess
import requests
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

session = requests.Session()
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PUBLIC_DIR = os.path.join(BASE_DIR, 'public')
IT_DIR = os.path.join(PUBLIC_DIR, 'Information_Technology')

# Items to download: (type: 'qp' or 'ms', year: str, url: str)
SOURCES = [
    # 2026
    ('qp', '2026', 'https://www.cbse.gov.in/cbsenew/question-paper/2026/X/Information_Technology.zip'),
    ('ms', '2026', 'https://www.cbse.gov.in/cbsenew/marking-scheme/2026/X/402_INFORMATION_TECHNOLOGY.zip'),
    
    # 2025
    ('qp', '2025', 'https://www.cbse.gov.in/cbsenew/question-paper/2025/X/89_Information_Technology.pdf'),
    ('ms', '2025', 'https://www.cbse.gov.in/cbsenew/Marking-Scheme/2025/X/X_402_MS_Information_Technology.pdf'),

    # 2024
    ('qp', '2024', 'https://www.cbse.gov.in/cbsenew/question-paper/2024/X/Information_Technology.zip'),
    ('ms', '2024', 'https://www.cbse.gov.in/cbsenew/Marking-Scheme/2024/X/Information_Technology.zip'),

    # 2023
    ('qp', '2023', 'https://www.cbse.gov.in/cbsenew/question-paper/2023/X/89_Information_Technology.zip'),
    ('ms', '2023', 'https://www.cbse.gov.in/cbsenew/Marking-Scheme/2023/X/Information_Technology.zip'),

    # 2022
    ('qp', '2022', 'https://www.cbse.gov.in/cbsenew/question-paper/2022/X/Information%20Technology.zip'),
    ('ms', '2022', 'https://www.cbse.gov.in/cbsenew/Marking-Scheme/2022/X/Information_Technology.zip'),

    # 2021 (Compartment / Special exams)
    ('qp', '2021', 'https://web.archive.org/web/20220810103311/https://www.cbse.gov.in/cbsenew/question-paper/2021-COMPTT/X/INFORMATION_TECHNOLOGY.zip'),
    ('ms', '2021', 'https://web.archive.org/web/20220810103311/https://www.cbse.gov.in/cbsenew/marking-scheme/2021-COMPTT/X/INFORMATION_TECHNOLOGY_402.zip'),

    # 2020
    ('qp', '2020', 'https://web.archive.org/web/20220810103311/https://www.cbse.gov.in/cbsenew/question-paper/2020/X/Information%20Technology.pdf'),
    ('ms', '2020', 'https://web.archive.org/web/20220810103311/https://www.cbse.gov.in/cbsenew/marking-scheme/2020/X/INFORMATION%20TECHNOLOGY%20(402)%20MARKING%20SCHEME.pdf'),

    # 2019
    ('qp', '2019', 'https://web.archive.org/web/20220810103311/https://www.cbse.gov.in/cbsenew/question-paper/2019/X/INFORMATION%20TECHNOLOGY.zip'),
    ('ms', '2019', 'https://web.archive.org/web/20220810103311/https://www.cbse.gov.in/cbsenew/marking-scheme/2019/X/INFORMATION%20TECHNOLOGY.zip'),
]

def download_and_extract():
    os.makedirs(IT_DIR, exist_ok=True)

    for item_type, year, url in SOURCES:
        folder_suffix = f"_{year}_ms" if item_type == 'ms' else f"_{year}"
        target_dir = os.path.join(IT_DIR, f"Information_Technology{folder_suffix}")
        os.makedirs(target_dir, exist_ok=True)

        url_path = url.split('?')[0]
        original_name = url_path.split('/')[-1]
        temp_file_path = os.path.join(target_dir, original_name)

        print(f"\n[{item_type.upper()} {year}] Downloading from: {url}")
        try:
            res = session.get(url, headers=headers, stream=True, verify=False, timeout=60)
            if res.status_code != 200:
                print(f"  [ERROR] HTTP {res.status_code} for {url}")
                continue

            with open(temp_file_path, 'wb') as f:
                for chunk in res.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
            print(f"  [SUCCESS] Downloaded: {original_name} ({os.path.getsize(temp_file_path)} bytes)")

            # Handle extraction if archive
            if original_name.lower().endswith('.zip'):
                try:
                    with zipfile.ZipFile(temp_file_path, 'r') as z:
                        for member in z.infolist():
                            if member.is_dir():
                                continue
                            base_name = os.path.basename(member.filename)
                            if not base_name or base_name.startswith('.'):
                                continue
                            dest = os.path.join(target_dir, base_name)
                            with z.open(member) as src, open(dest, 'wb') as dst:
                                shutil.copyfileobj(src, dst)
                            print(f"    Extracted: {base_name}")
                    os.remove(temp_file_path)
                except Exception as ze:
                    print(f"    [ZIP ERROR] Failed to extract {original_name}: {ze}")

            elif original_name.lower().endswith('.rar'):
                temp_extract_path = os.path.join(target_dir, 'temp_rar')
                os.makedirs(temp_extract_path, exist_ok=True)
                try:
                    res_tar = subprocess.run(['tar', '-xf', temp_file_path, '-C', temp_extract_path], capture_output=True, text=True)
                    if res_tar.returncode == 0:
                        for r, _, f_list in os.walk(temp_extract_path):
                            for fn in f_list:
                                if not fn.startswith('.'):
                                    shutil.move(os.path.join(r, fn), os.path.join(target_dir, fn))
                                    print(f"    Extracted RAR: {fn}")
                        os.remove(temp_file_path)
                    else:
                        print(f"    [RAR ERROR] {res_tar.stderr}")
                finally:
                    if os.path.exists(temp_extract_path):
                        shutil.rmtree(temp_extract_path)

        except Exception as e:
            print(f"  [EXCEPTION] Error downloading {url}: {e}")

if __name__ == '__main__':
    download_and_extract()
