import json,os,statistics as st,urllib.request,time
from concurrent.futures import ThreadPoolExecutor
os.makedirs('gop605',exist_ok=True)
S=[]
for f in sorted(os.listdir('gtk533')):
    s=f[:-5]
    if not os.path.exists(f'fin/{s}.json'):continue
    v=[(z[2] or 0)*(z[3] or 0)/1e9 for z in json.load(open('gtk533/'+f))]
    if max((st.median(v[i:i+20]) for i in range(0,len(v)-20,20)),default=0)>=1:S.append(s)
T=[(s,t) for s in S for t in(2,4) if not os.path.exists(f'gop605/{s}-{t}.json')]
print(len(S),'mã, còn tải',len(T),flush=True)
def f(a):
    s,t=a
    for k in range(4):
        try:
            d=json.load(urllib.request.urlopen(urllib.request.Request(f'https://www.fireant.vn/api/Data/Finance/LastestFinancialReports?symbol={s}&type={t}&year=2026&quarter=3&count=48',headers={'User-Agent':'Mozilla/5.0'}),timeout=25))
            G={}
            for r in d or []:
                if str(r['ID']) in(('3','5','15','21','19','11') if t==2 else('104',)):G[str(r['ID'])]={f"{v['Year']}-{v['Quarter']}":v['Value'] for v in r['Values'] if v['Value'] is not None}
            json.dump(G,open(f'gop605/{s}-{t}.json','w'));return 1
        except Exception as e:time.sleep(1.5*(k+1))
    return 0
t0=time.time()
with ThreadPoolExecutor(8) as ex:r=list(ex.map(f,T))
print('xong',sum(r),'/',len(T),round(time.time()-t0),'giây')
