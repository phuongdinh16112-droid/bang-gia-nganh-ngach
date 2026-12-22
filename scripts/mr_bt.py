# Bắt nhịp hồi: cổ phiếu trong xu hướng tăng (trên MA100) giảm sâu 3 phiên -> mua ATC, bán ATC khi đóng cửa > MA5 (sớm nhất T+2) hoặc sau MAXH phiên
import json,os
E=os.environ.get
FROM=E('FROM','2017'); N=int(E('N','5')); DROP=float(E('DROP','0.07')); MAH=int(E('MAH','100')); MAXH=int(E('MAXH','7'))
FB,FS=float(E('FB','0')),float(E('FS','0.001')); MINV=float(E('MINV','2e9')); VF=E('VF','0'); EXIT=E('EXIT','ma5')
D={}
for f in os.listdir('ohlc'):
    try: q=sorted(json.load(open('ohlc/'+f)))
    except Exception: continue
    D[f[:-5]]=q
VN=json.load(open('vni.json')); VK=[d for d,c in VN]; VC=dict(VN)
days=[d for d in VK if d>=FROM]
IX={s:{r[0]:i for i,r in enumerate(q)} for s,q in D.items()}
def vok(d):
    if VF=='0': return True
    i=VK.index(d); w=[VN[j][1] for j in range(max(0,i-int(VF)+1),i+1)]; return VN[i][1]>=sum(w)/len(w)
cash=1.0; pos={}; curve=[]; tr=[]
for d in days:
    # bán
    for s in list(pos):
        q=D[s]; i=IX[s].get(d)
        if i is None: continue
        u,bi,held=pos[s]; held+=1; pos[s][2]=held
        c=q[i][4]; ma5=sum(r[4] for r in q[i-4:i+1])/5
        if held>=2 and ((EXIT=='ma5' and c>ma5) or (EXIT=='up' and c>q[i-1][4]) or held>=MAXH):
            cash+=u*c*(1-FS); tr.append(c*(1-FS)/(bi*(1+FB))-1); del pos[s]
    # mua
    if len(pos)<N and vok(d):
        cs=[]
        for s,q in D.items():
            if s in pos: continue
            i=IX[s].get(d)
            if i is None or i<MAH+3: continue
            c=q[i][4]
            if c<=0 or q[i-3][4]<=0: continue
            r3=c/q[i-3][4]-1
            if r3>-DROP: continue
            if c<sum(r[4] for r in q[i-MAH+1:i+1])/MAH: continue
            lq=sum(r[4]*r[5] for r in q[i-20:i])/20
            if lq<MINV: continue
            if c<=q[i][3]*1.0001 and q[i][2]==q[i][3]: continue   # sàn trắng bên mua, không khớp
            cs.append((r3,s,c))
        cs.sort()
        val=cash+sum(pos[s][0]*D[s][IX[s][d]][4] if d in IX[s] else 0 for s in pos)
        for r3,s,c in cs[:N-len(pos)]:
            amt=min(val/N,cash)
            if amt<=0: break
            pos[s]=[amt*(1-FB)/c,c,0]; cash-=amt
    val=cash
    for s,(u,bi,h) in pos.items():
        i=IX[s].get(d)
        if i is None:
            ks=[k for k in IX[s] if k<=d]; i=IX[s][max(ks)] if ks else None
        val+=u*(D[s][i][4] if i is not None else bi)
    curve.append((d,val))
def dd(v):
    m=v[0];w=0
    for x in v: m=max(m,x); w=min(w,x/m-1)
    return w*100
yrs=len(curve)/250; t=curve[-1][1]
print(f"Tổng {t*100-100:+.0f}% · {(t**(1/yrs)-1)*100:+.1f}%/năm · sụt {dd([c[1] for c in curve]):.1f}% · {len(tr)} lệnh thắng {sum(x>0 for x in tr)/max(1,len(tr))*100:.0f}% TB {sum(tr)/max(1,len(tr))*100:+.2f}%")
y={}
for d,v in curve: y.setdefault(d[:4],[v,v]); y[d[:4]][1]=v
p=None;o=[]
for k in sorted(y): a=p or y[k][0]; o.append(f"{k} {(y[k][1]/a-1)*100:+.0f}%"); p=y[k][1]
print('  '+' · '.join(o))
