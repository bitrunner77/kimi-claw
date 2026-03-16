---
name: youtube-faceless-automation
description: Automated YouTube faceless channel management - research trending niches, generate video scripts, create AI thumbnails, produce voiceovers, and stitch videos together. Complete pipeline from topic research to published video.
metadata:
  openclaw:
    emoji: 🎬
    requires:
      bins: ["python3", "ffmpeg", "yt-dlp"]
    install:
      - id: apt
        kind: apt
        package: ffmpeg
        bins: [ffmpeg]
        label: Install FFmpeg for video processing
      - id: pip
        kind: pip
        package: yt-dlp
        bins: [yt-dlp]
        label: Install yt-dlp for YouTube research
      - id: pip
        kind: pip
        package: "requests pillow moviepy openai numpy"
        label: Install Python dependencies for YouTube automation
---

# YouTube Faceless Channel Automation

Complete pipeline for running automated faceless YouTube channels. From niche research to published video.

## Overview

This skill automates the entire YouTube content creation process:

1. **Research** — Find trending topics, analyze competitors, identify viral potential
2. **Script Generation** — AI-generated scripts optimized for retention
3. **Thumbnail Creation** — AI-generated clickbait thumbnails
4. **Voiceover** — Text-to-speech narration
5. **Video Production** — Stitch B-roll, animations, text overlays
6. **Upload** — Metadata optimization, scheduling, publishing

## Prerequisites

### API Keys Required

| Service | Key Name | Purpose | Get From |
|---------|----------|---------|----------|
| **YouTube Data API** | `YOUTUBE_API_KEY` | Search trends, upload videos | Google Cloud Console |
| **OpenAI** | `OPENAI_API_KEY` | Script generation, image prompts | OpenAI Dashboard |
| **Fish Audio** | `FISH_AUDIO_API_KEY` | Voiceover (preferred) | fish.audio |
| **ElevenLabs** | `ELEVENLABS_API_KEY` | Voiceover (alternative) | ElevenLabs |
| **Kie AI** | `KIE_AI_API_KEY` | AI video generation with auto model selection | kie.ai |
| **WaveSpeed** | `WAVESPEED_API_KEY` | AI video generation | wavespeed.ai |
| **Pexels** | `PEXELS_API_KEY` | Stock footage fallback | Pexels API |

Set in environment:
```bash
export YOUTUBE_API_KEY="your_key"
export OPENAI_API_KEY="your_key"
export FISH_AUDIO_API_KEY="your_key"      # Preferred for voice
export KIE_AI_API_KEY="your_key"          # Preferred for video
export WAVESPEED_API_KEY="your_key"       # Alternative for video
export ELEVENLABS_API_KEY="your_key"      # Alternative for voice
export PEXELS_API_KEY="your_key"          # Fallback stock footage
```

### System Dependencies

```bash
# FFmpeg (video processing)
sudo apt-get install ffmpeg

# Python dependencies
pip3 install yt-dlp moviepy pillow requests openai elevenlabs google-api-python-client
```

## Workflow Commands

### 1. Research Trending Topics

```bash
# Find trending topics in a niche
python3 ~/.openclaw/workspace/skills/youtube-faceless-automation/scripts/research.py --niche="finance" --limit=10

# Analyze competitor channels
python3 ~/.openclaw/workspace/skills/youtube-faceless-automation/scripts/analyze_competitor.py --channel="@ChannelName"

# Get trending searches
python3 ~/.openclaw/workspace/skills/youtube-faceless-automation/scripts/trends.py --region=US --category=24
```

### 2. Generate Video Script

```bash
# Generate script from topic
python3 ~/.openclaw/workspace/skills/youtube-faceless-automation/scripts/generate_script.py \
  --topic="5 Passive Income Ideas for 2026" \
  --style="faceless-documentary" \
  --duration=8 \
  --output=./video_001/script.txt
```

### 3. Create Thumbnail

```bash
# Generate AI thumbnail
python3 ~/.openclaw/workspace/skills/youtube-faceless-automation/scripts/create_thumbnail.py \
  --title="5 Passive Income Ideas" \
  --style="high-contrast-text" \
  --output=./video_001/thumbnail.png
```

