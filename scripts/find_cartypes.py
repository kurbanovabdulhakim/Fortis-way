import urllib.request
import re

headers = {'User-Agent': 'Mozilla/5.0'}
url = "https://loads.ati.su/nextstatic/589e9c41/_next/static/chunks/pages/_app-1daf1b24f32d4a88.js"
with urllib.request.urlopen(urllib.request.Request(url, headers=headers)) as resp:
    js = resp.read().decode('utf-8')

for kw in ['"Тент"', '"Рефрижератор"', '"Изотермический"', 'реф']:
    idx = js.find(kw)
    if idx != -1:
        print(f"Found {kw} at {idx}:")
        print(js[max(0, idx-150):min(len(js), idx+300)])
        print("-" * 50)
