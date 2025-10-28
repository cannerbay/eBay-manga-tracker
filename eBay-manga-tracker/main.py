import sys, os
from bs4 import BeautifulSoup
import requests
import json
import os
import re
import random
import time


def resource_path(relative_path):
    """Find the correct file path even when inside an exe"""
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


USER_AGENTS = [
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 15_0; rv:140.0) Gecko/20100101 Firefox/140.0",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.7300.148 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 15_0) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64; rv:132.0) Gecko/20100101 Firefox/132.0",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:134.0) Gecko/20100101 Firefox/134.0",
    "Mozilla/5.0 (Linux; Android 12; RMX3370 Build/RKQ1.211103.002; wv) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/100.0.4896.127 Mobile Safari/537.36",
    "Mozilla/5.0 (Linux; Android 11; CPH2069) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/101.0.2285.108 Mobile Safari/537.36",
    "Mozilla/5.0 (Linux; Android 9; KFMAWI Build/PS7323.2834N; wv) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/100.0.4896.127 Safari/537.36"
]


def get_headers():
    ua = random.choice(USER_AGENTS)
    headers = {
        "User-Agent": ua,
        "Accept": (
            "text/html,application/xhtml+xml,application/xml;"
            "q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8"
        ),
        "Accept-Language": "en-US,en;q=0.9",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
        "Sec-Fetch-Dest": "document",
        "Sec-Fetch-Mode": "navigate",
        "Sec-Fetch-Site": "none",
        "Sec-Fetch-User": "?1",
        "Referer": random.choice([
            "https://www.ebay.com/",
            "https://www.google.com/",
            "https://duckduckgo.com/"
        ])
    }
    return headers


from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


def get_response(session, url, max_attempts=3, backoff=2):
    for attempt in range(max_attempts):
        try:
            headers = get_headers()
            response = session.get(url, headers=headers, timeout=20)
            response.raise_for_status()
            return response
        except Exception as e:
            if attempt == max_attempts - 1:
                print(f"[ERROR] Max attempts reached: {e}")
                break
            else:
                print(f"[WARNING] {e} occurred. Retrying... (attempt {attempt + 1})")
                time.sleep(backoff)
                backoff *= 2
    return None


def extract_items(response, session, max_attempts=3):
    for attempt in range(max_attempts):
        soup = BeautifulSoup(response.text, "html.parser")
        scripts = soup.find_all("script", {'type': 'application/ld+json'})
        for script in scripts:
            try:
                data = json.loads(script.string)
                items = data['about']['offers']['itemOffered']
                return items
            except Exception as e:
                continue
        if attempt < max_attempts - 1:
            wait = random.uniform(5, 10)
            print(f"[INFO] Items not found, retrying in {wait:.2f}s...")
            time.sleep(wait)
            response = get_response(response.url, session=session)
    print("[WARNING] Failed to extract items after retries.")
    return None


def create_scraped_list(items):
    scraped_list = []
    pattern = r'/itm/(\d+)'
    for item in items:
        item_url = item.get('url')
        item_url = item_url.strip()
        match = re.search(pattern, item_url)
        itm_id = match.group(1) if match else None

        internal_data = {
            "name": item.get('name'),
            "url": item_url,
            "price": item['offers'].get('price', ""),
            "itm_id": itm_id
        }
        scraped_list.append(internal_data)

    return scraped_list


def create_seen_items_set(scraped_list):
    seen_itms = set()
    for book in scraped_list:
        seen_itms.add(book.get('itm_id'))
    return seen_itms


def load_seen_items():
    filename = resource_path("seen_items")
    if os.path.exists(filename):
        with open(filename, "r") as f:
            return set(json.load(f))
    return set()


def seen_items_file(seen_itms):
    filename = resource_path("seen_items")
    old_ids = load_seen_items()
    old_ids.update(seen_itms)

    with open(filename, "w") as f:
        json.dump(list(old_ids), f)

    return old_ids


def scraped_file(scraped_list):
    scraped_books = resource_path("raw_scraped_books")

    if os.path.exists(scraped_books):
        with open(scraped_books, "r") as f:
            old_books = json.load(f)
    else:
        old_books = []

    old_books.extend(scraped_list)

    with open(scraped_books, "w") as f:
        json.dump(old_books, f)


def matches_file(potentials):
    matches_file = resource_path("matches_file")
    if os.path.exists(matches_file):
        with open(matches_file, "r") as f:
            matches = json.load(f)
    else:
        matches = []

    matches.extend(potentials)

    with open(matches_file, "w") as f:
        json.dump(matches, f)