### 4. Generate Voiceover

```bash
# Fish Audio (preferred - higher quality, lower cost)
python3 ~/.openclaw/workspace/skills/youtube-faceless-automation/scripts/voiceover.py \
  --script=./video_001/script.txt \
  --voice="adam" \
  --provider=fish \
  --output=./video_001/voiceover.mp3

# ElevenLabs (alternative)
python3 ~/.openclaw/workspace/skills/youtube-faceless-automation/scripts/voiceover.py \
  --script=./video_001/script.txt \
  --voice="josh" \
  --provider=elevenlabs \
  --output=./video_001/voiceover.mp3

# List available voices
python3 scripts/voiceover.py --list-voices
```

### 5. Produce Video

```bash
# Kie AI - Auto model selection (recommended)
python3 ~/.openclaw/workspace/skills/youtube-faceless-automation/scripts/produce_video.py \
  --script=./video_001/script.txt \
  --voiceover=./video_001/voiceover.mp3 \
  --thumbnail=./video_001/thumbnail.png \
  --video-source=kie \
  --output=./video_001/final_video.mp4

# WaveSpeed AI (alternative)
python3 ~/.openclaw/workspace/skills/youtube-faceless-automation/scripts/produce_video.py \
  --script=./video_001/script.txt \
  --voiceover=./video_001/voiceover.mp3 \
  --thumbnail=./video_001/thumbnail.png \
  --video-source=wavespeed \
  --output=./video_001/final_video.mp4

# Stock footage only (no AI generation)
python3 ~/.openclaw/workspace/skills/youtube-faceless-automation/scripts/produce_video.py \
  --script=./video_001/script.txt \
  --voiceover=./video_001/voiceover.mp3 \
  --video-source=pexels \
  --no-ai \
  --output=./video_001/final_video.mp4
```

### 6. Full Pipeline (One Command)

```bash
# Run complete pipeline
python3 ~/.openclaw/workspace/skills/youtube-faceless-automation/scripts/full_pipeline.py \
  --niche="technology" \
  --topic="AI Tools That Will Replace Jobs" \
  --upload=false
```

## AI Video Generation

### Kie AI (Recommended)

Kie AI automatically selects the best video generation model based on your prompt:

- **Auto model selection** — Picks optimal model for each scene
- **Style hints** — Pass mood/pacing for better results
- **Context-aware** — Uses script content for relevant visuals

```python
# Kie AI picks from available models:
# - Kling AI for cinematic scenes
# - Luma Dream Machine for dynamic motion
# - Runway Gen-3 for realistic footage
# - Pika Labs for stylized content
```

### WaveSpeed AI

WaveSpeed offers fast, consistent video generation:

- **Quick generation** — ~1-2 minutes per clip
- **720p output** — Good quality for YouTube
- **Simple prompting** — Describe the scene, get video

### Video Generation Tips

1. **Specific prompts work better**: "Businessman looking at stock charts on multiple monitors" vs "finance scene"
2. **Scene duration**: AI videos are 5-10 seconds; we stitch multiple for longer content
3. **Fallback**: If AI fails, automatically falls back to stock footage or animated backgrounds
4. **MoviePy stitching**: All clips assembled with smooth transitions and text overlays

## Voiceover Options

### Fish Audio (Preferred)

| Voice | Style |
|-------|-------|
| `adam` | Professional male narrator |
| `sarah` | Clear female narrator |
| `michael` | Deep documentary voice |
| `emma` | Warm storytelling voice |

**Advantages**: Higher quality, lower cost, more natural cadence

### ElevenLabs (Alternative)

| Voice | Style |
|-------|-------|
| `josh` | Deep male, documentary |
| `adam` | Professional male |
| `bella` | Clear female |
| `rachel` | Professional female |

## Directory Structure

```
video_projects/
├── video_001/
│   ├── script.txt           # Generated script
│   ├── script_segments.json # Timed segments for B-roll
│   ├── voiceover.mp3        # Generated narration
│   ├── thumbnail.png        # AI-generated thumbnail
│   ├── broll/               # Downloaded stock footage
│   ├── final_video.mp4      # Produced video
│   └── metadata.json        # Title, description, tags
├── video_002/
└── templates/
    ├── intro.mp4            # Channel intro template
    ├── outro.mp4            # Channel outro template
    └── watermark.png        # Channel watermark
```

