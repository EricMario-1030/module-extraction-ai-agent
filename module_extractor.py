import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import json
import os

visited_urls = set()

def fetch_page(url):
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code == 200:
            return response.text
    except:
        return None

def extract_links(base_url, soup):
    links = set()
    for a in soup.find_all("a", href=True):
        full_url = urljoin(base_url, a["href"])
        if urlparse(full_url).netloc == urlparse(base_url).netloc:
            links.add(full_url.split("#")[0])
    return links

def extract_modules_from_page(soup):
    modules = []
    current_module = None
    current_submodule = None

    for tag in soup.find_all(["h2", "h3", "p"]):
        if tag.name == "h2":
            if current_module:
                modules.append(current_module)
            current_module = {
                "module": tag.text.strip(),
                "Description": "",
                "Submodules": {}
            }
            current_submodule = None

        elif tag.name == "h3" and current_module:
            current_submodule = tag.text.strip()
            current_module["Submodules"][current_submodule] = ""

        elif tag.name == "p" and current_module:
            text = tag.text.strip()
            if current_submodule:
                current_module["Submodules"][current_submodule] += " " + text
            else:
                current_module["Description"] += " " + text

    if current_module:
        modules.append(current_module)

    return modules

def crawl(url, depth=1):
    if depth == 0 or url in visited_urls:
        return []

    visited_urls.add(url)
    html = fetch_page(url)
    if not html:
        return []

    soup = BeautifulSoup(html, "html.parser")
    modules = extract_modules_from_page(soup)

    links = extract_links(url, soup)
    for link in list(links)[:5]:
        modules.extend(crawl(link, depth - 1))

    return modules

def main():
    urls = [
    "https://wordpress.org/documentation/",
    "https://support.neo.space/hc/en-us"
]

    

    all_modules = []
    for url in urls:
        all_modules.extend(crawl(url, depth=2))

    os.makedirs("output", exist_ok=True)
    with open("output/modules.json", "w", encoding="utf-8") as f:
        json.dump(all_modules, f, indent=2)

    print("✅ Module extraction completed. Check output/modules.json")

if __name__ == "__main__":
    main()
