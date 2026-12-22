# Backtest thử: mua theo lãi quý (FireAnt LastestFinancialReports) – kết quả: không bền, không đưa vào trang. Chạy tay trong thư mục có cache/ và fin/.
import json,glob,os,collections,statistics as S,bisect,datetime
V=json.load(open('cache/VNINDEX.json')); VD=[d for d,c in V]; VC={d:c for d,c in V}
P={};FIN={}
for f in glob.glob('fin/*.json'):
    s=os.path.basename(f)[:-5]; fi=json.load(open(f))
    if not fi.get('ni'): continue
    try: d=json.load(open(f'cache/{s}.json'))
    except Exception: continue
    P[s]={x[0]:(x[2],x[3]) for x in d if x[2]}; FIN[s]=fi['ni']
# rổ đều toàn mẫu làm mốc
ix=collections.defaultdict(list)
BI={};lvl=1
for i,d in enumerate(VD):
    if i:
        g=[P[s][d][0]/P[s][VD[i-1]][0] for s in P if d in P[s] and VD[i-1] in P[s]]
        g=[x for x in g if 0.6<x<1.4]
        if g: lvl*=sum(g)/len(g)
    BI[d]=lvl
FB,FS=0.0015,0.0025
def qend(y,q): return datetime.date(y,q*3,[31,30,30,31][q-1])
R=collections.defaultdict(list)
for s,ni in FIN.items():
    p=P[s]
    for per,v in ni.items():
        q,y=int(per[1]),int(per[3:])
        prev=ni.get(f'Q{q} {y-1}')
        if prev is None or y<2015: continue
        g=(v-prev)/abs(prev) if prev else None
        for lagd in (31,46):
            dt=(qend(y,q)+datetime.timedelta(days=lagd)).isoformat()
            i=bisect.bisect_left(VD,dt)
            for H in (20,40,60):
                if i+H>=len(VD): continue
                a,b=VD[i],VD[i+H]
                if a not in p or b not in p: continue
                liq=S.mean([p[VD[j]][1] for j in range(i-20,i) if VD[j] in p] or [0])/1e9
                if liq<1: continue
                r=(p[b][0]/p[a][0])*(1-FB)*(1-FS)-1; ex=(r-(BI[b]/BI[a]-1))*100
                if v<=0: grp='lỗ'
                elif prev<=0: grp='lỗ→lãi'
                elif g<0: grp='lãi giảm'
                elif g<0.3: grp='tăng 0-30%'
                elif g<1: grp='tăng 30-100%'
                else: grp='tăng >100%'
                R[(lagd,H,grp)].append((ex,y))
print('Hơn rổ toàn thị trường TB/lệnh (sau phí) | % thắng rổ | n   (thanh khoản ≥ 1 tỷ/phiên)')
for lagd in (31,46):
    print(f'\n== Mua {lagd} ngày sau cuối quý (đã có BCTC)')
    for grp in ('lỗ','lãi giảm','tăng 0-30%','tăng 30-100%','tăng >100%','lỗ→lãi'):
        print(grp.ljust(13),' | '.join(f"giữ {H}: {S.mean([e for e,_ in v]):+.2f}% {sum(e>0 for e,_ in v)/len(v)*100:.0f}% n{len(v)}" for H in (20,40,60) if (v:=R[(lagd,H,grp)])))
print('\n== Theo giai đoạn: tăng 30-100%, mua ngày 31, giữ 40 phiên')
for a,b in ((2015,2018),(2019,2021),(2022,2024),(2025,2026)):
    for grp in ('tăng 30-100%','tăng >100%','lãi giảm'):
        v=[e for e,y in R[(31,40,grp)] if a<=y<=b]
        if v: print(a,b,grp,f"{S.mean(v):+.2f}% {sum(e>0 for e in v)/len(v)*100:.0f}% n{len(v)}")
print('\n== Lỗ→lãi theo giai đoạn (mua ngày 31)')
for a,b in ((2015,2018),(2019,2021),(2022,2024),(2025,2026)):
    for H in (20,40):
        v=[e for e,y in R[(31,H,'lỗ→lãi')] if a<=y<=b]
        if v: print(a,b,'giữ',H,f"{S.mean(v):+.2f}% thắng {sum(e>0 for e in v)/len(v)*100:.0f}% trung vị {S.median(v):+.2f}% n{len(v)}")
# Bộ lọc cho PP1
import pickle
rows=[x for x in pickle.load(open('rows.pkl','rb')) if x['dy']>=5 and x['liq']>=0.5 and x.get('lag') is not None]
def lastq(s,ex):
    ni=FIN.get(s); 
    if not ni: return None
    best=None
    for per,v in ni.items():
        q,y=int(per[1]),int(per[3:])
        if (qend(y,q)+datetime.timedelta(days=31)).isoformat()<=ex and (best is None or (y,q)>best[0]): best=((y,q),v)
    if not best: return None
    (y,q),v=best; pv=ni.get(f'Q{q} {y-1}')
    if pv is None: return None
    return 'lỗ' if v<=0 else 'lỗ→lãi' if pv<=0 else 'giảm' if v<pv else 'tăng'
G=collections.defaultdict(list)
for x in rows:
    k='10,-1' if x['dy']>=8 else '5,-1'
    if k in x['R']: G[lastq(x['s'],x['ex'])].append(x['R'][k])
print('\n== Phương pháp 1 (2022+, có lịch) theo lãi quý gần nhất so cùng kỳ')
for g,v in G.items(): print(g,f"{S.mean(v):+.2f}%/lệnh thắng {sum(a>0 for a in v)/len(v)*100:.0f}% n{len(v)}")
