import json,os,urllib.request,time,statistics as S
from concurrent.futures import ThreadPoolExecutor
C=json.load(open('allcodes.json'))
def elig(s):
    try: q=sorted(json.load(open(f'ohlc/{s}.json')))
    except Exception: return False
    v=[(x[4] or 0)*(x[5] or 0)*(1 if (x[4] or 0)>1000 else 1000)/1e9 for x in q]
    for i in range(20,len(q),20):
        w=v[i-20:i]
        if S.median(w)>=1 and sum(1 for z in w if z>0)>=18: return True
    return False
E=[s for s in C if elig(s)]; print('đủ thanh khoản lúc nào đó:',len(E)); json.dump(E,open('elig.json','w'))
def get(u):
    for k in range(3):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=60))
        except Exception: time.sleep(2)
IS={'rev':'3','gp':'5','fi':'6','fc':'7','assoc':'8','sell':'9','adm':'10','op':'11','oth':'14','pbt':'15','ni':'21'}
BS={'inv':'10104','adv':'3010104','ur1':'3010110','ur2':'3010211','ta':'2','cip':'1020402'}
def one(s):
    if not(os.path.exists(f'fin/{s}.json') and os.path.exists(f'is/{s}.json')):
        d=get(f"https://www.fireant.vn/api/Data/Finance/LastestFinancialReports?symbol={s}&type=2&year=2026&quarter=3&count=48")
        if isinstance(d,list) and d:
            m={str(r['ID']):{v['Period']:v['Value'] for v in r['Values'] if v.get('Value') is not None} for r in d}
            if m.get('21'):
                json.dump({'ni':m.get('21',{}),'rev':m.get('3',{})},open(f'fin/{s}.json','w'))
                json.dump({k:m.get(i,{}) for k,i in IS.items()},open(f'is/{s}.json','w'))
    if not(os.path.exists(f'bs/{s}.json') and os.path.exists(f'cap/{s}.json')):
        d=get(f"https://www.fireant.vn/api/Data/Finance/LastestFinancialReports?symbol={s}&type=1&year=2026&quarter=3&count=48")
        if isinstance(d,list) and d:
            m={str(r['ID']):{v['Period']:v['Value'] for v in r['Values'] if v.get('Value') is not None} for r in d}
            json.dump({k:m.get(i,{}) for k,i in BS.items()},open(f'bs/{s}.json','w'))
            json.dump({k:m.get(k,{}) for k in ('2','302','3020101')},open(f'cap/{s}.json','w'))
with ThreadPoolExecutor(10) as ex: list(ex.map(one,E))
print('fin',sum(os.path.exists(f'fin/{s}.json') for s in E),'is',sum(os.path.exists(f'is/{s}.json') for s in E),'bs',sum(os.path.exists(f'bs/{s}.json') for s in E),'cap',sum(os.path.exists(f'cap/{s}.json') for s in E))
