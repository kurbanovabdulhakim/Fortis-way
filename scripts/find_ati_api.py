import re

with open("scripts/test_ati.py", "r") as f:
    pass

import urllib.request

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
    'Accept-Language': 'ru-RU,ru;q=0.9'
}

req = urllib.request.Request('https://loads.ati.su/', headers=headers)
with urllib.request.urlopen(req) as resp:
    html = resp.read().decode('utf-8', errors='replace')

# Find script URLs or api endpoints
scripts = re.findall(r'src="([^"]+\.js[^"]*)"', html)
print(f"Total scripts found: {len(scripts)}")
for s in scripts[:10]:
    print(" ", s)

api_mentions = re.findall(r'["\'](/[^"\']*api[^"\']*)["\']', html)
print(f"API mentions: {set(api_mentions[:20])}")

# Check for window.__INITIAL_STATE__ or __NEXT_DATA__
next_data = re.findall(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', html)
print(f"NEXT_DATA found: {len(next_data)}")
if next_data:
    print("NEXT_DATA sample:", next_data[0][:300])
