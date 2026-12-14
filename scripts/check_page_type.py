import urllib.request
import re

headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
for ch in ['YUK_BOR_PARADISE', 'yuk_markazi0']:
    url = f"https://t.me/s/{ch}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req) as resp:
        content = resp.read().decode('utf-8', errors='replace')
        # Check if there is a preview body
        body_match = re.search(r'<div class="tgme_page_extra">([^<]+)</div>', content)
        extra = body_match.group(1) if body_match else ""
        action_match = re.search(r'<div class="tgme_page_action">.*?<a[^>]*href="([^"]+)"[^>]*>([^<]+)</a>', content, re.DOTALL)
        action = action_match.groups() if action_match else ()
        print(f"=== {ch} ===")
        print(f"Extra: {extra.strip()}")
        print(f"Action: {action}")
        # Check if any messages exist
        print(f"Contains 'tgme_widget_message': {'tgme_widget_message' in content}")
