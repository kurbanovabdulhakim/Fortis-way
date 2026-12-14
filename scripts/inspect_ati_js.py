import urllib.request
import re

headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
url = "https://loads.ati.su/nextstatic/589e9c41/_next/static/chunks/pages/index-a50c4ee63b4532c8.js"
req = urllib.request.Request(url, headers=headers)
with urllib.request.urlopen(req) as resp:
    js = resp.read().decode('utf-8', errors='replace')

print("JS length:", len(js))
endpoints = re.findall(r'["\'](/webapi/[^"\']+)["\']', js)
print("Webapi endpoints found:")
for ep in set(endpoints):
    print(" ", ep)

# Also search for 'search' endpoints
search_eps = re.findall(r'["\']([^"\']*search[^"\']*)["\']', js)
print("\nSearch endpoints/mentions:")
for s in set(search_eps):
    if len(s) < 80 and "/" in s:
        print(" ", s)
