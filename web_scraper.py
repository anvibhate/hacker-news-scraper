"""
Simple Web Scraper
------------------
A beginner-friendly Python web scraper that pulls top stories from Hacker News.
Great for learning requests + BeautifulSoup basics.

Usage:
    pip install requests beautifulsoup4
    python web_scraper.py
"""

import requests
from bs4 import BeautifulSoup
import csv
from datetime import datetime


def scrape_hacker_news(num_stories=10):
    """Scrape the top stories from Hacker News."""

    url = "https://news.ycombinator.com/"
    response = requests.get(url)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    stories = []
    # Each story on HN has a row with class "athing"
    rows = soup.select(".athing")[:num_stories]

    for row in rows:
        rank_tag = row.select_one(".rank")
        title_tag = row.select_one(".titleline > a")

        # The score/comments are in the next sibling row
        subtext = row.find_next_sibling("tr")
        score_tag = subtext.select_one(".score") if subtext else None
        comments_tag = subtext.select("a")[-1] if subtext else None

        rank = rank_tag.text.strip(".") if rank_tag else "N/A"
        title = title_tag.text if title_tag else "N/A"
        link = title_tag["href"] if title_tag and title_tag.has_attr("href") else "N/A"
        score = score_tag.text if score_tag else "0 points"

        # Parse comment count
        comment_text = comments_tag.text if comments_tag else ""
        if "comment" in comment_text:
            comments = comment_text.split("\xa0")[0]
        else:
            comments = "0"

        stories.append({
            "rank": rank,
            "title": title,
            "link": link,
            "score": score,
            "comments": comments,
        })

    return stories


def save_to_csv(stories, filename=None):
    """Save scraped stories to a CSV file."""

    if filename is None:
        today = datetime.now().strftime("%Y-%m-%d")
        filename = f"hn_top_stories_{today}.csv"

    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["rank", "title", "link", "score", "comments"])
        writer.writeheader()
        writer.writerows(stories)

    print(f"Saved {len(stories)} stories to {filename}")
    return filename


def display_stories(stories):
    """Print stories to the terminal in a readable format."""

    print("\n" + "=" * 60)
    print("  HACKER NEWS - TOP STORIES")
    print("=" * 60)

    for story in stories:
        print(f"\n  #{story['rank']}  {story['title']}")
        print(f"       {story['score']} | {story['comments']} comments")
        print(f"       {story['link']}")

    print("\n" + "=" * 60)


if __name__ == "__main__":
    print("Scraping Hacker News...")
    stories = scrape_hacker_news(num_stories=10)
    display_stories(stories)
    save_to_csv(stories)

# TODO: add option to filter stories by minimum score
