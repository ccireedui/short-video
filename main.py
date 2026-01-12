import os
import sys

sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from narrative_engine import NarrativeEngine
from visual_composition import VisualComposition
from audio_synthesis import AudioSynthesis
from asset_acquisition import AssetAcquisition
from trend_discovery import TrendDiscovery

def main():
    print("=== Zero-Cost Automated Content Pipeline: Full Automation ===")
    
    output_dir = os.path.join(os.path.dirname(__file__), 'output')
    os.makedirs(output_dir, exist_ok=True)
    
    trend_engine = TrendDiscovery()
    topic = trend_engine.get_trend()
    
    try:
        print(f"[*] Automated Trend: {topic}")
    except UnicodeEncodeError:
        safe_topic = topic.encode('ascii', 'replace').decode('ascii')
        print(f"[*] Automated Trend: {safe_topic}")
    
    narrator = NarrativeEngine()
    script = narrator.generate_script(topic)
    
    if not isinstance(script, dict) or 'hook' not in script or 'body' not in script:
        print("[!] Invalid script structure! Using emergency fallback.")
        script = {
            "hook": "Let me tell you about an interesting topic.",
            "body": "This topic has fascinated researchers for years. The science behind it reveals surprising connections to our daily lives. Understanding these principles helps us see the world differently. Recent discoveries have opened new perspectives on this subject. The implications stretch across multiple fields and disciplines.",
            "keywords": ["science", "education", "learning"]
        }
    
    audio_engine = AudioSynthesis()
    audio_path = os.path.join(output_dir, 'temp_audio.mp3')
    subtitle_path = None
    
    try:
        audio_path, subtitle_path = audio_engine.generate_audio(script, audio_path)
        
        if subtitle_path and os.path.exists(subtitle_path):
            with open(subtitle_path, 'r', encoding='utf-8') as f:
                srt_content = f.read()
                print(f"[DEBUG] SRT file size: {len(srt_content)} chars")
                if srt_content:
                    safe_preview = srt_content[:300].encode('ascii', 'replace').decode('ascii')
                    print(f"[DEBUG] SRT Content Preview:\n{safe_preview}")
                else:
                    print("[!] WARNING: SRT file is empty!")
        else:
            print("[!] WARNING: SRT file not found!")
            
    except Exception as e:
        print(f"[!] Audio/Subtitle Error: {e}")
        print("[!] Pipeline will continue with fallback...")
        with open(audio_path, 'wb') as f:
            f.write(b'')
        subtitle_path = None
    
    asset_engine = AssetAcquisition()
    keywords = script.get('keywords', ['nature'])
    query = keywords[0] if keywords else 'nature'
    
    print(f"[*] Searching for video asset: '{query}'")
    video_url = asset_engine.search_video(query)
    
    video_path = None
    if video_url:
        video_path = os.path.join(output_dir, 'temp_video.mp4')
        success = asset_engine.download_video(video_url, video_path)
        if not success:
            print("[!] Video download failed. Will use color background.")
            video_path = None
    else:
        print("[!] No video asset found. Using color background.")
    
    music_path = os.path.join(output_dir, 'background_music.mp3')
    if not os.path.exists(music_path):
        asset_engine.get_background_music(music_path)
    
    composer = VisualComposition()
    output_file = os.path.join(output_dir, 'final_video.mp4')
    
    try:
        success = composer.compose_video(
            script, 
            audio_path, 
            video_path, 
            output_file, 
            music_path=music_path, 
            subtitle_path=subtitle_path
        )
        
        if success:
            print(f"\n{'='*60}")
            print(f"✅ SUCCESS! Video created: {output_file}")
            print(f"{'='*60}")
        else:
            print("\n[!] Video composition failed!")
            
    except Exception as e:
        print(f"\n[!] Composition Error: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n=== Pipeline Complete ===")

if __name__ == "__main__":
    main()