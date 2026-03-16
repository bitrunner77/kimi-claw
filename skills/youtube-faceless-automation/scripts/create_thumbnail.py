#!/usr/bin/env python3
"""
Generate YouTube thumbnails using AI (DALL-E / OpenAI)
"""

import argparse
import os
from PIL import Image, ImageDraw, ImageFont
import requests
from io import BytesIO

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

THUMBNAIL_STYLES = {
    "high-contrast-text": "Bold text overlay on dramatic background",
    "shocked-face": "Expressive face with reaction",
    "before-after": "Split screen comparison",
    "arrow-pointing": "Big arrow highlighting element",
    "minimal-text": "Clean design with minimal text",
    "collage": "Multiple images combined",
    "glowing-border": "Neon/glowing border effect",
    "question-mark": "Mysterious question-based"
}


def generate_ai_thumbnail(title, style, output_path):
    """Generate thumbnail using DALL-E"""
    if not OPENAI_API_KEY:
        print("Error: OPENAI_API_KEY not set")
        return False
    
    # Create prompt for thumbnail
    prompt = f"""YouTube thumbnail image: {title}

Style: {THUMBNAIL_STYLES.get(style, 'eye-catching')}

Design elements:
- 1280x720 resolution (16:9)
- Bold, readable text
- High contrast colors
- Eye-catching composition
- Professional quality
- Clickbait-worthy but relevant
- No small text, everything readable at small size
- Dramatic lighting
- Vibrant colors

Generate a high-quality thumbnail image that makes people want to click."""
    
    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": "dall-e-3",
        "prompt": prompt,
        "size": "1792x1024",  # Close to 16:9
        "quality": "standard",
        "n": 1
    }
    
    try:
        print("🎨 Generating AI thumbnail...")
        response = requests.post(
            "https://api.openai.com/v1/images/generations",
            headers=headers,
            json=data
        )
        result = response.json()
        
        # Download image
        image_url = result["data"][0]["url"]
        image_response = requests.get(image_url)
        image = Image.open(BytesIO(image_response.content))
        
        # Resize to exact YouTube thumbnail size
        image = image.resize((1280, 720), Image.Resampling.LANCZOS)
        
        # Save
        image.save(output_path, "PNG")
        print(f"✅ Thumbnail saved: {output_path}")
        return True
        
    except Exception as e:
        print(f"Error generating thumbnail: {e}")
        return False


def add_text_overlay(image_path, output_path, title, subtitle=None):
    """Add text overlay to existing image"""
    try:
        img = Image.open(image_path)
        draw = ImageDraw.Draw(img)
        
        # Try to load a font, fallback to default
        try:
            font_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 72)
            font_sub = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 48)
        except:
            font_title = ImageFont.load_default()
            font_sub = ImageFont.load_default()
        
        # Draw title with outline
        text = title.upper()
        x, y = 640, 360  # Center
        
        # Draw outline
        for dx in [-2, -1, 1, 2]:
            for dy in [-2, -1, 1, 2]:
                draw.text((x + dx, y + dy), text, font=font_title, fill="black", anchor="mm")
        
        # Draw text
        draw.text((x, y), text, font=font_title, fill="yellow", anchor="mm")
        
        img.save(output_path)
        return True
    except Exception as e:
        print(f"Error adding text: {e}")
        return False


def create_placeholder_thumbnail(output_path, title):
    """Create a simple placeholder thumbnail"""
    img = Image.new('RGB', (1280, 720), color='#FF0000')
    draw = ImageDraw.Draw(img)
    
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 60)
    except:
        font = ImageFont.load_default()
    
    # Draw text
    draw.text((640, 360), title[:50], font=font, fill="white", anchor="mm")
    
    img.save(output_path)
    print(f"✅ Placeholder thumbnail saved: {output_path}")


def main():
    parser = argparse.ArgumentParser(description="Create YouTube thumbnails")
    parser.add_argument("--title", required=True, help="Video title")
    parser.add_argument("--style", default="high-contrast-text",
                       choices=list(THUMBNAIL_STYLES.keys()),
                       help="Thumbnail style")
    parser.add_argument("--output", default="thumbnail.png", help="Output file")
    parser.add_argument("--image", help="Base image to add text to")
    args = parser.parse_args()
    
    print(f"🖼️  Creating thumbnail for: {args.title}")
    print(f"   Style: {args.style}")
    
    if args.image:
        # Add text to existing image
        add_text_overlay(args.image, args.output, args.title)
    elif OPENAI_API_KEY:
        # Generate AI thumbnail
        generate_ai_thumbnail(args.title, args.style, args.output)
    else:
        # Create placeholder
        print("⚠️  No OpenAI API key, creating placeholder")
        create_placeholder_thumbnail(args.output, args.title)


if __name__ == "__main__":
    main()
