from playwright.sync_api import sync_playwright
import requests
import xml.etree.ElementTree as ET
import random
import time

class TrendDiscovery:
    def __init__(self):
        pass

    def _is_english(self, text: str) -> bool:
        """Check if text is primarily English (at least 80% ASCII characters)."""
        if not text:
            return False
        
        cleaned = ''.join(c for c in text if c.isalnum() or c.isspace())
        if not cleaned:
            return False
            
        ascii_count = sum(1 for c in cleaned if ord(c) < 128)
        ratio = ascii_count / len(cleaned)
        return ratio > 0.8

    def _clean_trend_text(self, text: str) -> str:
        """Clean trend text by removing emojis, hashtags, and extra symbols."""
        cleaned = ''.join(c for c in text if ord(c) < 127 or c.isspace())
        cleaned = cleaned.replace('#', '')
        
        if " created by " in cleaned:
            cleaned = cleaned.split(" created by ")[0]
        
        cleaned = ' '.join(cleaned.split())
        return cleaned.strip()

    def _get_tiktok_trends_real(self):
        """Scrapes tiktok.com/explore using Playwright for REAL trends."""
        print("[*] TrendDiscovery: Scraping tiktok.com/explore...")
        trends = []
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()
                page.goto("https://www.tiktok.com/explore", timeout=60000)
                
                try:
                    page.wait_for_selector('div[data-e2e="explore-item"]', timeout=10000)
                except:
                    print("[!] Timeout waiting for selectors on TikTok.")
                    browser.close()
                    return []

                elements = page.query_selector_all('div[data-e2e="explore-item"]')
                
                for el in elements[:20]:
                    img = el.query_selector('img')
                    if img:
                        alt_txt = img.get_attribute('alt')
                        if alt_txt:
                            cleaned = self._clean_trend_text(alt_txt)
                            if len(cleaned) > 10 and self._is_english(cleaned):
                                trends.append(cleaned)
                                continue

                    txt = el.inner_text()
                    cleaned = self._clean_trend_text(txt)
                    if len(cleaned) > 10 and self._is_english(cleaned):
                        trends.append(cleaned)

                browser.close()
                print(f"[*] Found {len(trends)} English trends from TikTok")
                
        except Exception as e:
            print(f"[!] TikTok Scraping Error: {e}")
            return []

        return list(set(trends))

    def _get_google_trends_fallback(self):
        """Fetches Google Trends RSS as a reliable fallback."""
        print("[*] TrendDiscovery: Fetching Google Trends (fallback)...")
        try:
            url = "https://trends.google.com/trends/trendingsearches/daily/rss?geo=US"
            headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
            response = requests.get(url, headers=headers, timeout=10)
            if response.status_code == 200:
                root = ET.fromstring(response.content)
                trends = []
                for item in root.findall('.//item'):
                    title = item.find('title')
                    if title is not None:
                        cleaned = self._clean_trend_text(title.text)
                        if self._is_english(cleaned):
                            trends.append(cleaned)
                print(f"[*] Found {len(trends)} trends from Google")
                return trends
            else:
                print(f"[!] Google Trends Status: {response.status_code}")
        except Exception as e:
            print(f"[!] Google Trends Error: {e}")
        return []

    def get_trend(self) -> str:
        """Returns a single trending topic (English only)."""
        fallback_topics = [
            "The Mysteries of Black Holes",
            "How Artificial Intelligence Works",
            "The Science Behind Dreams",
            "Ancient Civilizations Mysteries",
            "The Future of Space Exploration",
            "Ocean Depths Unknown Facts",
            "Quantum Physics Explained",
            "The Power of Human Brain",
            "Climate Change Explained",
            "The History of the Internet"
        ]

        trends = self._get_tiktok_trends_real()
        valid_trends = []
        for t in trends:
            if 10 <= len(t) <= 80 and self._is_english(t):
                valid_trends.append(t)
        
        if not valid_trends:
            print("[!] No valid TikTok trends. Trying Google Trends...")
            trends = self._get_google_trends_fallback()
            for t in trends:
                if 10 <= len(t) <= 80 and self._is_english(t):
                    valid_trends.append(t)
        
        if not valid_trends:
            selected = random.choice(fallback_topics)
            print(f"[!] No valid trends found. Using educational fallback: {selected}")
            return selected

        selected = random.choice(valid_trends)
        print(f"[*] Selected Trend: {selected}")
        return selected

if __name__ == "__main__":
    td = TrendDiscovery()
    for i in range(3):
        print(f"\n--- Test {i+1} ---")
        print(td.get_trend())