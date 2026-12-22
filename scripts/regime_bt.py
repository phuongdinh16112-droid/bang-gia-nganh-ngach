# So sánh chiến lược cổ tức với VN-Index/VN30/VN100 theo giai đoạn thị trường (chạy tay, cần cache của div_bt.py và seas.py trong thư mục làm việc)
import json,statistics as S,math,collections
from seas import R,P,BI,FB,FS
IDX={n:dict(json.load(open(f'cache/{n}.json'))) for n in ('VNINDEX','VN30','VN100')}
VD=sorted(d for d in IDX['VNINDEX'] if d>='2022-01-01' and d<'2026-12-22')
VA=sorted(IDX['VNINDEX']); VI={d:i for i,d in enumerate(VA)}
def regime(d):
    i=VI[d]; r=(IDX['VNINDEX'][d]/IDX['VNINDEX'][VA[i-60]]-1)*100
    return 'lên' if r>5 else 'xuống' if r<-5 else 'đi ngang'
REG={d:regime(d) for d in VD}
EL=[20,15,10,7,5,3,2,1]
def trades(th=5,runmax=5,emin=5,emax=10,X=-1):
    T=[]
    for r in R:
        if r.get('lag') is None or r['dy']<th or r['liq']<0.5: continue
        E=max([e for e in EL if e<=min(r['lag'],emax)],default=None)
        if E is None or E<emin or r['run'][E]>=runmax: continue
        d=P[r['s']]; ds=[x[0] for x in d]; k=ds.index(r['ex']); b=k-E; z=k+X
        tax=0.05*r['dy']/100 if X>=0 else 0
        T.append(dict(s=r['s'],b=ds[b],z=ds[z],path={ds[i]:d[i][2]/d[b][2] for i in range(b,z+1)},ret=((d[z][2]*(1-FS))/(d[b][2]*(1+FB))-1-tax)*100,ex=r['ex']))
    return sorted(T,key=lambda t:t['b'])
def sim(T,slots=5,idle=None):
    # mỗi ngày: vốn chia slots phần; phần trống giữ tiền (0%) hoặc chỉ số idle
    eq=1.0; out={}; pos=[]  # pos: (trade, cap)
    cash=1.0; idlev=0.0
    ti=0; prev=None
    hist=[]
    for d in VD:
        # cập nhật chỉ số nhàn rỗi
        if idle and prev: idlev*=IDX[idle][d]/IDX[idle][prev]
        # đóng lệnh tới hạn (bán cuối phiên z): giá trị đã tính theo path
        val_pos=sum(c*t['path'][d] for t,c in pos if d in t['path'])
        # mở lệnh mới có ngày mua = d
        total=cash+idlev+sum(c*t['path'].get(d,t['path'][max(k for k in t['path'] if k<=d)]) for t,c in pos)
        while ti<len(T) and T[ti]['b']<d: ti+=1
        while ti<len(T) and T[ti]['b']==d:
            if len(pos)<slots:
                cap=total/slots
                if idle:
                    take=min(cap,idlev+cash); 
                    fromcash=min(cash,take); cash-=fromcash; idlev-=take-fromcash
                else:
                    take=min(cap,cash); cash-=take
                pos.append((T[ti],take*(1-FB)))
            ti+=1
        # đóng lệnh hết hạn hôm nay
        keep=[]
        for t,c in pos:
            if t['z']==d:
                v=c*t['path'][d]*(1-FS)
                if idle: idlev+=v
                else: cash+=v
            else: keep.append((t,c))
        pos=keep
        total=cash+idlev+sum(c*t['path'].get(d,t['path'][max(k for k in t['path'] if k<=d)]) for t,c in pos)
        hist.append((d,total)); prev=d
    return hist
def stats(hist,name):
    h=dict(hist); ds=[d for d,_ in hist]
    yrs={}
    for y in sorted({d[:4] for d in ds}):
        yd=[d for d in ds if d[:4]==y]; p0=h[[d for d in ds if d<yd[0]][-1]] if ds[0]<yd[0] else 1.0
        yrs[y]=round((h[yd[-1]]/p0-1)*100,1)
    reg=collections.defaultdict(float)
    for i in range(1,len(ds)): reg[REG[ds[i]]]+=math.log(h[ds[i]]/h[ds[i-1]])
    n=collections.Counter(REG[d] for d in ds[1:])
    tot=(h[ds[-1]]-1)*100; cagr=(h[ds[-1]]**(365.25/ ( (__import__('datetime').date.fromisoformat(ds[-1])-__import__('datetime').date.fromisoformat(ds[0])).days))-1)*100
    peak=0;mdd=0
    for d in ds: peak=max(peak,h[d]); mdd=min(mdd,h[d]/peak-1)
    return dict(name=name,tot=round(tot,1),cagr=round(cagr,1),mdd=round(mdd*100,1),yrs=yrs,reg={k:round((math.exp(v)-1)*100,1) for k,v in reg.items()},regn=dict(n))
def idx_hist(n): b=IDX[n][VD[0]]; return [(d,IDX[n][d]/b) for d in VD if d in IDX[n]]
rows=[]
for n in ('VNINDEX','VN30','VN100'): rows.append(stats(idx_hist(n),n))
for nm,kw in [('Cổ tức tốt nhất (dy≥5, 5–10p, chưa chạy, bán trước GDKHQ)',{}),('  không lọc "đã chạy"',dict(runmax=999)),('  bán phiên GDKHQ',dict(X=0)),('  dy≥4',dict(th=4))]:
    T=trades(**kw)
    for sl in (3,5):
        rows.append(stats(sim(T,sl),f'{nm} · {sl} phần · tiền nhàn rỗi để không'))
    rows.append(stats(sim(T,5,'VN30'),f'{nm} · 5 phần · tiền nhàn rỗi giữ VN30'))
    rows.append(stats(sim(T,3,'VN30'),f'{nm} · 3 phần · tiền nhàn rỗi giữ VN30'))
for r in rows: print(f"{r['name'][:95]:95} tổng={r['tot']:+7.1f}% /năm={r['cagr']:+5.1f}% sụt max={r['mdd']:6.1f}% | lên {r['reg'].get('lên')} ngang {r['reg'].get('đi ngang')} xuống {r['reg'].get('xuống')} | {r['yrs']}")
print('số phiên theo giai đoạn',rows[0]['regn'])
# Theo lệnh: lãi lệnh vs chỉ số cùng khoảng giữ, theo giai đoạn lúc mua
T=trades()
print('\nTheo lệnh (dy≥5 tốt nhất), n=',len(T))
for g in ('lên','đi ngang','xuống','tất cả'):
    tt=[t for t in T if g=='tất cả' or REG.get(t['b'])==g]
    if not tt: continue
    line=f"  {g:9} n={len(tt):3} lãi TB={S.mean(t['ret'] for t in tt):+.2f}% thắng={sum(t['ret']>0 for t in tt)*100//len(tt)}%"
    for n in ('VNINDEX','VN30','VN100'):
        e=[t['ret']-(IDX[n][t['z']]/IDX[n][t['b']]-1)*100 for t in tt if t['b'] in IDX[n] and t['z'] in IDX[n]]
        line+=f" | hơn {n} {S.mean(e):+.2f} (thắng {sum(x>0 for x in e)*100//len(e)}%)"
    print(line)
