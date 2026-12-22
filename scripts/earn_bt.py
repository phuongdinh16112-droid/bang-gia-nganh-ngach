import json,os,statistics as st
E=os.environ.get
VN=json.load(open('vni.json')); VK=[d for d,c in VN]; VC=dict(VN)
PRE=int(E('PRE','15')); GR=float(E('GR','0.3')); MINV=float(E('MINV','1e9'))
import bisect
def sess_before(d,k):
    i=bisect.bisect_right(VK,d)-1; return VK[max(0,i-k)]
DL={1:'-04-20',2:'-07-20',3:'-10-20',4:'-01-30'}
ev=[]
for y in range(2016,2027):
    for q in (1,2,3,4):
        yy=y+1 if q==4 else y; dl=f"{yy}{DL[q]}"
        if dl>'2026-12-20': continue
        ev.append((y,q,dl))
O={}
def oh(s):
    if s not in O:
        try: O[s]={r[0]:r for r in json.load(open(f'ohlc/{s}.json'))}
        except Exception: O[s]={}
    return O[s]
rows=[]
for f in os.listdir('fin'):
    s=f[:-5]; d=json.load(open('fin/'+f)); ni=d.get('ni',{})
    o=oh(s)
    if not o: continue
    ks=sorted(o)
    for y,q,dl in ev:
        # quý trước đã công bố
        pq,py=(q-1,y) if q>1 else (4,y-1)
        a=ni.get(f'Q{pq} {py}'); b=ni.get(f'Q{pq} {py-1}')
        if a is None or b is None or b<=0 or a<=0: continue
        g=a/b-1
        d0=sess_before(dl,PRE); d1=sess_before(dl,0)
        i0=bisect.bisect_right(ks,d0)-1; i1=bisect.bisect_right(ks,d1)-1
        c0=[o[ks[i0]]] if i0>=0 else []; c1=[o[ks[i1]]] if i1>=0 else []
        if not c0 or not c1 or c0[0][0]<sess_before(d0,5): continue
        lq=[o[ks[j]][4]*o[ks[j]][5] for j in range(max(0,i0-20),i0+1)]
        if not lq or sum(lq)/len(lq)<MINV: continue
        r=c1[0][4]/c0[0][4]-1; vr=VC[d1]/VC[d0]-1
        rows.append((y,q,s,g,r-vr))
def rep(name,L):
    if not L: print(name,'không có'); return
    by={}
    for x in L: by.setdefault(x[0],[]).append(x[4])
    print(f"{name}: {len(L)} lần · vượt VNI TB {st.mean(x[4] for x in L)*100:+.2f}% · thắng {sum(x[4]>0 for x in L)/len(L)*100:.0f}%  | "+' '.join(f"{y}:{st.mean(v)*100:+.1f}" for y,v in sorted(by.items())))
rep('Tất cả mã',rows)
rep(f'Quý trước lãi tăng >{GR*100:.0f}%',[x for x in rows if x[3]>GR])
rep('Quý trước lãi tăng >100%',[x for x in rows if x[3]>1])
rep('Quý trước lãi giảm',[x for x in rows if x[3]<0])
for q in (1,2,3,4): rep(f'  Quý {q} (tăng>{GR*100:.0f}%)',[x for x in rows if x[3]>GR and x[1]==q])
