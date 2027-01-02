# Tải dữ liệu cho tk.py: giá điều chỉnh (ohlc/), giá gốc và khối lượng khớp (raw30/) của các mã trong nhật ký; quỹ và VN-Index (etf.json)
import json,os,time,datetime as D,urllib.request as U
from concurrent.futures import ThreadPoolExecutor
S=sorted({x[2] for x in json.load(open('/home/user/bang-gia-nganh-ngach/data/journal.json'))['t']})
for d in('ohlc','raw30'):os.makedirs(d,exist_ok=True)
G=lambda u:json.loads(U.urlopen(U.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=60).read()) or []
P='symbol={}&startDate=2015-01-01&endDate='+D.date.today().isoformat()
def g(s):
    for k in range(3):
        try:
            if not os.path.exists(f'ohlc/{s}.json'):
                z=[[x['Date'][:10],x['Open'],x['High'],x['Low'],x['Close'],x['Volume']] for x in G('https://www.fireant.vn/api/Data/Markets/HistoricalQuotes?'+P.format(s)) if x.get('Close')];json.dump(z,open(f'ohlc/{s}.json','w'))
            if not os.path.exists(f'raw30/{s}.json'):
                z=sorted([x['Date'][:10],(x.get('AdjClose') or 0)*(x.get('AdjRatio') or 1),x.get('DealVolume') or 0,x.get('Volume') or 0,x.get('TotalValue') or 0] for x in G('https://www.fireant.vn/api/Data/Companies/HistoricalQuotes?'+P.format(s)));json.dump(z,open(f'raw30/{s}.json','w'))
            return 1
        except Exception:time.sleep(2)
    print('hụt',s);return 0
with ThreadPoolExecutor(8) as e:print('xong',sum(e.map(g,S)),len(S))
o={}
for s,k in(('E1VFVN30','stock'),('FUEVFVND','stock'),('VNINDEX','index')):
    x=G(f'https://services.entrade.com.vn/chart-api/v2/ohlcs/{k}?resolution=1D&symbol={s}&from=1420000000&to={int(time.time())}')
    o[s]=[[D.datetime.fromtimestamp(t,D.timezone.utc).strftime('%Y-%m-%d'),a,b,c*b] for t,a,b,c in zip(x['t'],x['o'],x['c'],x['v'])]
json.dump(o,open('etf.json','w'))
