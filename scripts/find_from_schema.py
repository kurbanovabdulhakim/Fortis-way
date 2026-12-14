import urllib.request
import re

headers = {'User-Agent': 'Mozilla/5.0'}
url = "https://loads.ati.su/nextstatic/589e9c41/_next/static/chunks/pages/_app-1daf1b24f32d4a88.js"
with urllib.request.urlopen(urllib.request.Request(url, headers=headers)) as resp:
    js = resp.read().decode('utf-8')

# Search for requestData inside geo/from/to classes
idx = js.find('from:{type:')
if idx == -1:
    idx = js.find('id:this.country')
if idx == -1:
    idx = js.find('countryId:')

print("Found at:", idx)
if idx != -1:
    print(js[idx-100:idx+300])

# Search for country_id or id in search payload
matches = re.findall(r'(\{[^\{\}]*country_id:[^\{\}]*\})', js)
print("country_id matches:", len(matches))
for m in matches[:5]:
    print(" ", m[:150])

matches2 = re.findall(r'(\{[^\{\}]*countryId:[^\{\}]*\})', js)
print("countryId matches:", len(matches2))
for m in matches2[:5]:
    print(" ", m[:150])
