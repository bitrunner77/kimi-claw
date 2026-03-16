#!/usr/bin/env python3
"""
Full pipeline: Research -> Script -> Thumbnail -> Voiceover -> Video -> Upload
"""

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))


def run_command(cmd, description):
    """Run a command and report status"""
    print(f"\n{'='*60}")
    print(f"🔹 {description}")
    print(f"{'='*60}")
    
    result = subprocess.run(cmd, shell=True, capture_output=False)
    if result.returncode != 0:
        print(f"❌ Failed: {description}")
        return False
    print(f"✅ Completed: {description}")
    return True


def full_pipeline(niche, topic=None, upload=False, style="documentary"):
    """Run complete YouTube automation pipeline"""
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    project_dir = f"video_{timestamp}"
    os.makedirs(project_dir, exist_ok=True)
    
    print("🎬 YouTube Faceless Channel Automation")
    print(f"   Project: {project_dir}")
    print(f"   Niche: {niche}")
    print(f"   Style: {style}")
    print("=" * 60)
    
    # Step 1: Research
    if not topic:
        research_file = os.path.join(project_dir, "research.json")
        cmd = f"python3 {SCRIPT_DIR}/research.py --niche='{niche}' --output={research_file}"
        if not run_command(cmd, "Researching trending topics"):
            return False
        
        # Extract top topic from research
        try:
            with open(research_file, 'r') as f:
                research = json.load(f)
                if research.get('suggested_ideas'):
                    topic = research['suggested_ideas'][0]
                elif research.get('trending_topics'):
                    topic = research['trending_topics'][0]['title']
                else:
                    topic = f"Top {niche.title()} Trends 2026"
        except:
            topic = f"Top {niche.title()} Trends 2026"
    
    print(f"\n🎯 Selected Topic: {topic}")
    
    # Step 2: Generate Script
    script_file = os.path.join(project_dir, "script.txt")
    cmd = f"python3 {SCRIPT_DIR}/generate_script.py --topic='{topic}' --style={style} --output={script_file}"
    if not run_command(cmd, "Generating video script"):
        return False
    
    # Step 3: Create Thumbnail
    thumbnail_file = os.path.join(project_dir, "thumbnail.png")
    cmd = f"python3 {SCRIPT_DIR}/create_thumbnail.py --title='{topic}' --output={thumbnail_file}"
    if not run_command(cmd, "Creating thumbnail"):
        print("   Continuing without thumbnail...")
    
    # Step 4: Generate Voiceover
    voiceover_file = os.path.join(project_dir, "voiceover.mp3")
    cmd = f"python3 {SCRIPT_DIR}/voiceover.py --script={script_file} --output={voiceover_file}"
    if not run_command(cmd, "Generating voiceover"):
        print("   Continuing without voiceover...")
        voiceover_file = None
    
    # Step 5: Produce Video
    video_file = os.path.join(project_dir, "final_video.mp4")
    if voiceover_file and os.path.exists(voiceover_file):
        cmd = f"python3 {SCRIPT_DIR}/produce_video.py --script={script_file} --voiceover={voiceover_file} --output={video_file}"
        if not run_command(cmd, "Producing final video"):
            return False
    else:
        print("\n⚠️  Skipping video production (no voiceover)")
        video_file = None
    
    # Step 6: Upload (if requested)
    if upload and video_file and os.path.exists(video_file):
        print(f"\n{'='*60}")
        print("🔹 Uploading to YouTube")
        print(f"{'='*60}")
        print("   Upload functionality not yet implemented")
        print("   Video ready for manual upload:", video_file)
    
    # Summary
    print(f"\n{'='*60}")
    print("🎉 Pipeline Complete!")
    print(f"{'='*60}")
    print(f"\n📁 Project Directory: {project_dir}")
    print(f"📝 Script: {script_file}")
    print(f"🎨 Thumbnail: {thumbnail_file}")
    if voiceover_file:
        print(f"🔊 Voiceover: {voiceover_file}")
    if video_file:
        print(f"🎬 Final Video: {video_file}")
    
    # Save metadata
    metadata = {
        "topic": topic,
        "niche": niche,
        "style": style,
        "created_at": datetime.now().isoformat(),
        "files": {
            "script": script_file,
            "thumbnail": thumbnail_file,
            "voiceover": voiceover_file,
            "video": video_file
        }
    }
    
    with open(os.path.join(project_dir, "metadata.json"), 'w') as f:
        json.dump(metadata, f, indent=2)
    
    return True


def main():
    parser = argparse.ArgumentParser(description="Full YouTube automation pipeline")
    parser.add_argument("--niche", required=True, help="Content niche (e.g., finance, tech)")
    parser.add_argument("--topic", help="Specific topic (auto-generated if not provided)")
    parser.add_argument("--style", default="documentary",
                       choices=["documentary", "listicle", "storytelling", "commentary", "tutorial"],
                       help="Video style")
    parser.add_argument("--upload", action="store_true", help="Auto-upload to YouTube")
    args = parser.parse_args()
    
    success = full_pipeline(args.niche, args.topic, args.upload, args.style)
    
    if success:
        print("\n✅ All done! Review the output and upload when ready.")
        sys.exit(0)
    else:
        print("\n❌ Pipeline failed. Check errors above.")
        sys.exit(1)


if __name__ == "__main__":
    main()
