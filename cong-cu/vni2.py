exec(open('vnitest.py').read().split("if __name__")[0])
def evs(kind,W,X,gap=20,b=None):
    out=[];nx=0;arm=False
    x=vc if kind=='VNI' else MI
    for i in range(Y0,N-3):
        r=x[i]/x[i-W]-1
        if r<=X: arm=True
        ok=r<=X if b is None else arm and x[i]/x[i-1]-1>=b
        if i>=nx and ok: out.append(i);nx=i+gap;arm=False
        elif r>-.02: arm=False
    return out
def pk2(i,how,n):
    if how=='trộn':
        a=pick(i,'rơi mạnh',n//2); return a+[j for j in pick(i,'nhạy',n) if j not in a][:n-len(a)]
    return pick(i,how,n)
def mk2(E,how,HD=15,n=10,tot=.2):
    out=[];inf=[]
    for i in E:
        pk=pk2(i,how,n);e=min(i+1+HD,N-1);rs=[]
        for j in pk:
            x={};p=b0=O[j,i+1]
            for t in range(i+1,e+1): x[D[t]]=C[j,t]/p-1;p=C[j,t]
            t=e
            while t+1<N and (V[j,t]==0 or (H[j,t]==L[j,t] and C[j,t]<C[j,t-1])): t+=1;x[D[t]]=C[j,t]/p-1;p=C[j,t]
            out.append(dict(b=D[i],s=S[j],w=tot/len(pk),liq=float(lq[j,i]),d0=D[i+1],e=D[t],x=x)); rs.append(p/b0-1)
        inf.append((D[i][2:7],round(float(np.mean(rs))*100-1.5,1)))
    return out,inf
def j2(a):
    lb,kind,W_,X_,b,how,HD,n=a; o,inf=mk2(evs(kind,W_,X_,20,b),how,HD,n); o2=[p for p in o if p['b'][:7]!='2022-11']
    return lb,len(inf),sum(r>0 for _,r in inf),run('QFnopre',LN+CQ+cst(o),1,'them'),run('QFnopre',LN+CQ+cst(o2),1,'them'),inf
if __name__=='__main__':
    G=[('ĐANG CHẠY toàn TT -12%+bật · rơi mạnh','TT',10,-.12,.015,'rơi mạnh',15,10)]
    for how in ('nhạy','trộn'): G.append((f'toàn TT -12%+bật · {how}','TT',10,-.12,.015,how,15,10))
    for X_ in (-.06,-.07,-.08,-.09,-.10):
        for how in ('rơi mạnh','nhạy','trộn'): G.append((f'VNI 10p {X_:.0%} mua ngay · {how}','VNI',10,X_,None,how,15,10))
    for X_ in (-.07,-.08,-.09): G.append((f'VNI 10p {X_:.0%}+bật 1,5% · rơi mạnh','VNI',10,X_,.015,'rơi mạnh',15,10))
    for W_ in (7,15): G.append((f'VNI {W_}p -8% mua ngay · rơi mạnh','VNI',W_,-.08,None,'rơi mạnh',15,10))
    for HD in (5,10,20): G.append((f'VNI 10p -8% mua ngay · rơi mạnh giữ {HD}','VNI',10,-.08,None,'rơi mạnh',HD,10))
    with Pool(4) as p: Rz=p.map(j2,G,1)
    for lb,n,w,a,b,inf in Rz: print(f'{lb:45s}{n:3d} đợt lãi {w:2d} | {f(a)} | bỏ 11/22: {f(b)}')
    for r in Rz:
        if r[0] in('VNI 10p -8% mua ngay · rơi mạnh','VNI 10p -8% mua ngay · nhạy'): print(r[0],r[-1])
    o=json.load(open('vni_ohlc.json')); c=[x[4] for x in o]; ds=[x[0] for x in o]
    for k,d in enumerate(['28/12','29/12','30/12','31/12','04/01','05/01','06/01']): print(d,'mốc so',ds[-10+k],c[-10+k],'→ -8% là',round(c[-10+k]*.92))
