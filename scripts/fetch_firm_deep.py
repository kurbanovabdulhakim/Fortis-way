import urllib.request
import re
import html
import json

headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}

def fetch_firm_all(pages=5):
    all_posts = []
    seen_ids = set()
    current_url = "https://t.me/s/firm_logisticgroup"
    
    for page in range(pages):
        print(f"Page {page+1}: {current_url}")
        req = urllib.request.Request(current_url, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                content = resp.read().decode('utf-8', errors='replace')
        except Exception as e:
            print(f"Error: {e}")
            break
            
        blocks = re.split(r'<div class="tgme_widget_message_wrap', content)
        new_count = 0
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
                new_count += 1
                tm = time_match.group(1) if time_match else ""
                txt = text_match.group(1)
                clean_txt = re.sub(r'<br\s*/?>', '\n', txt)
                clean_txt = re.sub(r'<[^>]+>', '', clean_txt)
                clean_txt = html.unescape(clean_txt).strip()
                views = views_match.group(1) if views_match else ""
                all_posts.append({
                    "post_id": pid,
                    "time": tm,
                    "views": views,
                    "text": clean_txt,
                    "link": f"https://t.me/{pid}"
                })
        print(f"  Added {new_count} new posts.")
        
        # Find ?before=
        before_match = re.search(r'href=["\'](/s/firm_logisticgroup\?before=\d+)["\']', content)
        if before_match:
            current_url = f"https://t.me{before_match.group(1)}"
        else:
            print("No more before= links found.")
            break
            
    print(f"Total unique posts collected: {len(all_posts)}")
    with open("scripts/firm_logisticgroup_all.json", "w", encoding="utf-8") as f:
        json.dump(all_posts, f, ensure_ascii=False, indent=2)
    return all_posts

posts = fetch_firm_all(pages=5)
