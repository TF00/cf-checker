import requests
from bs4 import BeautifulSoup
import schedule
import time
import json
import os
from datetime import datetime

# 監視キーワード
KEYWORDS = ["神奈川", "町田", "会員", "VIP"]

# 巡回対象のURL（RSSがないためHTMLスクレイピングで対応）
TARGET_SITES = {
    "makuake": "https://www.makuake.com/",
    "readyfor": "https://readyfor.jp/",
    "campfire": "https://camp-fire.jp/",
    "kickstarter": "https://www.kickstarter.com/discover"
}

# Discord Webhook
WEBHOOK_URL = "https://discord.com/api/webhooks/あなたのURL"

# 通知履歴ファイル
NOTIFIED_FILE = "data.json"


def load_notified_urls():
    if os.path.exists(NOTIFIED_FILE):
        with open(NOTIFIED_FILE, "r") as f:
            return set(json.load(f))
    return set()


def save_notified_urls(urls):
    with open(NOTIFIED_FILE, "w") as f:
        json.dump(list(urls), f, indent=2)


def notify_discord(title, url, site_name):
    content = f"【{site_name}】\n{title}\n{url}"
    payload = {"content": content}
    requests.post(WEBHOOK_URL, json=payload)


def keyword_found(text):
    return any(keyword in text for keyword in KEYWORDS)


def scrape_makuake():
    url = TARGET_SITES["makuake"]
    response = requests.get(url)
    soup = BeautifulSoup(response.text, "html.parser")
    projects = soup.select("a.c-project-card__link")

    result = []
    for project in projects:
        title = project.get("title", "")
        href = project.get("href")
        full_url = f"https://www.makuake.com{href}" if href.startswith("/") else href

        if keyword_found(title):
            result.append((title, full_url, "Makuake"))
    return result


def scrape_readyfor():
    url = TARGET_SITES["readyfor"]
    response = requests.get(url)
    soup = BeautifulSoup(response.text, "html.parser")
    cards = soup.select("div.project-card a[href^='/projects/']")

    result = []
    for card in cards:
        title = card.get("title", card.text.strip())
        href = card.get("href")
        full_url = f"https://readyfor.jp{href}"
        if keyword_found(title):
            result.append((title, full_url, "READYFOR"))
    return result


def scrape_campfire():
    url = TARGET_SITES["campfire"]
    response = requests.get(url)
    soup = BeautifulSoup(response.text, "html.parser")
    links = soup.select("a[href^='/projects/']")

    result = []
    for link in links:
        title = link.text.strip()
        href = link.get("href")
        full_url = f"https://camp-fire.jp{href}"
        if keyword_found(title):
            result.append((title, full_url, "CAMPFIRE"))
    return result


def scrape_kickstarter():
    url = TARGET_SITES["kickstarter"]
    response = requests.get(url)
    soup = BeautifulSoup(response.text, "html.parser")
    cards = soup.select("div.js-react-proj-card a.soft-black")

    result = []
    for card in cards:
        title = card.text.strip()
        href = card.get("href")
        if not href.startswith("http"):
            href = f"https://www.kickstarter.com{href}"
        if keyword_found(title):
            result.append((title, href, "Kickstarter"))
    return result


def check_all_sites():
    print(f"[{datetime.now()}] 巡回開始")
    notified = load_notified_urls()
    all_results = []

    for scraper in [scrape_makuake, scrape_readyfor, scrape_campfire, scrape_kickstarter]:
        try:
            all_results += scraper()
        except Exception as e:
            print(f"巡回失敗: {scraper.__name__} → {e}")

    new_items = [(t, u, s) for (t, u, s) in all_results if u not in notified]

    for title, url, site_name in new_items:
        notify_discord(title, url, site_name)
        notified.add(url)

    if new_items:
        print(f"🔔 新規通知: {len(new_items)} 件")
        save_notified_urls(notified)
    else:
        print("🔕 新規なし")


# 毎日12:00に実行
schedule.every().day.at("12:00").do(check_all_sites)

if __name__ == "__main__":
    print("📡 Bot起動中（毎日12:00に巡回）")
    while True:
        schedule.run_pending()
        time.sleep(60)
