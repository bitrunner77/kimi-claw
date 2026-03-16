#!/usr/bin/env python3
"""
Generate YouTube video scripts optimized for retention
"""

import argparse
import json
import os
import re

import requests

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

VIDEO_STYLES = {
    "documentary": {
        "tone": "professional, authoritative",
        "structure": "hook -> context -> deep dive -> conclusion",
        "pacing": "measured, informative"
    },
    "listicle": {
        "tone": "energetic, enthusiastic",
        "structure": "hook -> countdown -> quick takes -> recap",
        "pacing": "fast, punchy"
    },
    "storytelling": {
        "tone": "narrative, emotional",
        "structure": "hook -> setup -> conflict -> resolution",
        "pacing": "varied, dramatic"
    },
    "commentary": {
        "tone": "opinionated, conversational",
        "structure": "hook -> opinion -> evidence -> counterpoint -> conclusion",
        "pacing": "conversational"
    },
    "tutorial": {
        "tone": "clear, instructional",
        "structure": "hook -> overview -> steps -> common mistakes -> recap",
        "pacing": "steady, clear"
    }
}


def generate_script(topic, style, duration, tone):
    """Generate video script using OpenAI"""
    if not OPENAI_API_KEY:
        print("Error: OPENAI_API_KEY not set")
        return None
    
    style_config = VIDEO_STYLES.get(style, VIDEO_STYLES["documentary"])
    word_count = duration * 150  # ~150 words per minute
    
    prompt = f"""Create a YouTube video script about: "{topic}"

STYLE REQUIREMENTS:
- Style: {style}
- Tone: {tone}
- Target Duration: {duration} minutes (~{word_count} words)
- Structure: {style_config['structure']}
- Pacing: {style_config['pacing']}

SCRIPT REQUIREMENTS:
1. HOOK (0:00-0:30): Start with a curiosity gap, bold claim, or question
2. INTRO (0:30-1:00): Preview what viewer will learn and why it matters
3. MAIN CONTENT: Deliver value with specific examples, stories, data
4. PATTERN INTERRUPTS: Every 30-45 seconds, change pace or add surprise
5. RECAP (last 60s): Key takeaways summarized
6. CTA: Subscribe + watch next + comment question

RETENTION OPTIMIZATION:
- Use "But here's what they don't tell you..." moments
- Include open loops that close later
- Use specific numbers and timeframes
- Add "Wait for it..." style suspense

SEGMENTATION:
Break script into segments with timestamps for B-roll placement.

Format as JSON:
{{
  "title": "SEO-optimized title",
  "hook": "first 30 seconds",
  "intro": "intro section",
  "segments": [
    {{"timestamp": "1:00", "text": "segment content", "broll_suggestion": "what visuals to show"}}
  ],
  "outro": "closing + CTA",
  "total_words": number,
  "estimated_duration": "X minutes",
  "suggested_tags": ["tag1", "tag2", ...]
}}"""
    
    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": "gpt-4o",
        "messages": [{"role": "user", "content": prompt}],
        "response_format": {"type": "json_object"}
    }
    
    try:
        response = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers=headers,
            json=data
        )
        result = response.json()
        content = result["choices"][0]["message"]["content"]
        return json.loads(content)
    except Exception as e:
        print(f"Error generating script: {e}")
        return None


def format_script_text(script_data):
    """Format script for reading"""
    lines = []
    lines.append("=" * 80)
    lines.append(f"TITLE: {script_data.get('title', 'Untitled')}")
    lines.append("=" * 80)
    lines.append("")
    
    lines.append("🎬 HOOK (0:00-0:30)")
    lines.append("-" * 40)
    lines.append(script_data.get('hook', ''))
    lines.append("")
    
    lines.append("📖 INTRO (0:30-1:00)")
    lines.append("-" * 40)
    lines.append(script_data.get('intro', ''))
    lines.append("")
    
    lines.append("📝 MAIN CONTENT")
    lines.append("-" * 40)
    for segment in script_data.get('segments', []):
        ts = segment.get('timestamp', '')
        text = segment.get('text', '')
        broll = segment.get('broll_suggestion', '')
        lines.append(f"\n[{ts}]")
        lines.append(text)
        if broll:
            lines.append(f"[B-ROLL: {broll}]")
    lines.append("")
    
    lines.append("🎯 OUTRO")
    lines.append("-" * 40)
    lines.append(script_data.get('outro', ''))
    lines.append("")
    
    lines.append("=" * 80)
    lines.append(f"Total Words: {script_data.get('total_words', 0)}")
    lines.append(f"Estimated Duration: {script_data.get('estimated_duration', 'N/A')}")
    lines.append("=" * 80)
    
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Generate YouTube video scripts")
    parser.add_argument("--topic", required=True, help="Video topic")
    parser.add_argument("--style", default="documentary", 
                       choices=list(VIDEO_STYLES.keys()),
                       help="Video style")
    parser.add_argument("--tone", default="professional",
                       help="Tone of voice")
    parser.add_argument("--duration", type=int, default=8,
                       help="Target duration in minutes")
    parser.add_argument("--output", default="script.txt", help="Output file")
    args = parser.parse_args()
    
    print(f"📝 Generating script for: {args.topic}")
    print(f"   Style: {args.style} | Duration: {args.duration} min | Tone: {args.tone}")
    
    script = generate_script(args.topic, args.style, args.duration, args.tone)
    
    if script:
        # Save as formatted text
        formatted = format_script_text(script)
        with open(args.output, 'w') as f:
            f.write(formatted)
        
        # Save as JSON for processing
        json_path = args.output.replace('.txt', '_data.json')
        with open(json_path, 'w') as f:
            json.dump(script, f, indent=2)
        
        print(f"\n✅ Script saved to: {args.output}")
        print(f"📊 Data saved to: {json_path}")
        print(f"\n🎬 Suggested Title: {script.get('title')}")
        print(f"🏷️  Tags: {', '.join(script.get('suggested_tags', [])[:5])}")
    else:
        print("\n❌ Failed to generate script")


if __name__ == "__main__":
    main()
