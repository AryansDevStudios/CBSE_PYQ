import os
import shutil
import zipfile
import subprocess
import tempfile
import requests
import urllib3
from urllib.parse import urljoin

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

session = requests.Session()
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PUBLIC_DIR = os.path.join(BASE_DIR, 'public')
IT_DIR = os.path.join(PUBLIC_DIR, 'Information_Technology')

ARCHIVE_QP = 'https://web.archive.org/web/20220810103311/https://www.cbse.gov.in/cbsenew/question-paper.html'
ARCHIVE_MS = 'https://web.archive.org/web/20220810103311/https://www.cbse.gov.in/cbsenew/marking-scheme.html'

def download_file(url):
    print(f"Downloading {url} ...")
    r = session.get(url, headers=headers, stream=True, verify=False, timeout=60)
    if r.status_code != 200:
        raise Exception(f"Failed HTTP {r.status_code} for {url}")
    suffix = '.' + url.split('?')[0].split('.')[-1].lower()
    tmp = tempfile.NamedTemporaryFile(suffix=suffix, delete=False)
    for chunk in r.iter_content(chunk_size=8192):
        if chunk:
            tmp.write(chunk)
    tmp.close()
    return tmp.name

def process_2018():
    qp_dir = os.path.join(IT_DIR, 'Information_Technology_2018')
    ms_dir = os.path.join(IT_DIR, 'Information_Technology_2018_ms')
    os.makedirs(qp_dir, exist_ok=True)
    os.makedirs(ms_dir, exist_ok=True)

    # 2018 QP: FIT.zip and ICT.zip
    for path in ['question-paper/2018/X/FIT.zip', 'question-paper/2018/X/ICT.zip']:
        u = urljoin(ARCHIVE_QP, path)
        tmp = download_file(u)
        with zipfile.ZipFile(tmp) as z:
            for member in z.infolist():
                if member.filename.lower().endswith('.pdf'):
                    fname = os.path.basename(member.filename)
                    if fname:
                        with z.open(member) as src, open(os.path.join(qp_dir, fname), 'wb') as dst:
                            shutil.copyfileobj(src, dst)
                        print(f"  [2018 QP] Saved: {fname}")
        os.remove(tmp)

    # 2018 MS: FIT.zip
    u = urljoin(ARCHIVE_MS, 'marking-scheme/2018/X/FIT.zip')
    tmp = download_file(u)
    with zipfile.ZipFile(tmp) as z:
        for member in z.infolist():
            if member.filename.lower().endswith('.pdf'):
                fname = os.path.basename(member.filename)
                if fname:
                    with z.open(member) as src, open(os.path.join(ms_dir, fname), 'wb') as dst:
                        shutil.copyfileobj(src, dst)
                    print(f"  [2018 MS] Saved: {fname}")
    os.remove(tmp)

def process_2017():
    qp_dir = os.path.join(IT_DIR, 'Information_Technology_2017')
    ms_dir = os.path.join(IT_DIR, 'Information_Technology_2017_ms')
    os.makedirs(qp_dir, exist_ok=True)
    os.makedirs(ms_dir, exist_ok=True)

    # 2017 QP: others.rar contains 'others/53 FOUNDATION OF INFORMATION TECH..pdf'
    u = urljoin(ARCHIVE_QP, 'question-paper/2017/X/others.rar')
    tmp = download_file(u)
    temp_extract = tempfile.mkdtemp()
    try:
        subprocess.run(['tar', '-xf', tmp, '-C', temp_extract], check=True)
        for root, dirs, files in os.walk(temp_extract):
            for f in files:
                if 'FOUNDATION OF INFORMATION' in f.upper() or 'FIT' in f.upper():
                    shutil.copy(os.path.join(root, f), os.path.join(qp_dir, f))
                    print(f"  [2017 QP] Saved: {f}")
    finally:
        shutil.rmtree(temp_extract, ignore_errors=True)
        os.remove(tmp)

    # 2017 QP Comptt: 'Information Techno_N.pdf'
    try:
        u_comptt = urljoin(ARCHIVE_QP, 'question-paper/2017-comptt/X/Information Techno_N.pdf')
        r = session.get(u_comptt, headers=headers, stream=True, verify=False, timeout=30)
        if r.status_code == 200:
            dest = os.path.join(qp_dir, 'Information Techno_N.pdf')
            with open(dest, 'wb') as f:
                for chunk in r.iter_content(8192):
                    if chunk:
                        f.write(chunk)
            print(f"  [2017 QP] Saved: Information Techno_N.pdf")
    except Exception as e:
        print(f"  [2017 QP Comptt] {e}")

    # 2017 MS: Found. of Inform. Tech.rar
    u = urljoin(ARCHIVE_MS, 'marking-scheme/2017/X/Found. of Inform. Tech.rar')
    tmp = download_file(u)
    temp_extract = tempfile.mkdtemp()
    try:
        subprocess.run(['tar', '-xf', tmp, '-C', temp_extract], check=True)
        for root, dirs, files in os.walk(temp_extract):
            for f in files:
                if f.lower().endswith('.pdf'):
                    dest_name = f"MS_2017_{f}"
                    shutil.copy(os.path.join(root, f), os.path.join(ms_dir, dest_name))
                    print(f"  [2017 MS] Saved: {dest_name}")
    finally:
        shutil.rmtree(temp_extract, ignore_errors=True)
        os.remove(tmp)

