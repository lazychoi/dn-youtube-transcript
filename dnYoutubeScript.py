from youtube_transcript_api import YouTubeTranscriptApi
import csv
import re
import requests
from datetime import datetime
from tqdm import tqdm
import time

def get_video_id(url):
    """
    Extracts the video ID from a YouTube URL.
    Supports:
    - https://youtu.be/{video_id}?si=...
    - https://www.youtube.com/watch?v={video_id}
    """
    # Pattern for youtu.be
    short_pattern = r"youtu\.be/([a-zA-Z0-9_-]+)"
    # Pattern for youtube.com/watch?v=
    watch_pattern = r"v=([a-zA-Z0-9_-]+)"
    
    match_short = re.search(short_pattern, url)
    if match_short:
        return match_short.group(1)
        
    match_watch = re.search(watch_pattern, url)
    if match_watch:
        return match_watch.group(1)
        
    # If no pattern matches, assume it might be the ID itself or invalid
    return url

def get_video_date(video_id):
    """
    Fetches the publish date of the video by scraping the watch page.
    Returns date in YYYY-MM-DD format (e.g. 2024-01-28).
    """
    url = f"https://www.youtube.com/watch?v={video_id}"
    print("📅 Fetching video date...")
    try:
        response = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'})
        if response.status_code == 200:
            # Look for date in "yyyy. mm. dd." format (e.g. 2024. 1. 28.)
            match = re.search(r"(\d{4})\. (\d{1,2})\. (\d{1,2})\.", response.text)
            if match:
                year, month, day = match.groups()
                return f"{year}-{int(month):02d}-{int(day):02d}"
            
            # Feature: Fallback to previous methods if needed, or stick to this one if user is sure about "yyyy. mm. dd."
            # Keeping previous logic as backup might be safer, but user specifically asked to use the "More" section format.
            # Let's keep the explicit regex as primary.
            
            # Previous backup: try meta itemprop
            match_meta = re.search(r'<meta itemprop="datePublished" content="(\d{4}-\d{2}-\d{2})"', response.text)
            if match_meta:
                return match_meta.group(1)
    except Exception as e:
        print(f"Error fetching date: {e}")
        
    # Fallback to current date or "unknown" if parsing fails, but user asked for date.
    # We will return None to handle it gracefully in main logic
    return None

def main():
    """Main Function"""
    print("🎬 YouTube Transcript Downloader")
    print("=" * 50)
    # Example usage with the URL provided or fallback
    video_url = input("Enter the YouTube URL: ")
    language = input("Enter the language (ko, en): ")
    output_type = input("Enter the output type (csv = 1 or txt = 2): ")

    print("\n" + "=" * 50)

    video_id = get_video_id(video_url)
    publish_date = get_video_date(video_id)

    if not publish_date:
        from datetime import datetime
        publish_date = datetime.now().strftime("%Y-%m-%d")
        print("Warning: Could not fetch publish date. Using current date.")

    filename = f"{publish_date}-{video_id}.csv"
    filename_text = f"{publish_date}-{video_id}-text.txt"

    ytt_api = YouTubeTranscriptApi()
    transcript = ytt_api.fetch(video_id, languages=[language])

    if output_type == '1':
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f, delimiter=';')
            writer.writerow(['start', 'duration', 'text'])
            for snippet in tqdm(transcript.snippets, desc="Writing CSV", unit="line"):
                writer.writerow([snippet.start, snippet.duration, snippet.text])
            print(f"Transcript saved to {filename}")
    elif output_type == '2':
        with open(filename_text, 'w', newline='', encoding='utf-8') as f:
            for snippet in tqdm(transcript.snippets, desc="Processing text", unit="segment"):
                # 정규표현식 설명:
                # 1. 소숫점이 아닌 마침표(?<!\d)\.|\.(?!\d) 또는(|) 물음표(\?)를 찾습니다.
                # 2. \s* : 그 뒤에 오는 0개 이상의 공백(스페이스, 탭 등)을 모두 포함합니다.
                pattern = r'(?<!\d)\.[\s]*|\.(?!\d)[\s]*|\?[\s]*'
                processed_text = re.sub(pattern, ".\n", snippet.text)
                f.write(processed_text.strip())
            print(f"Transcript saved to {filename_text}")
    else:
        print("Invalid output type. Please enter 1 or 2. Program will exit.")

    print("=" * 50)
    print("🎉 Done!")


if __name__ == '__main__':
    main()
