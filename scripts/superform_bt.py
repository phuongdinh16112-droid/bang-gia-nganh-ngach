import pickle,json,os,statistics as S,datetime,collections
VD,VC,ST=pickle.load(open('px.pkl','rb')); N=len(VD); I={d:i for i,d in enumerate(VD)}
def qend(y,q): return datetime.date(y,q*3,[31,30,30,31][q-1])
FIN={}
for s in ST:
    f=f'fin/{s}.json'
    if os.path.exists(f):
        try: FIN[s]=json.load(open(f)).get('ni') or {}
        except: pass
def earn(s,d):
    ni=FIN.get(s)
    if not ni: return None
    pub=sorted((int(k[3:]),int(k[1]),v) for k,v in ni.items() if v is not None and (qend(int(k[3:]),int(k[1]))+datetime.timedelta(days=45)).isoformat()<=d)
    if len(pub)<8: return None
    q=pub[-1][2]; qy=pub[-5][2]; ttm=sum(x[2] for x in pub[-4:]); ttp=sum(x[2] for x in pub[-8:-4])
    g=lambda a,b: (a/b-1)*100 if b>0 else (999 if a>0 else -999)
    return g(q,qy), g(ttm,ttp), q>0
ma=lambda a,i,n: sum(a[i-n+1:i+1])/n
X=[]
for s,(c,v) in ST.items():
    i=260
    while i<N-121:
        if c[i] is None or c[i-255] is None or VD[i]<'2016': i+=1; continue
        lvl=max(c[i-55:i]); liq=sum(v[i-20:i])/20/1e9
        if lvl<c[i]<=lvl*1.05 and c[i]>ma(c,i,200) and ma(c,i,50)>ma(c,i,200) and liq>=1:
            mx=max(c[i:i+121])/c[i]-1
            # trước khi đạt +50% có thủng -15% không (đúng kiểu gồng)
            e=earn(s,VD[i])
            f=dict(s=s,d=VD[i],sup=mx>=0.5,mx=mx,
              rs=(c[i]/c[i-120]-1)-(VC[i]/VC[i-120]-1),
              vr=v[i]/max(1,sum(v[i-20:i])/20),
              hi250=c[i]/max(c[i-250:i+1]),
              base=max(c[i-120:i])/min(c[i-120:i])-1,
              tight=S.pstdev([c[k]/c[k-1]-1 for k in range(i-19,i+1)]),
              liq=liq, px=c[i], vni=VC[i]>ma(VC,i,50),
              eq=e[0] if e else None, ettm=e[1] if e else None, epos=e[2] if e else None)
            X.append(f); i+=20; continue
        i+=1
pickle.dump(X,open('sf.pkl','wb'))
base=sum(x['sup'] for x in X)/len(X)
print(f"{len(X)} lần vượt đỉnh, thành siêu cổ phiếu (≥+50% trong 6 tháng): {base*100:.1f}%")
def bucket(name,key,cuts):
    xs=[x for x in X if x[key] is not None]
    xs.sort(key=lambda x:x[key]); out=[]
    for lo,hi in cuts:
        g=[x for x in xs if lo<=x[key]<hi]
        if len(g)>=30: out.append(f"{lo:g}–{hi:g}: {sum(x['sup'] for x in g)/len(g)*100:.0f}% (n{len(g)})")
    print(f" {name:28}", ' | '.join(out))
inf=1e9
bucket('Lãi quý gần nhất YoY %','eq',[(-inf,0),(0,20),(20,50),(50,100),(100,inf)])
bucket('Lãi 4 quý YoY %','ettm',[(-inf,0),(0,20),(20,50),(50,100),(100,inf)])
bucket('Mạnh hơn VNI 6 tháng','rs',[(-inf,0),(0,.2),(.2,.5),(.5,1),(1,inf)])
bucket('KL phiên vượt / TB20','vr',[(0,1),(1,1.5),(1.5,2.5),(2.5,inf)])
bucket('Giá / đỉnh 1 năm','hi250',[(0,.8),(.8,.95),(.95,1.0001)])
bucket('Biên độ nền 6 tháng','base',[(0,.3),(.3,.6),(.6,1),(1,inf)])
bucket('Độ lắc 20 phiên','tight',[(0,.015),(.015,.025),(.025,.035),(.035,inf)])
bucket('Thanh khoản tỷ/phiên','liq',[(1,3),(3,10),(10,50),(50,inf)])
bucket('Thị giá','px',[(0,10000),(10000,20000),(20000,50000),(50000,inf)])
for v_ in (True,False):
    g=[x for x in X if x['vni']==v_]; print(f" VNI {'trên' if v_ else 'dưới'} MA50: {sum(x['sup'] for x in g)/len(g)*100:.0f}% (n{len(g)})")
