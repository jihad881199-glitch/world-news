import os
import requests
import feedparser
from datetime import datetime

# ---- CONFIG ----
BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]

# RSS feeds - general news (mix of Bangladesh + World)
# Add/remove feeds here as you like
RSS_FEEDS = {
    "Prothom Alo": "https://www.prothomalo.com/feed/",
    "BBC Bangla": "https://feeds.bbci.co.uk/bengali/rss.xml",
    "BBC World": "https://feeds.bbci.co.uk/news/world/rss.xml",
    "Al Jazeera": "https://www.aljazeera.com/xml/rss/all.xml",
}

ARTICLES_PER_SOURCE = 5


def fetch_news():
    all_news = []
    for source, url in RSS_FEEDS.items():
        try:
            feed = feedparser.parse(url)
            entries = feed.entries[:ARTICLES_PER_SOURCE]
            for entry in entries:
                title = entry.get("title", "No title")
                link = entry.get("link", "")
                all_news.append(f"• {title}\n  {link}")
            if entries:
                all_news.insert(
                    len(all_news) - len(entries),
                    f"\n📰 *{source}*"
                )
        except Exception as e:
            all_news.append(f"\n⚠️ {source} fetch failed: {e}")
    return all_news


def build_message():
    today = datetime.now().strftime("%d %B, %Y")
    header = f"🗞️ *Daily News Update — {today}*\n"
    news_lines = fetch_news()
    body = "\n".join(news_lines)
    return f"{header}\n{body}"


def send_telegram_message(text):
    # Telegram has a 4096 character limit per message, so split if needed
    max_len = 4000
    chunks = [text[i:i + max_len] for i in range(0, len(text), max_len)]

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    for chunk in chunks:
        payload = {
            "chat_id": CHAT_ID,
            "text": chunk,
            "parse_mode": "Markdown",
            "disable_web_page_preview": True,
        }
        response = requests.post(url, data=payload)
        if not response.ok:
            print("Failed to send:", response.text)
        else:
            print("Message sent successfully.")


if __name__ == "__main__":
    message = build_message()
    send_telegram_message(message)
