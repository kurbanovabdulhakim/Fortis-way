import urllib.request
import re

headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
url = "https://t.me/s/firm_logisticgroup"
req = urllib.request.Request(url, headers=headers)
with urllib.request.urlopen(req) as resp:
    html = resp.read().decode('utf-8', errors='replace')
    
# Let's extract post_id and text directly
posts = []
blocks = re.split(r'<div class="tgme_widget_message_wrap', html)
print(f"Total blocks split: {len(blocks)}")
for b in blocks[1:]:
    post_match = re.search(r'data-post="([^"]+)"', b)
    time_match = re.search(r'<time[^>]*datetime="([^"]+)"[^>]*>([^<]+)</time>', b)
    text_match = re.search(r'<div class="[^"]*tgme_widget_message_text[^"]*"[^>]*>(.*?)</div>', b, re.DOTALL)
    views_match = re.search(r'<span class="tgme_widget_message_views"[^>]*>([^<]+)</span>', b)
    
    if post_match and text_match:
        pid = post_match.group(1)
        tm = time_match.group(1) if time_match else ""
        txt = text_match.group(1)
        # clean html
        clean_txt = re.sub(r'<br\s*/?>', '\n', txt)
        clean_txt = re.sub(r'<[^>]+>', '', clean_txt).strip()
        views = views_match.group(1) if views_match else ""
        posts.append({
            "post_id": pid,
            "time": tm,
            "views": views,
            "text": clean_txt
        })

print(f"Successfully extracted {len(posts)} messages!")
for p in posts[:5]:
    print(f"\n--- Post {p['post_id']} ({p['time']}, {p['views']} views) ---")
    print(p['text'][:250])
