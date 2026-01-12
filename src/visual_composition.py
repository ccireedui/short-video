from moviepy import VideoFileClip, AudioFileClip, TextClip, CompositeVideoClip, ImageClip
import moviepy.video.fx as vfx
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import textwrap
import os

class VisualComposition:
    def __init__(self):
        pass

    def create_text_image(self, text, size, color=None):
        """Creates a PIL image with text centered and transparent background."""
        width, height = size
        img = Image.new('RGBA', size, (0, 0, 0, 0)) 
        draw = ImageDraw.Draw(img)
        
        try:
            font = ImageFont.truetype("arialbd.ttf", 50)
        except IOError:
            try:
                font = ImageFont.truetype("arial.ttf", 50)
            except IOError:
                font = ImageFont.load_default()
            
        max_chars = 25
        lines = textwrap.wrap(text, width=max_chars)
        wrapped_text = "\n".join(lines)
        
        bbox = draw.multiline_textbbox((0, 0), wrapped_text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        x = (width - text_width) / 2
        y = height - text_height - 150
        
        if y < 0:
            y = 50
        
        outline_color = "black"
        text_color = "white"
        shadow_color = (0, 0, 0, 200)
        thickness = 5
        shadow_offset = 6
        
        draw.multiline_text(
            (x + shadow_offset, y + shadow_offset), 
            wrapped_text, 
            font=font, 
            fill=shadow_color, 
            align="center"
        )

        for off_x in range(-thickness, thickness+1):
            for off_y in range(-thickness, thickness+1):
                if off_x == 0 and off_y == 0: 
                    continue
                draw.multiline_text(
                    (x+off_x, y+off_y), 
                    wrapped_text, 
                    font=font, 
                    fill=outline_color, 
                    align="center"
                )
        
        draw.multiline_text(
            (x, y), 
            wrapped_text, 
            font=font, 
            fill=text_color, 
            align="center"
        )
        
        return np.array(img)

    def parse_srt(self, srt_path):
        """Parses SRT file into a list of ((start, end), text)."""
        subtitles = []
        if not os.path.exists(srt_path):
            print(f"[!] SRT file not found: {srt_path}")
            return subtitles

        with open(srt_path, "r", encoding="utf-8") as f:
            content = f.read()

        blocks = content.strip().split('\n\n')
        print(f"[*] Parsing {len(blocks)} subtitle blocks...")
        
        for block in blocks:
            lines = block.split('\n')
            if len(lines) >= 3:
                    times = lines[1].split(' --> ')
                    start = self._time_to_seconds(times[0])
                    end = self._time_to_seconds(times[1])
                    text = " ".join(lines[2:])
                    subtitles.append(((start, end), text))
                except Exception as e:
                    print(f"[!] Error parsing subtitle block: {e}")
                    continue
        
        print(f"[*] Successfully parsed {len(subtitles)} subtitles")
        return subtitles

    def _time_to_seconds(self, time_str):
        """Converts SRT timestamp (00:00:01,000) to seconds."""
        time_str = time_str.strip().replace(',', '.')
        parts = time_str.split(':')
        h = int(parts[0])
        m = int(parts[1])
        s = float(parts[2])
        return h * 3600 + m * 60 + s

    def compose_video(self, script: dict, audio_path: str, video_path: str, 
                     output_path: str, music_path: str = None, subtitle_path: str = None):
        """Composes the final video from script, audio, background video, music, and subtitles."""
        print(f"[*] VisualComposition: Composing video with Subtitles & Music...")
        
        try:
            voice_clip = AudioFileClip(audio_path)
            duration = voice_clip.duration
            print(f"[*] Audio duration: {duration:.2f}s")
        except Exception as e:
            print(f"[!] Error loading audio: {e}")
            return False

        target_resolution = (1080, 1920) 
        
        if video_path and os.path.exists(video_path):
            try:
                video_clip = VideoFileClip(video_path)
                vid_w, vid_h = video_clip.size
                target_w, target_h = target_resolution
                
                ratio_w = target_w / vid_w
                ratio_h = target_h / vid_h
                scale = max(ratio_w, ratio_h)
                
                video_clip = video_clip.resized(new_size=scale)
                video_clip = video_clip.with_position("center")
                video_clip = video_clip.cropped(
                    width=target_w, 
                    height=target_h, 
                    x_center=vid_w*scale/2, 
                    y_center=vid_h*scale/2
                )
                print(f"[*] Background video loaded and cropped to {target_resolution}")
            except Exception as e:
                print(f"[!] Error loading video: {e}. Using color background.")
                video_clip = None
        else:
            video_clip = None

        if video_clip is None:
            from moviepy import ColorClip
            video_clip = ColorClip(size=target_resolution, color=(20, 20, 40), duration=duration)
            print("[*] Using color background")

        if video_clip.duration < duration:
            video_clip = video_clip.with_effects([vfx.Loop(duration=duration)])
        video_clip = video_clip.with_duration(duration)
        
        final_audio = voice_clip
        if music_path and os.path.exists(music_path):
            try:
                print("[*] Mixing background music...")
                music_clip = AudioFileClip(music_path)
                
                if music_clip.duration < duration:
                    from moviepy import ConcatenateAudioClip
                    repeats = int(duration / music_clip.duration) + 1
                    looped_music = ConcatenateAudioClip([music_clip] * repeats)
                    music_clip = looped_music.with_duration(duration)
                else:
                    music_clip = music_clip.with_duration(duration)
                
                try: 
                    from moviepy.audio.fx.MultiplyVolume import MultiplyVolume
                    music_clip = music_clip.with_effects([MultiplyVolume(0.15)])
                except ImportError:
                    music_clip = music_clip.with_volume_scaled(0.15)
                
                from moviepy.audio.AudioClip import CompositeAudioClip
                final_audio = CompositeAudioClip([music_clip, voice_clip])
                print("[*] Music mixed successfully")
            except Exception as e:
                print(f"[!] Music mix error: {e}")

        video_clip = video_clip.with_audio(final_audio)
        
        clips_to_composite = [video_clip]
        
        if subtitle_path and os.path.exists(subtitle_path):
            print("[*] Parsing and overlaying subtitles...")
            subs = self.parse_srt(subtitle_path)
            
            if not subs:
                print("[!] No subtitles parsed from SRT file")
            else:
                subtitle_clips = []
                for (start, end), txt in subs:
                    if start >= duration:
                        continue
                    if end > duration:
                        end = duration
                    
                    if not txt.strip():
                        continue
                    
                    try:
                        img = self.create_text_image(txt, target_resolution)
                        txt_clip = (ImageClip(img)
                                   .with_start(start)
                                   .with_duration(end - start)
                                   .with_position("center"))
                        subtitle_clips.append(txt_clip)
                        print(f"  [*] Subtitle {len(subtitle_clips)}: {start:.2f}s-{end:.2f}s: '{txt[:30]}...'")
                    except Exception as e:
                        print(f"[!] Error creating subtitle clip: {e}")
                        continue
                
                clips_to_composite.extend(subtitle_clips)
                print(f"[*] Added {len(subtitle_clips)} subtitle clips")
        else:
            print("[*] No subtitles found, using static hook text")
            txt_content = script['hook']
            img_array = self.create_text_image(txt_content, target_resolution)
            txt_clip = ImageClip(img_array).with_duration(duration)
            clips_to_composite.append(txt_clip)

        print(f"[*] Compositing {len(clips_to_composite)} clips...")
        final_clip = CompositeVideoClip(clips_to_composite, size=target_resolution)
        final_clip = final_clip.with_duration(duration)
        
        print(f"[*] Writing video to {output_path}...")
        final_clip.write_videofile(
            output_path, 
            fps=30, 
            codec='libx264', 
            audio_codec='aac', 
            threads=4,
            preset='medium'
        )
        print(f"[*] Video saved to {output_path}")
        
        # Clean up
        video_clip.close()
        if music_path:
            try:
                music_clip.close()
            except:
                pass
        
        return True