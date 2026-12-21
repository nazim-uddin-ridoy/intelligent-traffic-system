import urllib.request
import re

url = 'https://samplelib.com/sample-mp4.html'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
try:
    with urllib.request.urlopen(req) as resp:
        html = resp.read().decode('utf-8', errors='ignore')
        matches = list(set(re.findall(r'https://[^\s"\'<>]+\.mp4', html)))
        print('SampleLib MP4s:')
        for m in sorted(matches):
            print('  ', m)
except Exception as e:
    print('Error:', e)
