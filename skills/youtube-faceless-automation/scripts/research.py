#!/usr/bin/env python3
"""
YouTube Trending Topic Research Tool
Finds viral-worthy topics in specified niches
"""

import argparse
import json
import os
import re
from datetime import datetime, timedelta
from urllib.parse import quote

import requests

YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")


def search_trending_topics(niche, max_results=20):
    """Search for trending topics using YouTube Data API"""
    if not YOUTUBE_API_KEY:
        print("Error: YOUTUBE_API_KEY not set")
        return []
    
    # Search for recent popular videos in niche
    url = "https://www.googleapis.com/youtube/v3/search"
    params = {
        "part": "snippet",
        "q": niche,
        "type": "video",
        "order": "viewCount",
        "publishedAfter": (datetime.now() - timedelta(days=30)).isoformat("T") + "Z",
        "maxResults": max_results,
        "key": YOUTUBE_API_KEY
    }
    
    response = requests.get(url, params=params)
    data = response.json()
    
    topics = []
    for item in data.get("items", []):
        video_id = item["id"]["videoId"]
        title = item["snippet"]["title"]
        channel = item["snippet"]["channelTitle"]
        published = item["snippet"]["publishedAt"]
        
        # Get video statistics
        stats = get_video_stats(video_id)
        
        topics.append({
            "title": title,
            "video_id": video_id,
            "channel": channel,
            "published": published,
            "views": stats.get("viewCount", 0),
            "likes": stats.get("likeCount", 0),
            "comments": stats.get("commentCount", 0),
            "viral_score": calculate_viral_score(stats)
        })
    
    return sorted(topics, key=lambda x: x["viral_score"], reverse=True)


def get_video_stats(video_id):
    """Get statistics for a video"""
    url = "https://www.googleapis.com/youtube/v3/videos"
    params = {
        "part": "statistics",
        "id": video_id,
        "key": YOUTUBE_API_KEY
    }
    
    response = requests.get(url, params=params)
    data = response.json()
    
    if data.get("items"):
        return data["items"][0]["statistics"]
    return {}


def calculate_viral_score(stats):
    """Calculate viral potential score"""
    views = int(stats.get("viewCount", 0))
    likes = int(stats.get("likeCount", 0))
    comments = int(stats.get("commentCount", 0))
    
    # Engagement rate
    if views > 0:
        engagement = (likes + comments * 2) / views
    else:
        engagement = 0
    
    # Score based on views and engagement
    score = views * (1 + engagement * 10)
    return round(score)


def generate_topic_ideas(niche, trending_topics):
    """Generate new topic ideas based on trending content"""
    if not OPENAI_API_KEY:
        return []
    
    prompt = f"""Based on these trending {niche} video titles, generate 5 NEW unique video ideas that could go viral:

Trending titles:
{chr(10).join([t['title'] for t in trending_topics[:5]])}

Generate 5 fresh ideas following these patterns:
- Use curiosity gaps
- Include specific numbers
- Ask controversial questions
- Promise transformation/results

Return as JSON array: {{"ideas": ["title 1", "title 2", ...]}}"""
    
    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": "gpt-4o-mini",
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
        return json.loads(content).get("ideas", [])
    except Exception as e:
        print(f"Error generating ideas: {e}")
        return []


def main():
    parser = argparse.ArgumentParser(description="Research trending YouTube topics")
    parser.add_argument("--niche", required=True, help="Niche to research (e.g., finance, technology)")
    parser.add_argument("--limit", type=int, default=10, help="Number of results")
    parser.add_argument("--output", default="trending_topics.json", help="Output file")
    args = parser.parse_args()
    
    print(f"🔍 Researching trending topics in: {args.niche}")
    
    trending = search_trending_topics(args.niche, args.limit)
    
    print(f"\n📊 Found {len(trending)} trending videos:")
    print("-" * 80)
    
    for i, topic in enumerate(trending[:10], 1):
        print(f"\n{i}. {topic['title']}")
        print(f"   Channel: {topic['channel']}")
        print(f"   Views: {int(topic['views']):,} | Viral Score: {topic['viral_score']}")
        print(f"   https://youtube.com/watch?v={topic['video_id']}")
    
    # Generate new ideas
    print("\n💡 Generating fresh topic ideas...")
    ideas = generate_topic_ideas(args.niche, trending)
    
    if ideas:
        print("\n🎯 Suggested New Topics:")
        for idea in ideas:
            print(f"   • {idea}")
    
    # Save results
    output = {
        "niche": args.niche,
        "researched_at": datetime.now().isoformat(),
        "trending_topics": trending,
        "suggested_ideas": ideas
    }
    
    with open(args.output, 'w') as f:
        json.dump(output, f, indent=2)
    
    print(f"\n✅ Results saved to: {args.output}")


if __name__ == "__main__":
    main()
