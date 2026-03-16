#!/usr/bin/env python3
"""
Generate voiceover using ElevenLabs text-to-speech
"""

import argparse
import os
import re

import requests

ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")

VOICES = {
    "josh": {"id": "TxGEqnHWrfWFTfGW9XjX", "desc": "Deep male, documentary style"},
    "adam": {"id": "pNInz6obpgDQGcFmaJgB", "desc": "Professional male narrator"},
    "antoni": {"id": "ErXwobaYiN019PkySvjV", "desc": "Warm male voice"},
    "sam": {"id": "yoZ06aMxZJJ28mfd3POQ", "desc": "Young male, energetic"},
    "bella": {"id": "EXAVITQu4vr4xnSDxMaL", "desc": "Clear female narrator"},
    "rachel": {"id": "21m00Tcm4TlvDq8ikWAM", "desc": "Professional female"},
    "elli": {"id": "MF3mGyEYCl7XYWbV9V6O", "desc": "Warm female, storytelling"}
}


def clean_script(text):
    """Clean script text for TTS"""
    # Remove stage directions, timestamps, etc.
    text = re.sub(r'\[.*?\]', '', text)
    text = re.sub(r'\{.*?\}', '', text)
    text = re.sub(r'\d+:\d+', '', text)
    text = re.sub(r'[🎬📖📝🎯]', '', text)
    text = re.sub(r'HOOK|INTRO|MAIN CONTENT|OUTRO', '', text, flags=re.IGNORECASE)
    text = re.sub(r'-{3,}', '', text)
    text = re.sub(r'={3,}', '', text)
    
    # Clean up whitespace
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    return ' '.join(lines)


def generate_voiceover(text, voice_id, output_path):
    """Generate voiceover using ElevenLabs"""
    if not ELEVENLABS_API_KEY:
        print("Error: ELEVENLABS_API_KEY not set")
        return False
    
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
    
    headers = {
        "Accept": "audio/mpeg",
        "Content-Type": "application/json",
        "xi-api-key": ELEVENLABS_API_KEY
    }
    
    data = {
        "text": text,
        "model_id": "eleven_monolingual_v1",
        "voice_settings": {
            "stability": 0.5,
            "similarity_boost": 0.5,
            "style": 0.0,
            "use_speaker_boost": True
        }
    }
    
    try:
        print("🔊 Generating voiceover...")
        response = requests.post(url, json=data, headers=headers)
        
        if response.status_code == 200:
            with open(output_path, "wb") as f:
                f.write(response.content)
            print(f"✅ Voiceover saved: {output_path}")
            return True
        else:
            print(f"Error: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        print(f"Error generating voiceover: {e}")
        return False


def get_audio_duration(file_path):
    """Get duration of audio file"""
    try:
        from moviepy.editor import AudioFileClip
        audio = AudioFileClip(file_path)
        duration = audio.duration
        audio.close()
        return duration
    except:
        return None


def main():
    parser = argparse.ArgumentParser(description="Generate voiceover with ElevenLabs")
    parser.add_argument("--script", required=True, help="Path to script file")
    parser.add_argument("--voice", default="josh", choices=list(VOICES.keys()),
                       help="Voice to use")
    parser.add_argument("--output", default="voiceover.mp3", help="Output file")
    args = parser.parse_args()
    
    # Read script
    try:
        with open(args.script, 'r') as f:
            script_text = f.read()
    except FileNotFoundError:
        print(f"Error: Script file not found: {args.script}")
        return
    
    print(f"🎙️  Generating voiceover")
    print(f"   Voice: {args.voice} - {VOICES[args.voice]['desc']}")
    
    # Clean script
    cleaned = clean_script(script_text)
    word_count = len(cleaned.split())
    print(f"   Word count: {word_count}")
    
    # Generate voiceover
    voice_id = VOICES[args.voice]["id"]
    if generate_voiceover(cleaned, voice_id, args.output):
        duration = get_audio_duration(args.output)
        if duration:
            print(f"   Duration: {duration:.1f} seconds ({duration/60:.1f} minutes)")
    else:
        print("\n❌ Failed to generate voiceover")
        print("   Check your ElevenLabs API key and quota")


if __name__ == "__main__":
    main()
