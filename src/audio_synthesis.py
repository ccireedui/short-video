import asyncio
import edge_tts
import os

class AudioSynthesis:
    def __init__(self, voice="en-US-AriaNeural"):
        self.voice = voice
    
    async def _generate_audio(self, text: str, output_path: str) -> str:
        """Async method to generate audio with word-level timing for subtitles."""
        print(f"[*] Generating TTS audio and subtitles...")
        
        communicate = edge_tts.Communicate(text, self.voice)
        submaker = edge_tts.SubMaker()
        
        audio_data = bytearray()
        word_count = 0
        
        # Stream audio and collect timing data
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio_data.extend(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                submaker.create_sub((chunk["offset"], chunk["duration"]), chunk["text"])
                word_count += 1
        
        # Write audio file
        with open(output_path, "wb") as file:
            file.write(audio_data)
        
        print(f"[*] Processed {word_count} words for subtitles")
        
        subtitle_path = output_path.replace(".mp3", ".srt")
        
        try:
            if hasattr(submaker, 'generate_subs'):
                srt_content = submaker.generate_subs()
            else:
                srt_content = submaker.generate_subs(format='srt')
        except (AttributeError, TypeError):
            print("[!] SubMaker API issue, using direct generation")
            srt_content = str(submaker)
        
        if not srt_content or len(srt_content.strip()) == 0 or word_count == 0:
            print("[!] WARNING: Empty or invalid SRT generated!")
            srt_content = self._create_fallback_srt(text)
        
        with open(subtitle_path, "w", encoding="utf-8") as file:
            file.write(srt_content)
        
        if os.path.exists(subtitle_path):
            file_size = os.path.getsize(subtitle_path)
            print(f"[*] SRT file created: {file_size} bytes")
            
            try:
                with open(subtitle_path, "r", encoding="utf-8") as f:
                    first_lines = f.read(200)
                    if first_lines:
                        safe_preview = first_lines.encode('ascii', 'replace').decode('ascii')
                        print(f"[*] SRT Preview:\n{safe_preview}...")
                    else:
                        print("[!] WARNING: SRT file is empty!")
            except Exception as e:
                print(f"[!] Could not read SRT preview: {e}")
        else:
            print("[!] ERROR: SRT file was not created!")
            
        return subtitle_path
    
    def _create_fallback_srt(self, text: str) -> str:
        """Creates a basic SRT file when edge-tts doesn't generate proper timing."""
        print("[*] Creating fallback SRT (edge-tts didn't provide timing)")
        
        words = text.split()
        if not words:
            return ""
        
        srt_lines = []
        chunk_size = 5
        duration_per_word = 0.4
        
        index = 1
        current_time = 0.0
        
        for i in range(0, len(words), chunk_size):
            chunk = words[i:i + chunk_size]
            chunk_text = " ".join(chunk)
            
            start_time = current_time
            end_time = start_time + (len(chunk) * duration_per_word)
            
            start_stamp = self._format_srt_time(start_time)
            end_stamp = self._format_srt_time(end_time)
            
            srt_lines.append(f"{index}")
            srt_lines.append(f"{start_stamp} --> {end_stamp}")
            srt_lines.append(chunk_text)
            srt_lines.append("")
            
            current_time = end_time
            index += 1
        
        return "\n".join(srt_lines)
    
    def _format_srt_time(self, seconds: float) -> str:
        """Formats seconds into SRT timestamp: HH:MM:SS,mmm."""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millis = int((seconds % 1) * 1000)
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"
    
    def generate_audio(self, script: dict, output_path: str):
        """Generates TTS audio file for the script. Returns tuple: (audio_path, subtitle_path)."""
        print(f"[*] AudioSynthesis: Generating audio using {self.voice}...")
        
        text = f"{script['hook']} {script['body']}"
        text = text.encode('ascii', 'ignore').decode('ascii')
        
        if len(text) > 3000:
            print(f"[!] Text too long ({len(text)} chars), truncating to 3000")
            text = text[:3000]
        
        if len(text) < 20:
            print("[!] Text too short after cleaning, using fallback")
            text = "This is an automated test message. The content could not be generated properly."
        
        try:
            subtitle_path = asyncio.run(self._generate_audio(text, output_path))
            print(f"[*] Audio saved to {output_path}")
            print(f"[*] Subtitles saved to {subtitle_path}")
            return output_path, subtitle_path
        except Exception as e:
            print(f"[!] AudioSynthesis Error: {e}")
            import traceback
            traceback.print_exc()
            
            print("[!] Attempting emergency fallback...")
            try:
                async def save_basic():
                    communicate = edge_tts.Communicate(text, self.voice)
                    await communicate.save(output_path)
                
                asyncio.run(save_basic())
                
                # Create basic SRT manually
                subtitle_path = output_path.replace(".mp3", ".srt")
                srt_content = self._create_fallback_srt(text)
                with open(subtitle_path, "w", encoding="utf-8") as f:
                    f.write(srt_content)
                
                print(f"[*] Emergency audio saved to {output_path}")
                print(f"[*] Emergency SRT saved to {subtitle_path}")
                
                return output_path, subtitle_path
            except Exception as e2:
                print(f"[!] Emergency fallback also failed: {e2}")
                raise

if __name__ == "__main__":
    # Test
    audio = AudioSynthesis()
    script = {
        "hook": "Hello world. This is a test.", 
        "body": "This is a test of the emergency broadcast system. If this were a real emergency, you would be instructed where to tune for information."
    }
    audio_path, srt_path = audio.generate_audio(script, "test_audio.mp3")
    
    # Verify SRT
    if os.path.exists(srt_path):
        with open(srt_path, 'r', encoding='utf-8') as f:
            print("\n=== SRT CONTENT ===")
            print(f.read())