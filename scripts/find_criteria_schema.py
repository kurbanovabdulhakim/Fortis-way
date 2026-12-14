import urllib.request
import re

headers = {'User-Agent': 'Mozilla/5.0'}
url = "https://loads.ati.su/nextstatic/589e9c41/_next/static/chunks/pages/_app-1daf1b24f32d4a88.js"
with urllib.request.urlopen(urllib.request.Request(url, headers=headers)) as resp:
    js = resp.read().decode('utf-8')

# Search for keys like "from", "to", "weight", "filter"
matches = re.findall(r'(\{[^\{\}]*filter:[^\{\}]*\})', js)
print("Filter matches:", len(matches))
for m in matches[:5]:
    print(" ", m[:150])

# Look for payload builder
idx = js.find("search_criteria_required")
if idx != -1:
    print("Found search_criteria_required at", idx)
else:
    print("Not found literal search_criteria_required in _app")

# Search for "loading" or "unloading" or "from" in search context
geo_matches = re.findall(r'(\{[^\{\}]*from:[^\{\}]*to:[^\{\}]*\})', js)
print("Geo matches:", len(geo_matches))
for g in geo_matches[:5]:
    print(" ", g[:150])
