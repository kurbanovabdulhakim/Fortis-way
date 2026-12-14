import urllib.request

headers = {'User-Agent': 'Mozilla/5.0'}
url = "https://loads.ati.su/nextstatic/589e9c41/_next/static/chunks/pages/_app-1daf1b24f32d4a88.js"
with urllib.request.urlopen(urllib.request.Request(url, headers=headers)) as resp:
    js = resp.read().decode('utf-8')

# Search for geo endpoint or from requestData
idx = js.find('lists/geo')
print("Geo lists mentions:")
while idx != -1:
    print(js[idx-100:idx+250])
    idx = js.find('lists/geo', idx+1)
