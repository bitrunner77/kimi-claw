#!/usr/bin/env python3
"""
Produce complete video by stitching B-roll, voiceover, text overlays
"""

import argparse
import json
import os
import random
import subprocess

from moviepy.editor import (
    VideoFileClip, AudioFileClip, ImageClip, TextClip,
    CompositeVideoClip, concatenate_videoclips, ColorClip
)
from moviepy.video.fx.all import fadein, fadeout

PEXELS_API_KEY = os.getenv("PEXELS_API_KEY")


def download_stock_footage(query, duration, output_dir):
    """Download stock footage from Pexels"""
    if not PEXELS_API_KEY:
        print("Warning: PEXELS_API_KEY not set, using placeholder clips")
        return []
    
    import requests
    
    url = "https://api.pexels.com/videos/search"
    headers = {"Authorization": PEXELS_API_KEY}
    params = {
        "query": query,
        "per_page": 10,
        "orientation": "landscape",
        "min_duration": 10
    }
    
    try:
        response = requests.get(url, headers=headers, params=params)
        data = response.json()
        
        clips = []
        for video in data.get("videos", [])[:5]:
            # Get HD video file
            video_files = [f for f in video["video_files"] if f["quality"] == "hd"]
            if video_files:
                video_url = video_files[0]["link"]
                filename = f"{query.replace(' ', '_')}_{video['id']}.mp4"
                filepath = os.path.join(output_dir, filename)
                
                # Download
                r = requests.get(video_url)
                with open(filepath, 'wb') as f:
                    f.write(r.content)
                clips.append(filepath)
        
        return clips
    except Exception as e:
        print(f"Error downloading footage: {e}")
        return []


def create_text_overlay(text, duration, size=(1280, 720)):
    """Create text clip with styling"""
    txt_clip = TextClip(
        text,
        fontsize=60,
        color='white',
        font='DejaVu-Sans-Bold',
        stroke_color='black',
        stroke_width=2,
        size=size,
        method='caption',
        align='center'
    ).set_duration(duration)
    
    return txt_clip


def create_title_card(title, duration=3):
    """Create animated title card"""
    # Background
    bg = ColorClip(size=(1280, 720), color=(20, 20, 20)).set_duration(duration)
    
    # Title text
    txt = TextClip(
        title,
        fontsize=80,
        color='yellow',
        font='DejaVu-Sans-Bold',
        stroke_color='black',
        stroke_width=3
    ).set_duration(duration).set_position('center')
    
    # Animate
    txt = fadein(txt, 0.5).set_start(0.2)
    txt = fadeout(txt, 0.5)
    
    return CompositeVideoClip([bg, txt])


