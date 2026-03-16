#!/usr/bin/env python3
"""
Produce complete video with AI video generation (WaveSpeed/Kie AI) + MoviePy stitching
"""

import argparse
import json
import os
import random
import subprocess
import time
from urllib.parse import urlencode

import requests
from moviepy.editor import (
    VideoFileClip, AudioFileClip, ImageClip, TextClip,
    CompositeVideoClip, concatenate_videoclips, ColorClip
)
from moviepy.video.fx.all import fadein, fadeout

# API Keys
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
WAVESPEED_API_KEY = os.getenv("WAVESPEED_API_KEY")
KIE_AI_API_KEY = os.getenv("KIE_AI_API_KEY")
PEXELS_API_KEY = os.getenv("PEXELS_API_KEY")


def generate_ai_video_wavespeed(prompt, output_path, duration=5):
    """Generate video using WaveSpeed AI"""
    if not WAVESPEED_API_KEY:
        print("Error: WAVESPEED_API_KEY not set")
        return False
    
    url = "https://api.wavespeed.ai/v1/video/generate"
    
    headers = {
        "Authorization": f"Bearer {WAVESPEED_API_KEY}",
        "Content-Type": "application/json"
    }
    
    data = {
        "prompt": prompt,
        "duration": min(duration, 10),  # Max 10 seconds
        "resolution": "720p",
        "aspect_ratio": "16:9"
    }
    
    try:
        print(f"🎬 Generating video with WaveSpeed: {prompt[:50]}...")
        
        # Submit generation job
        response = requests.post(url, json=data, headers=headers, timeout=60)
        
        if response.status_code != 200:
            print(f"WaveSpeed Error: {response.status_code} - {response.text}")
            return False
        
        job = response.json()
        job_id = job.get("job_id")
        
        if not job_id:
            print("Error: No job ID returned")
            return False
        
        # Poll for completion
        print(f"   Job ID: {job_id}")
        print("   Waiting for generation (this may take 1-3 minutes)...")
        
        status_url = f"https://api.wavespeed.ai/v1/video/status/{job_id}"
        
        for attempt in range(60):  # Max 5 minutes
            time.sleep(5)
            status_resp = requests.get(status_url, headers=headers)
            status_data = status_resp.json()
            
            status = status_data.get("status")
            print(f"   Status: {status} ({attempt+1}/60)")
            
            if status == "completed":
                video_url = status_data.get("video_url")
                if video_url:
                    # Download video
                    r = requests.get(video_url, timeout=60)
                    with open(output_path, 'wb') as f:
                        f.write(r.content)
                    print(f"   ✅ Downloaded to: {output_path}")
                    return True
                break
            elif status == "failed":
                print(f"   ❌ Generation failed: {status_data.get('error')}")
                return False
        
        print("   ⏱️ Timeout waiting for video generation")
        return False
        
    except Exception as e:
        print(f"WaveSpeed Error: {e}")
        return False


def generate_ai_video_kie(script_segment, output_path, duration=5):
    """Generate video using Kie AI - automatically selects best model"""
    if not KIE_AI_API_KEY:
        print("Error: KIE_AI_API_KEY not set")
        return False
    
    url = "https://api.kie.ai/v1/video/generate"
    
    headers = {
        "Authorization": f"Bearer {KIE_AI_API_KEY}",
        "Content-Type": "application/json"
    }
    
    # Kie AI automatically picks the best model based on prompt
    data = {
        "text": script_segment.get("text", ""),
        "context": script_segment.get("broll_suggestion", ""),
        "duration": min(duration, 10),
        "resolution": "720p",
        "auto_select_model": True,  # Kie picks best model automatically
        "style_hints": {
            "mood": script_segment.get("mood", "neutral"),
            "pacing": script_segment.get("pacing", "medium")
        }
    }
    
    try:
        print(f"🎬 Kie AI generating (auto-model selection): {data['context'][:40]}...")
        
        response = requests.post(url, json=data, headers=headers, timeout=60)
        
        if response.status_code != 200:
            print(f"Kie AI Error: {response.status_code} - {response.text}")
            return False
        
        result = response.json()
        
        # Kie returns either direct URL or job ID
        if "video_url" in result:
            # Direct result
            r = requests.get(result["video_url"], timeout=60)
            with open(output_path, 'wb') as f:
                f.write(r.content)
            print(f"   ✅ Downloaded to: {output_path}")
            return True
        
        elif "job_id" in result:
            # Poll for result
            job_id = result["job_id"]
            print(f"   Job ID: {job_id}")
            print("   Kie AI optimizing model selection...")
            
            status_url = f"https://api.kie.ai/v1/video/status/{job_id}"
            
            for attempt in range(60):
                time.sleep(5)
                status_resp = requests.get(status_url, headers=headers)
                status_data = status_resp.json()
                
                status = status_data.get("status")
                model_used = status_data.get("model_used", "auto")
                
                if attempt % 5 == 0:
                    print(f"   Status: {status} | Model: {model_used}")
                
                if status == "completed":
                    video_url = status_data.get("video_url")
                    if video_url:
                        r = requests.get(video_url, timeout=60)
                        with open(output_path, 'wb') as f:
                            f.write(r.content)
                        print(f"   ✅ Kie used model: {model_used}")
                        print(f"   ✅ Downloaded to: {output_path}")
                        return True
                    break
                elif status == "failed":
                    print(f"   ❌ Failed: {status_data.get('error')}")
                    return False
            
            print("   ⏱️ Timeout")
            return False
        
        return False
        
    except Exception as e:
        print(f"Kie AI Error: {e}")
        return False


