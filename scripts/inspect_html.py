import urllib.request
import re

headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
channels = ['firm_logisticgroup', 'YUK_BOR_PARADISE', 'yuk_markazi0']

for ch in channels:
    url = f"https://t.me/s/{ch}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req) as resp:
        content = resp.read().decode('utf-8', errors='replace')
        data_posts = re.findall(r'data-post="([^"]+)"', content)
        time_matches = re.findall(r'<time[^>]*datetime="([^"]+)"', content)
        text_matches = re.findall(r'class="[^"]*tgme_widget_message_text[^"]*"', content)
        print(f"Channel @{ch}: len={len(content)}, data-posts={len(data_posts)}, times={len(time_matches)}, text_classes={len(text_matches)}")
        if data_posts:
            print(f"  First 3 posts: {data_posts[:3]}")
