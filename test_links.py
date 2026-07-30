import urllib.request
import re
from bs4 import BeautifulSoup

url = "https://www.cbse.gov.in/cbsenew/question-paper.html"
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
html = urllib.request.urlopen(req).read()

soup = BeautifulSoup(html, 'html.parser')

links = soup.find_all('a', href=True)
for link in links:
    href = link['href']
    if '/X/' in href:
        print(href, link.text)