def produce_video(script_path, voiceover_path, thumbnail_path, output_path, broll_source="pexels"):
    """Main video production function"""
    
    print("🎬 Starting video production...")
    
    # Load script data
    json_path = script_path.replace('.txt', '_data.json')
    try:
        with open(json_path, 'r') as f:
            script_data = json.load(f)
    except:
        print("Warning: Could not load script data JSON")
        script_data = {"segments": []}
    
    # Load voiceover
    print("🎵 Loading voiceover...")
    voiceover = AudioFileClip(voiceover_path)
    total_duration = voiceover.duration
    print(f"   Voiceover duration: {total_duration:.1f}s")
    
    # Create output directory for temp files
    temp_dir = os.path.dirname(output_path)
    os.makedirs(temp_dir, exist_ok=True)
    
    # Build video segments
    clips = []
    
    # 1. Title card (3 seconds)
    print("🎨 Creating title card...")
    title = script_data.get("title", "Video Title")
    title_clip = create_title_card(title, 3)
    clips.append(title_clip)
    
    # 2. Main content segments
    print("🎞️  Creating content segments...")
    segments = script_data.get("segments", [])
    
    if not segments:
        # Fallback: single segment
        segments = [{"timestamp": "0:00", "text": "Content", "duration": total_duration}]
    
    # Calculate segment durations
    segment_duration = (total_duration - 3) / max(len(segments), 1)
    
    for i, segment in enumerate(segments):
        text = segment.get("text", "")[:100]  # Limit text length
        broll_query = segment.get("broll_suggestion", "abstract background")
        
        print(f"   Segment {i+1}/{len(segments)}: {broll_query[:30]}...")
        
        # Try to get B-roll footage
        footage_dir = os.path.join(temp_dir, "broll")
        os.makedirs(footage_dir, exist_ok=True)
        
        broll_clips = download_stock_footage(broll_query, segment_duration, footage_dir)
        
        if broll_clips and os.path.exists(broll_clips[0]):
            # Use stock footage
            clip = VideoFileClip(broll_clips[0]).subclip(0, min(segment_duration, 10))
            clip = clip.resize((1280, 720))
        else:
            # Fallback: colored background with animation
            color = random.choice([(30, 30, 50), (50, 30, 30), (30, 50, 30)])
            clip = ColorClip(size=(1280, 720), color=color).set_duration(segment_duration)
        
        # Add text overlay if meaningful
        if len(text) > 20:
            words = text.split()[:10]  # First 10 words
            short_text = " ".join(words) + "..."
            txt_clip = create_text_overlay(short_text, segment_duration)
            clip = CompositeVideoClip([clip, txt_clip.set_position(('center', 600))])
        
        clip = clip.set_duration(segment_duration)
        clips.append(clip)
    
    # 3. Outro card (5 seconds)
    print("🏁 Creating outro...")
    outro_bg = ColorClip(size=(1280, 720), color=(10, 10, 10)).set_duration(5)
    outro_text = TextClip(
        "Subscribe for More!\n\ud83d\udc47 Like \u00b7 Subscribe \u00b7 Share",
        fontsize=50,
        color='white',
        font='DejaVu-Sans-Bold'
    ).set_duration(5).set_position('center')
    outro = CompositeVideoClip([outro_bg, outro_text])
    clips.append(outro)
    
    # Concatenate all clips
    print("\u2795 Concatenating video clips...")
    final_video = concatenate_videoclips(clips, method="compose")
    
    # Add voiceover
    print("\ud83d\udd0a Adding voiceover...")
    
    # Extend voiceover with silence if needed
    video_duration = final_video.duration
    if voiceover.duration < video_duration:
        silence_duration = video_duration - voiceover.duration
        # Create silence
        from moviepy.audio.AudioClip import AudioArrayClip
        import numpy as np
        silence = AudioArrayClip(np.zeros((int(silence_duration * 44100), 2)), fps=44100)
        voiceover = concatenate_audioclips([voiceover, silence])
    
    final_video = final_video.set_audio(voiceover)
    
    # Export
    print(f"\ud83d\udcbe Exporting video to: {output_path}")
    final_video.write_videofile(
        output_path,
        fps=30,
        codec='libx264',
        audio_codec='aac',
        temp_audiofile=os.path.join(temp_dir, 'temp-audio.m4a'),
        remove_temp=True
    )
    
    # Cleanup
    final_video.close()
    voiceover.close()
    
    print(f"\u2705 Video complete: {output_path}")
    return True


def concatenate_audioclips(clips):
    """Concatenate audio clips"""
    from moviepy.audio.AudioClip import concatenate_audioclips as concat
    return concat(clips)


def main():
    parser = argparse.ArgumentParser(description="Produce YouTube video")
    parser.add_argument("--script", required=True, help="Script file path")
    parser.add_argument("--voiceover", required=True, help="Voiceover audio path")
    parser.add_argument("--thumbnail", help="Thumbnail image path")
    parser.add_argument("--broll-source", default="pexels", choices=["pexels", "local"],
                       help="Source for B-roll footage")
    parser.add_argument("--output", default="final_video.mp4", help="Output video path")
    args = parser.parse_args()
    
    print("🎬 YouTube Video Producer")
    print("=" * 50)
    
    produce_video(
        args.script,
        args.voiceover,
        args.thumbnail,
        args.output,
        args.broll_source
    )


if __name__ == "__main__":
    main()
