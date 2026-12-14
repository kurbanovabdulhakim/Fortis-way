import urllib.request
import re
import json

headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
url = "https://loads.ati.su/nextstatic/589e9c41/_next/static/chunks/pages/_app-1daf1b24f32d4a88.js"
req = urllib.request.Request(url, headers=headers)
with urllib.request.urlopen(req) as resp:
    js = resp.read().decode('utf-8', errors='replace')

# Look around where "/webapi/public/v1.0/loads/search" is defined or called
idx = js.find('"/webapi/public/v1.0/loads/search"')
print("Snippet around call:")
print(js[idx-300:idx+400])
