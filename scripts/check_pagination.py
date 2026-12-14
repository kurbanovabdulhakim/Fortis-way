import urllib.request
import re

headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
url = "https://t.me/s/firm_logisticgroup"
req = urllib.request.Request(url, headers=headers)
with urllib.request.urlopen(req) as resp:
    html = resp.read().decode('utf-8', errors='replace')

matches = re.findall(r'<a\s+[^>]*href=["\']([^"\']+)["\'][^>]*class=["\'][^"\']*tme_messages_more[^"\']*["\']', html)
print("Matches 1:", matches)
matches2 = re.findall(r'href=["\']([^"\']*before=[^"\']*)["\']', html)
print("Matches 2 (before):", matches2)
