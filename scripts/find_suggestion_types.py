import urllib.request
import re

headers = {'User-Agent': 'Mozilla/5.0'}
url = "https://loads.ati.su/nextstatic/589e9c41/_next/static/chunks/pages/_app-1daf1b24f32d4a88.js"
with urllib.request.urlopen(urllib.request.Request(url, headers=headers)) as resp:
    js = resp.read().decode('utf-8')

matches = re.findall(r'(\w+\([^\(\)]*suggestion_types[^\(\)]*\))', js)
print("Matches:")
for m in matches[:5]:
    print(" ", m)

# Find caller of autocomplete/suggestions
idx = js.find("/gw/gis-dict/public/v1/autocomplete/suggestions")
print("Context around definition:")
print(js[idx-200:idx+300])
