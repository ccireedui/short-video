import requests
import os
import random
from dotenv import load_dotenv

load_dotenv()

class AssetAcquisition:
    def __init__(self):
        self.api_key = os.getenv("PEXELS_API_KEY")
        if not self.api_key:
            print("[!] Pexels API Key not found in environment variables.")
        
    def search_video(self, query: str, orientation="portrait", size="medium"):
        """Searches for a video on Pexels."""
        if not self.api_key:
            print("[!] No API Key, returning None.")
            return None

        print(f"[*] AssetAcquisition: Searching Pexels for '{query}'...")
        headers = {
            "Authorization": self.api_key
        }
        url = f"https://api.pexels.com/videos/search?query={query}&orientation={orientation}&size={size}&per_page=5"
        
        try:
            response = requests.get(url, headers=headers)
            if response.status_code == 200:
                data = response.json()
                videos = data.get("videos", [])
                if videos:
                    video = random.choice(videos)
                    video_files = video.get("video_files", [])
                    best_file = next((f for f in video_files if f['height'] >= 1080), video_files[0] if video_files else None)
                    return best_file['link'] if best_file else None
                else:
                    print(f"[*] No videos found for '{query}'.")
                    return None
            else:
                print(f"[!] Pexels API Error: {response.status_code} - {response.text}")
                return None
        except Exception as e:
            print(f"[!] AssetAcquisition Connection Error: {e}")
            return None

    def download_video(self, url: str, output_path: str):
        """
        Downloads a video from a URL.
        """
        if not url:
            return False
            
        print(f"[*] Downloading asset from {url}...")
        try:
            headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
            response = requests.get(url, headers=headers, stream=True)
            if response.status_code == 200:
                with open(output_path, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        f.write(chunk)
                print(f"[*] Asset saved to {output_path}")
                return True
            else:
                print(f"[!] Download failed: {response.status_code}")
                return False
        except Exception as e:
            print(f"[!] Download Error: {e}")
            return False

    def get_background_music(self, output_path: str):
        """
        Downloads a default royalty-free background track if it doesn't exist.
        """
        if os.path.exists(output_path):
            return output_path
            
        print("[*] AssetAcquisition: Downloading background music...")
        url = "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3"
        
        try:
             self.download_video(url, output_path) 
             return output_path
        except Exception as e:
            print(f"[!] Music Download Error: {e}")
            return None

if __name__ == "__main__":
    # Test
    # Need API KEY in .env
    aa = AssetAcquisition()
    link = aa.search_video("nature")
    if link:
        aa.download_video(link, "test_asset.mp4")
