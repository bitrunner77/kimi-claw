#!/usr/bin/env python3
"""
Generate voiceover using Fish Audio or ElevenLabs text-to-speech
"""

import argparse
import os
import re
import time

import requests

# API Keys
ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")
FISH_AUDIO_API_KEY = os.getenv("FISH_AUDIO_API_KEY")

# Voice configurations
ELEVENLABS_VOICES = {
    "josh": {"id": "TxGEqnHWrfWFTfGW9XjX", "desc": "Deep male, documentary style"},
    "adam": {"id": "pNInz6obpgDQGcFmaJgB", "desc": "Professional male narrator"},
    "antoni": {"id": "ErXwobaYiN019PkySvjV", "desc": "Warm male voice"},
    "sam": {"id": "yoZ06aMxZJJ28mfd3POQ", "desc": "Young male, energetic"},
    "bella": {"id": "EXAVITQu4vr4xnSDxMaL", "desc": "Clear female narrator"},
    "rachel": {"id": "21m00Tcm4TlvDq8ikWAM", "desc": "Professional female"},
    "elli": {"id": "MF3mGyEYCl7XYWbV9V6O", "desc": "Warm female, storytelling"}
}

# Fish Audio voice IDs (you can customize these)
FISH_VOICES = {
    "adam": {"id": "82d8b808c00b464eb844d5b9ad5e4e4c", "desc": "Professional male narrator"},
    "sarah": {"id": "e00c19fb99f14d67b45074942ea4782c", "desc": "Clear female narrator"},
    "michael": {"id": "b7d95c4c9a0f4a6b9f3f2e8c4d6a1b9f", "desc": "Deep documentary voice"},
    "emma": {"id": "a3f5d8c9e2b1f4a7c8d9e0f1a2b3c4d5", "desc": "Warm storytelling voice"}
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


def generate_elevenlabs(text, voice_id, output_path):
    """Generate voiceover using ElevenLabs"""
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
        print("🔊 Generating with ElevenLabs...")
        response = requests.post(url, json=data, headers=headers, timeout=120)
        
        if response.status_code == 200:
            with open(output_path, "wb") as f:
                f.write(response.content)
            return True
        else:
            print(f"ElevenLabs Error: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        print(f"ElevenLabs Error: {e}")
        return False


def generate_fish_audio(text, voice_id, output_path):
    """Generate voiceover using Fish Audio"""
    url = "https://api.fish.audio/v1/tts"
    
    headers = {
        "Authorization": f"Bearer {FISH_AUDIO_API_KEY}",
        "Content-Type": "application/json"
    }
    
    data = {
        "text": text,
        "reference_id": voice_id,
        "format": "mp3",
        "mp3_bitrate": 128,
        "normalize": True
    }
    
    try:
        print("🔊 Generating with Fish Audio...")
        response = requests.post(url, json=data, headers=headers, timeout=300)
        
        if response.status_code == 200:
            with open(output_path, "wb") as f:
                f.write(response.content)
            return True
        else:
            print(f"Fish Audio Error: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        print(f"Fish Audio Error: {e}")
        return False


def generate_voiceover(text, voice, output_path, provider="auto"):
    """Generate voiceover with automatic provider selection"""
    
    # Determine provider
    if provider == "auto":
        if FISH_AUDIO_API_KEY:
            provider = "fish"
        elif ELEVENLABS_API_KEY:
            provider = "elevenlabs"
        else:
            print("Error: No TTS API key set (FISH_AUDIO_API_KEY or ELEVENLABS_API_KEY)")
            return False
    
    # Generate based on provider
    if provider == "fish":
        if not FISH_AUDIO_API_KEY:
            print("Error: FISH_AUDIO_API_KEY not set")
            return False
        voice_config = FISH_VOICES.get(voice, FISH_VOICES["adam"])
        return generate_fish_audio(text, voice_config["id"], output_path)
    
    elif provider == "elevenlabs":
        if not ELEVENLABS_API_KEY:
            print("Error: ELEVENLABS_API_KEY not set")
            return False
        voice_config = ELEVENLABS_VOICES.get(voice, ELEVENLABS_VOICES["josh"])
        return generate_elevenlabs(text, voice_config["id"], output_path)
    
    else:
        print(f"Error: Unknown provider '{provider}'")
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


def list_voices():
    """List available voices"""
    print("\n🎙️  ElevenLabs Voices:")
    for name, config in ELEVENLABS_VOICES.items():
        print(f"   {name:10} - {config['desc']}")
    
    print("\n🎙️  Fish Audio Voices:")
    for name, config in FISH_VOICES.items():
        print(f"   {name:10} - {config['desc']}")
    print()


def main():
    parser = argparse.ArgumentParser(description="Generate voiceover with ElevenLabs or Fish Audio")
    parser.add_argument("--script", required=True, help="Path to script file")
    parser.add_argument("--voice", default="adam", 
                       help="Voice to use")
    parser.add_argument("--provider", default="auto", choices=["auto", "elevenlabs", "fish"],
                       help="TTS provider (auto picks Fish if available)")
    parser.add_argument("--output", default="voiceover.mp3", help="Output file")
    parser.add_argument("--list-voices", action="store_true", help="List available voices")
    args = parser.parse_args()
    
    if args.list_voices:
        list_voices()
        return
    
    # Read script
    try:
        with open(args.script, 'r') as f:
            script_text = f.read()
    except FileNotFoundError:
        print(f"Error: Script file not found: {args.script}")
        return
    
    print(f"🎙️  Generating voiceover")
    print(f"   Provider: {args.provider}")
    print(f"   Voice: {args.voice}")
    
    # Clean script
    cleaned = clean_script(script_text)
    word_count = len(cleaned.split())
    print(f"   Word count: {word_count}")
    
    # Generate voiceover
    if generate_voiceover(cleaned, args.voice, args.output, args.provider):
        duration = get_audio_duration(args.output)
        if duration:
            print(f"✅ Voiceover saved: {args.output}")
            print(f"   Duration: {duration:.1f} seconds ({duration/60:.1f} minutes)")
    else:
        print("\n❌ Failed to generate voiceover")
        print("   Check your API keys and quotas")


if __name__ == "__main__":
    main()
