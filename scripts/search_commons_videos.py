import urllib.request
import urllib.parse
import json

query = 'filetype:video "highway traffic"'
url = f'https://commons.wikimedia.org/w/api.php?action=query&list=search&srsearch={urllib.parse.quote(query)}&format=json&srnamespace=6'
req = urllib.request.Request(url, headers={'User-Agent': 'IntelligentTrafficAI/1.0'})

try:
    with urllib.request.urlopen(req) as resp:
        data = json.loads(resp.read().decode('utf-8'))
        items = data.get('query', {}).get('search', [])
        for item in items[:15]:
            title = item['title']
            # Get direct url
            info_url = f"https://commons.wikimedia.org/w/api.php?action=query&titles={urllib.parse.quote(title)}&prop=imageinfo&iiprop=url|size|mime&format=json"
            ireq = urllib.request.Request(info_url, headers={'User-Agent': 'IntelligentTrafficAI/1.0'})
            with urllib.request.urlopen(ireq) as iresp:
                idata = json.loads(iresp.read().decode('utf-8'))
                pages = idata.get('query', {}).get('pages', {})
                for pid, pdata in pages.items():
                    infos = pdata.get('imageinfo', [])
                    if infos:
                        u = infos[0].get('url')
                        sz = infos[0].get('size')
                        w = infos[0].get('width')
                        h = infos[0].get('height')
                        print(f"{title} | {w}x{h} | {sz} bytes | {u}")
except Exception as e:
    print('Error:', e)