def process_2016():
    qp_dir = os.path.join(IT_DIR, 'Information_Technology_2016')
    ms_dir = os.path.join(IT_DIR, 'Information_Technology_2016_ms')
    os.makedirs(qp_dir, exist_ok=True)
    os.makedirs(ms_dir, exist_ok=True)

    # 2016 QP 1: FIT_DELHI_X_2016_D.zip
    u = urljoin(ARCHIVE_QP, 'question-paper/2016/X/FIT_DELHI_X_2016_D.zip')
    tmp = download_file(u)
    with zipfile.ZipFile(tmp) as z:
        for member in z.infolist():
            if member.filename.lower().endswith('.pdf'):
                fname = os.path.basename(member.filename)
                if fname:
                    with z.open(member) as src, open(os.path.join(qp_dir, fname), 'wb') as dst:
                        shutil.copyfileobj(src, dst)
                    print(f"  [2016 QP] Saved: {fname}")
    os.remove(tmp)

    # 2016 QP 2: others.zip (extract 053 Foundation of Information Technology.pdf, 055 Information and Communication Tech..pdf)
    u = urljoin(ARCHIVE_QP, 'question-paper/2016/X/others.zip')
    tmp = download_file(u)
    with zipfile.ZipFile(tmp) as z:
        for member in z.infolist():
            if any(k in member.filename.upper() for k in ['FOUNDATION OF INFORMATION', 'INFORMATION AND COMMUNICATION']):
                fname = os.path.basename(member.filename)
                if fname:
                    with z.open(member) as src, open(os.path.join(qp_dir, fname), 'wb') as dst:
                        shutil.copyfileobj(src, dst)
                    print(f"  [2016 QP] Saved: {fname}")
    os.remove(tmp)

    # 2016 QP 3: others_N.zip (extract NSQF 589 Information Technology.pdf)
    u = urljoin(ARCHIVE_QP, 'question-paper/2016/X/others_N.zip')
    tmp = download_file(u)
    with zipfile.ZipFile(tmp) as z:
        for member in z.infolist():
            if 'INFORMATION TECHNOLOGY' in member.filename.upper():
                fname = os.path.basename(member.filename)
                if fname:
                    with z.open(member) as src, open(os.path.join(qp_dir, fname), 'wb') as dst:
                        shutil.copyfileobj(src, dst)
                    print(f"  [2016 QP] Saved: {fname}")
    os.remove(tmp)

    # 2016 MS 1: FIT.zip
    u = urljoin(ARCHIVE_MS, 'marking-scheme/2016/X/FIT.zip')
    tmp = download_file(u)
    with zipfile.ZipFile(tmp) as z:
        for member in z.infolist():
            if member.filename.lower().endswith('.pdf'):
                fname = os.path.basename(member.filename)
                if fname:
                    with z.open(member) as src, open(os.path.join(ms_dir, fname), 'wb') as dst:
                        shutil.copyfileobj(src, dst)
                    print(f"  [2016 MS] Saved: {fname}")
    os.remove(tmp)

    # 2016 MS 2: Informatiion_Technology.pdf (direct PDF)
    u = urljoin(ARCHIVE_MS, 'marking-scheme/2016/X/Informatiion_Technology.pdf')
    r = session.get(u, headers=headers, stream=True, verify=False, timeout=60)
    if r.status_code == 200:
        dest = os.path.join(ms_dir, 'Information_Technology_MS_2016.pdf')
        with open(dest, 'wb') as f:
            for chunk in r.iter_content(8192):
                if chunk:
                    f.write(chunk)
        print("  [2016 MS] Saved: Information_Technology_MS_2016.pdf")

if __name__ == '__main__':
    print("=== Processing 2018 ===")
    process_2018()
    print("\n=== Processing 2017 ===")
    process_2017()
    print("\n=== Processing 2016 ===")
    process_2016()
    print("\nAll done!")
