import urllib.request

headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
for ch in ['YUK_BOR_PARADISE', 'yuk_markazi0']:
    url = f"https://t.me/s/{ch}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req) as resp:
        content = resp.read().decode('utf-8', errors='replace')
        print(f"=== {ch} ===")
        print(content[:1500])