def download_stock_footage(query, duration, output_dir):
    """Download stock footage from Pexels (fallback)"""
    if not PEXELS_API_KEY:
        return []
    
    url = "https://api.pexels.com/videos/search"
    headers = {"Authorization": PEXELS_API_KEY}
    params = {
        "query": query,
        "per_page": 5,
        "orientation": "landscape",
        "min_duration": 10
    }
    
    try:
        response = requests.get(url, headers=headers, params=params)
        data = response.json()
        
        clips = []
        for video in data.get("videos", [])[:3]:
            video_files = [f for f in video["video_files"] if f["quality"] == "hd"]
            if video_files:
                video_url = video_files[0]["link"]
                filename = f"{query.replace(' ', '_')}_{video['id']}.mp4"
                filepath = os.path.join(output_dir, filename)
                
                r = requests.get(video_url, timeout=60)
                with open(filepath, 'wb') as f:
                    f.write(r.content)
                clips.append(filepath)
        
        return clips
    except Exception as e:
        print(f"Pexels Error: {e}")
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
    bg = ColorClip(size=(1280, 720), color=(20, 20, 20)).set_duration(duration)
    
    txt = TextClip(
        title,
        fontsize=80,
        color='yellow',
        font='DejaVu-Sans-Bold',
        stroke_color='black',
        stroke_width=3
    ).set_duration(duration).set_position('center')
    
    txt = fadein(txt, 0.5).set_start(0.2)
    txt = fadeout(txt, 0.5)
    
    return CompositeVideoClip([bg, txt])


