# kho dùng chung: gtk533/MÃ.json = [ngày, giá điều chỉnh, giá gốc, hàng khớp, hàng thoả thuận]
import json,os,urllib.request,time
from concurrent.futures import ThreadPoolExecutor
os.makedirs('gtk533',exist_ok=True)
def g(s):
    if os.path.exists(f'gtk533/{s}.json'):return 1
    u=f"https://www.fireant.vn/api/Data/Companies/HistoricalQuotes?symbol={s}&startDate=2015-01-01&endDate=2026-12-29"
    for k in range(3):
        try:
            d=json.loads(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=60).read()) or []
            o=sorted([x['Date'][:10],x.get('AdjClose') or 0,(x.get('AdjClose') or 0)*(x.get('AdjRatio') or 1),x.get('DealVolume') or 0,x.get('PutthroughVolume') or 0] for x in d)
            json.dump(o,open(f'gtk533/{s}.json','w'));return 1
        except Exception:time.sleep(2)
    print('hụt',s,flush=True);return 0
J={x[2] for x in json.load(open('/home/user/bang-gia-nganh-ngach/data/journal.json'))['t']};L=sorted((f[:-5] for f in os.listdir('ohlc')),key=lambda s:(s not in J,s))
L+=[s for s in J if s not in L]
with ThreadPoolExecutor(8) as e:print('xong',sum(e.map(g,L)),len(L))
