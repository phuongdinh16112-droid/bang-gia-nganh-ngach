import json,os,urllib.request,time
from concurrent.futures import ThreadPoolExecutor
C=json.load(open('allcodes.json'))
def get(s):
    if os.path.exists(f'ohlc/{s}.json'): return
    for k in range(3):
        try:
            d=json.load(urllib.request.urlopen(urllib.request.Request(f"https://www.fireant.vn/api/Data/Markets/HistoricalQuotes?symbol={s}&startDate=2015-01-01&endDate=2026-12-31",headers={'User-Agent':'Mozilla/5.0'}),timeout=60))
            json.dump([[x['Date'][:10],x['Open'],x['High'],x['Low'],x['Close'],x['Volume']] for x in d if x.get('Close')],open(f'ohlc/{s}.json','w')); return
        except Exception: time.sleep(2)
with ThreadPoolExecutor(12) as ex: list(ex.map(get,C))
print(len([c for c in C if os.path.exists(f'ohlc/{c}.json')]),'/',len(C))