def produce_video(script_path, voiceover_path, thumbnail_path, output_path, 
                  video_source="kie", ai_video=True):
    """Main video production function with AI video generation"""
    
    print("🎬 Starting video production with AI generation...")
    print(f"   Video Source: {'AI Generated (' + video_source + ')' if ai_video else 'Stock Footage'}")
    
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
    
    # Create output directory
    temp_dir = os.path.dirname(output_path)
    os.makedirs(temp_dir, exist_ok=True)
    video_segments_dir = os.path.join(temp_dir, "ai_videos")
    os.makedirs(video_segments_dir, exist_ok=True)
    
    # Build video segments
    clips = []
    
    # 1. Title card (3 seconds)
    print("🎨 Creating title card...")
    title = script_data.get("title", "Video Title")
    title_clip = create_title_card(title, 3)
    clips.append(title_clip)
    
    # 2. Main content segments
    print("🎞️  Creating content segments with AI video...")
    segments = script_data.get("segments", [])
    
    if not segments:
        segments = [{"timestamp": "0:00", "text": "Content", "broll_suggestion": "abstract background"}]
    
    # Calculate segment durations
    content_duration = total_duration - 3 - 5  # minus title and outro
    segment_duration = content_duration / max(len(segments), 1)
    
    for i, segment in enumerate(segments):
        text = segment.get("text", "")[:150]
        broll_query = segment.get("broll_suggestion", "cinematic scene")
        
        print(f"\n   Segment {i+1}/{len(segments)}")
        print(f"   Visual: {broll_query[:50]}...")
        
        segment_file = os.path.join(video_segments_dir, f"segment_{i:03d}.mp4")
        
        # Try AI video generation first
        video_generated = False
        
        if ai_video:
            if video_source == "kie" and KIE_AI_API_KEY:
                video_generated = generate_ai_video_kie(
                    segment, segment_file, duration=segment_duration
                )
            elif video_source == "wavespeed" and WAVESPEED_API_KEY:
                prompt = f"{broll_query}. Cinematic, professional quality, 16:9 aspect ratio."
                video_generated = generate_ai_video_waveprompt(prompt, segment_file, 
                                                               duration=segment_duration)
        
        # Fallback to stock footage
        if not video_generated:
            print("   Falling back to stock footage...")
            stock_clips = download_stock_footage(broll_query, segment_duration, video_segments_dir)
            if stock_clips:
                segment_file = stock_clips[0]
                video_generated = True
            else:
                # Create animated background
                print("   Creating animated background...")
                color = random.choice([(30, 30, 50), (50, 30, 30), (30, 50, 30)])
                bg = ColorClip(size=(1280, 720), color=color).set_duration(segment_duration)
                bg.write_videofile(segment_file, fps=30, codec='libx264', audio=False)
                video_generated = True
        
        # Load and process video segment
        if video_generated and os.path.exists(segment_file):
            try:
                clip = VideoFileClip(segment_file)
                # Trim or extend to match segment duration
                if clip.duration > segment_duration:
                    clip = clip.subclip(0, segment_duration)
                elif clip.duration < segment_duration:
                    # Loop if too short
                    n_loops = int(segment_duration / clip.duration) + 1
                    clip = concatenate_videoclips([clip] * n_loops).subclip(0, segment_duration)
                
                clip = clip.resize((1280, 720))
                
                # Add text overlay
                if len(text) > 20:
                    words = text.split()[:8]
                    short_text = " ".join(words) + "..."
                    txt_clip = create_text_overlay(short_text, segment_duration)
                    clip = CompositeVideoClip([clip, txt_clip.set_position(('center', 600))])
                
                clips.append(clip)
                
            except Exception as e:
                print(f"   Error processing segment: {e}")
                # Fallback color clip
                color = random.choice([(30, 30, 50), (50, 30, 30), (30, 50, 30)])
                clip = ColorClip(size=(1280, 720), color=color).set_duration(segment_duration)
                clips.append(clip)
    
    # 3. Outro card (5 seconds)
    print("\n🏁 Creating outro...")
    outro_bg = ColorClip(size=(1280, 720), color=(10, 10, 10)).set_duration(5)
    outro_text = TextClip(
        "Subscribe for More!\n👉 Like · Subscribe · Share",
        fontsize=50,
        color='white',
        font='DejaVu-Sans-Bold'
    ).set_duration(5).set_position('center')
    outro = CompositeVideoClip([outro_bg, outro_text])
    clips.append(outro)
    
    # Concatenate all clips with MoviePy
    print("\n✂️  Stitching video with MoviePy...")
    final_video = concatenate_videoclips(clips, method="compose")
    
    # Add voiceover
    print("🔊 Syncing audio...")
    video_duration = final_video.duration
    
    if voiceover.duration < video_duration:
        from moviepy.audio.AudioClip import AudioArrayClip
        import numpy as np
        silence_duration = video_duration - voiceover.duration
        silence = AudioArrayClip(np.zeros((int(silence_duration * 44100), 2)), fps=44100)
        from moviepy.audio.AudioClip import concatenate_audioclips as concat_audio
        voiceover = concat_audio([voiceover, silence])
    
    final_video = final_video.set_audio(voiceover)
    
    # Export
    print(f"💾 Exporting final video: {output_path}")
    final_video.write_videofile(
        output_path,
        fps=30,
        codec='libx264',
        audio_codec='aac',
        temp_audiofile=os.path.join(temp_dir, 'temp-audio.m4a'),
        remove_temp=True,
        threads=4,
        preset='medium'
    )
    
    # Cleanup
    final_video.close()
    voiceover.close()
    
    print(f"\n✅ Video complete: {output_path}")
    return True


def main():
    parser = argparse.ArgumentParser(description="Produce YouTube video with AI video generation")
    parser.add_argument("--script", required=True, help="Script file path")
    parser.add_argument("--voiceover", required=True, help="Voiceover audio path")
    parser.add_argument("--thumbnail", help="Thumbnail image path")
    parser.add_argument("--video-source", default="kie", choices=["kie", "wavespeed", "pexels", "none"],
                       help="AI video generation source")
    parser.add_argument("--no-ai", action="store_true", help="Disable AI video, use stock only")
    parser.add_argument("--output", default="final_video.mp4", help="Output video path")
    args = parser.parse_args()
    
    print("🎬 YouTube Video Producer with AI Generation")
    print("=" * 50)
    
    produce_video(
        args.script,
        args.voiceover,
        args.thumbnail,
        args.output,
        args.video_source,
        ai_video=not args.no_ai
    )


if __name__ == "__main__":
    main()