## Video Styles

### Available Styles

| Style | Description | Best For |
|-------|-------------|----------|
| `documentary` | Serious, informative tone | Educational, history |
| `listicle` | Fast-paced, energetic | Top 10, rankings |
| `storytelling` | Narrative, emotional | Stories, cases |
| `commentary` | Opinionated, conversational | Reviews, reactions |
| `tutorial` | Step-by-step instructions | How-to, guides |

### Style Parameters

```bash
--style="documentary"
--tone="professional"        # professional, casual, dramatic, humorous
--pace="medium"              # slow, medium, fast
--music-mood="inspirational" # upbeat, dramatic, calm, suspenseful
```

## Niche Ideas

### High CPM Niches
- Finance & Investing
- Technology & AI
- Health & Fitness
- Business & Entrepreneurship
- Real Estate

### Trending Formats
- "I Tried X for 30 Days"
- "Top 10 X You Need to Know"
- "The Dark Side of X"
- "X vs Y: Which is Better?"
- "How X Made $Y in Z Days"

## Content Guidelines

### Script Structure (8-10 minute videos)

```
0:00-0:30   Hook (curiosity gap, bold claim)
0:30-1:00   Intro (what you'll learn, why it matters)
1:00-7:00   Main content (3-5 points, stories, examples)
7:00-8:00   Recap & key takeaways
8:00-8:30   CTA (subscribe, comment, watch next)
```

### Thumbnail Best Practices

- **Faces**: Expressive, looking at camera, high contrast
- **Text**: 3-5 words max, bold font, readable at small size
- **Colors**: High saturation, complementary colors
- **Arrows/Circles**: Highlight important elements
- **Curiosity Gap**: Create questions, not answers

## Automation Schedule

### Recommended Workflow

```bash
# Daily: Research and plan
0 9 * * * python3 scripts/research.py --niche=finance

# 3x Weekly: Produce videos
0 14 * * 1,3,5 python3 scripts/full_pipeline.py --auto-upload=true

# Weekly: Analytics review
0 10 * * 0 python3 scripts/analytics.py --report
```

## Troubleshooting

### Video too long/short
Adjust script word count: ~150 words = 1 minute

### Voiceover sounds robotic
- Fish Audio: Try different reference voices
- ElevenLabs: Adjust stability settings in script

### AI video generation fails
- Check API key credits
- Kie AI automatically retries with different models
- Falls back to stock footage if AI unavailable
- Generation takes 1-3 minutes per segment

### Video segments don't match script
- Review `script_data.json` for B-roll suggestions
- Adjust prompts in script segments for better alignment
- Use `--no-ai` flag to use stock footage only

### Upload fails
Check YouTube API quota limits (10,000 units/day)

## Safety & Compliance

- Follow YouTube Community Guidelines
- Disclose AI-generated content if required
- Respect copyright for music and footage
- Monitor comments for community strikes
- Keep backup of all project files

## Cost Estimate

| Service | Cost per Video | Free Tier |
|---------|----------------|-----------|
| OpenAI (GPT-4) | $0.05-0.20 | Limited |
| Fish Audio | $0.02-0.05 | 500 chars/day |
| ElevenLabs | $0.05-0.15 | 10k chars/mo |
| Kie AI Video | $0.10-0.30 | Limited credits |
| WaveSpeed | $0.15-0.40 | Limited |
| Pexels | Free | Unlimited |
| YouTube API | Free | 10k units/day |
| **Total (Fish+Kie)** | **~$0.15-0.50** | - |
| **Total (Eleven+Wave)** | **~$0.25-0.75** | - |

## Resources

- **YouTube Data API**: https://developers.google.com/youtube/v3
- **ElevenLabs Voices**: https://elevenlabs.io/voice-library
- **Pexels API**: https://www.pexels.com/api/
- **FFmpeg Docs**: https://ffmpeg.org/documentation.html
- **MoviePy**: https://zulko.github.io/moviepy/