def target_file():
    target_file = resource_path("mangas.txt")
    mangas = []
    with open(target_file, "r", encoding="UTF-8", errors="ignore") as f:
        for line in f:
            parts = line.split("|")

            manga_parts = {
                "name": parts[0],
                "author": parts[1],
                "isbn": parts[2],
                "category": parts[3]
            }
            mangas.append(manga_parts)
        return mangas


def potential_matches(mangas, scraped_list):
    potentials = []
    for book in scraped_list:
        scraped_book_name = book.get('name')
        scraped_book_url = book.get('url')

        if not scraped_book_name:
            continue

        scraped_book_name = scraped_book_name.strip().lower()

        for manga in mangas:
            manga_name = manga.get('name').strip().lower()
            if manga_name in scraped_book_name or scraped_book_name in manga_name or manga_name == scraped_book_name:
                print('[INFO] Potential match found.')
                potential_match = {"name": manga_name, "link": scraped_book_url}
                potentials.append(potential_match)
    return potentials


import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


def send_email(subject, body, to_email):
    sender_email = "YOUR_EMAIL@gmail.com"
    app_password = "YOUR_APP_PASSWORD"
    smtp_server = "smtp.gmail.com"
    smtp_port = 587

    msg = MIMEMultipart()
    msg["From"] = sender_email
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    try:
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            server.login(sender_email, app_password)
            server.send_message(msg)
        print(f"[INFO] Email sent to {to_email}")
    except Exception as e:
        print(f"[ERROR] Failed to send email: {e}")


def build_url(page_num):
    base = "https://www.ebay.com/b/Manga-Asian-Comics/33346/bn_7117708263"
    params = "_sop=10&mag=1&rt=nc"
    return f"{base}?_pgn={page_num}&{params}"


def main():
    page_num = 1
    max_page = 10

    old_ids = load_seen_items()
    stop_scraping = False

    session = requests.session()
    retry_strategy = Retry(
        total=3,
        backoff_factor=1,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["HEAD", "GET", "OPTIONS"]
    )
    adapter = HTTPAdapter(max_retries=retry_strategy, pool_connections=100, pool_maxsize=100)
    session.mount("https://", adapter)
    session.mount("http://", adapter)

    all_potentials = []

    while page_num <= max_page and not stop_scraping:
        url = build_url(page_num)
        print(f"\n[INFO] Scraping page {page_num}: {url}")

        response = get_response(session, url)
        if response is None:
            print("[WARNING] Failed to get a valid response. Retrying next page or stopping.")
            break

        items = extract_items(response, session)
        if not items:
            print("[WARNING] No items found on this page. Stopping.")
            break

        scraped_list = create_scraped_list(items)
        print(f"[INFO] {len(scraped_list)} items found on page {page_num}.")
        scraped_file(scraped_list)

        new_scraped = []
        overlap_count = 0
        for item in scraped_list:
            if item['itm_id'] in old_ids:
                print(f"[INFO] Already seen item {item['itm_id']} ('{item['name']}'). Skipping.")
                overlap_count += 1
                continue
            new_scraped.append(item)

        overlap_ratio = overlap_count / len(scraped_list)
        print(f"[INFO] Page {page_num} old_ids overlap ratio: {overlap_ratio:.2%}")

        stop_after_page = False
        if overlap_ratio > 0.8:
            print("[INFO] Too many already-seen items (old_ids overlap). Will stop after processing this page.")
            stop_after_page = True

        if new_scraped:
            print(f"[INFO] Saving {len(new_scraped)} new items.")
            seen_itms = create_seen_items_set(new_scraped)
            old_ids = seen_items_file(seen_itms)

            mangas = target_file()
            potentials = potential_matches(mangas, new_scraped)
            if potentials:
                print(f"[INFO] Found {len(potentials)} potential matches on page {page_num}.")
                matches_file(potentials)
                all_potentials.extend(potentials)
            else:
                print("[INFO] No potential matches found on this page.")

        time.sleep(random.uniform(4, 10))
        page_num += 1
        if stop_after_page:
            stop_scraping = True

    if all_potentials:
        email_body = "\n".join(
            [f"{i + 1}. {p['name']} -> {p['link']}" for i, p in enumerate(all_potentials)]
        )
        send_email("New Manga Matches!", email_body, "RECIPIENT_EMAIL@gmail.com")
        print(f"[INFO] Sent email with {len(all_potentials)} total matches.")
    else:
        print("[INFO] No potentials found overall.")

    print("\n[INFO] Scraping finished.")


if __name__ == "__main__":
    main()