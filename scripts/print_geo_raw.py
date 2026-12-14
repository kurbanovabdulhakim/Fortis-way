import urllib.request

headers = {'User-Agent': 'Mozilla/5.0'}
url = "https://loads.ati.su/webapi/public/firms/v1.0/lists/geo/global"
with urllib.request.urlopen(urllib.request.Request(url, headers=headers)) as resp:
    raw = resp.read().decode('utf-8')
    print("Raw sample:", raw[:500])
