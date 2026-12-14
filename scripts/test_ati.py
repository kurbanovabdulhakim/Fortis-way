import urllib.request
import re

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'ru-RU,ru;q=0.9'
}

req = urllib.request.Request('https://loads.ati.su/', headers=headers)
try:
    with urllib.request.urlopen(req, timeout=15) as resp:
        print("Status:", resp.status)
        content = resp.read().decode('utf-8', errors='replace')
        print("Length:", len(content))
        print("Title:", re.findall(r'<title>(.*?)</title>', content))
        print("First 500 chars:", content[:500])
except Exception as e:
    print("Error:", e)
