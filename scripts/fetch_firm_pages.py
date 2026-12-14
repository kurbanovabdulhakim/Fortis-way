import urllib.request
import re
import html
import json
from datetime import datetime

headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}

def fetch_all_channel_posts(channel: str, max_pages: int = 5):
    all_posts = []
    seen_ids = set()
    current_url = f"https://t.me/s/{channel}"
    
    for page in range(max_pages):
        print(f"Fetching page {page+1}: {current_url}")
        req = urllib.request.Request(current_url, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=12) as resp:
                content = resp.read().decode('utf-8', errors='replace')
        except Exception as e:
            print(f"Error fetching {current_url}: {e}")
            break
            
        blocks = re.split(r'<div class="tgme_widget_message_wrap', content)
        page_posts = []
        for b in blocks[1:]:
            post_match = re.search(r'data-post="([^"]+)"', b)
            time_match = re.search(r'<time[^>]*datetime="([^"]+)"[^>]*>([^<]+)</time>', b)
            text_match = re.search(r'<div class="[^"]*tgme_widget_message_text[^"]*"[^>]*>(.*?)</div>', b, re.DOTALL)
            views_match = re.search(r'<span class="tgme_widget_message_views"[^>]*>([^<]+)</span>', b)
            
            if post_match and text_match:
                pid = post_match.group(1)
                if pid in seen_ids:
                    continue
                seen_ids.add(pid)
                tm = time_match.group(1) if time_match else ""
                txt = text_match.group(1)
                clean_txt = re.sub(r'<br\s*/?>', '\n', txt)
                clean_txt = re.sub(r'<[^>]+>', '', clean_txt)
                clean_txt = html.unescape(clean_txt).strip()
                views = views_match.group(1) if views_match else ""
                page_posts.append({
                    "post_id": pid,
                    "time": tm,
                    "views": views,
                    "text": clean_txt,
                    "link": f"https://t.me/{pid}"
                })
        
        print(f"  Extracted {len(page_posts)} posts from this page.")
        all_posts.extend(page_posts)
        
        # Look for ?before= link
        before_match = re.search(r'<a\s+class="[^"]*tme_messages_more[^"]*"\s+href="([^"]+)"', content)
        if before_match:
            next_url_part = before_match.group(1)
            current_url = f"https://t.me{next_url_part}" if next_url_part.startswith('/') else f"https://t.me/s/{channel}{next_url_part}"
        else:
            break
            
    print(f"Total unique posts collected: {len(all_posts)}")
    return all_posts

posts = fetch_all_channel_posts("firm_logisticgroup", max_pages=6)
with open("scripts/firm_logisticgroup_posts.json", "w", encoding="utf-8") as f:
    json.dump(posts, f, ensure_ascii=False, indent=2)
print("Saved to scripts/firm_logisticgroup_posts.json")
