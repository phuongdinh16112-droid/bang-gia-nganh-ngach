exec(open('cuoi4.py').read().split("keep=[]")[0].replace("json.dump([dict(p,p0","0 and json.dump([dict(p,p0"))
from multiprocessing import Pool
VO={x[0]:x[1:] for x in json.load(open('vni_ohlc.json'))}; vc=np.array([VO.get(d,[np.nan]*4)[3] for d in D],float); vl=np.array([VO.get(d,[np.nan]*4)[2] for d in D],float)
for a in (vc,vl):
    for i in range(1,N):
        if a[i]!=a[i]: a[i]=a[i-1]
vr=np.zeros(N); vr[1:]=vc[1:]/vc[:-1]-1; Rr=np.zeros(C.shape); Rr[:,1:]=np.nan_to_num(C[:,1:]/C[:,:-1]-1)
piv=[i for i in range(10,N-10) if vl[i]==vl[i-10:i+11].min()]
def dd60(i): return vc[i]/vc[max(0,i-59):i+1].max()-1
def sup(i,z):   # đang ở vùng đáy cũ (đã xác nhận ≥10 phiên trước, trong 300 phiên), lệch ≤ z
    return any(abs(vc[i]/vl[p]-1)<=z for p in piv if i-300<=p<=i-20)
def rsi(i,n=14):
    r=np.diff(vc[i-n:i+1]); u=r[r>0].sum(); g=-r[r<0].sum(); return 100*u/(u+g) if u+g else 50
SG={'rơi 8% từ đỉnh':lambda i:dd60(i)<=-.08,'rơi 12%':lambda i:dd60(i)<=-.12,'rơi 15%':lambda i:dd60(i)<=-.15,
 'rơi 8% + đáy cũ':lambda i:dd60(i)<=-.08 and sup(i,.015),'rơi 12% + đáy cũ':lambda i:dd60(i)<=-.12 and sup(i,.015),'rơi 12% + đáy cũ + bật 1%':lambda i:min(dd60(i-1),dd60(i))<=-.12 and (sup(i,.02) or sup(i-1,.02)) and vr[i]>=.01,
 'rơi 12% + bật 1,5%':lambda i:dd60(i-1)<=-.12 and vr[i]>=.015,'RSI<25':lambda i:rsi(i)<25,'10 phiên -8%':lambda i:vc[i]/vc[i-10]-1<=-.08,'10 phiên -8% + bật':lambda i:min(vc[i-1]/vc[i-11]-1,vc[i-2]/vc[i-12]-1)<=-.08 and vr[i]>=.01}
def pick(i,how,n):
    if how=='tam ma': k=[Z2[s] for s in ('VCB','VPB','VHM','MSN','GEX','SSI','VIX','VCI') if s in Z2]
    else:
        k=[j for j in np.where(lq[:,i]>=5)[0] if C[j,i-120]==C[j,i-120] and not bad(S[j],D[i])]
        if how=='nhạy': k=sorted(k,key=lambda j:-lq[j,i])[:40]; v=vr[i-119:i+1]; k.sort(key=lambda j:-np.cov(Rr[j,i-119:i+1],v)[0,1])
        else: k.sort(key=lambda j:C[j,i]/C[j,i-20])
    return [j for j in k if O[j,i+1]>0 and V[j,i+1]>0 and not(H[j,i+1]==L[j,i+1] and O[j,i+1]>C[j,i])][:n]
def mkp(sg,how,HD,tg,n=8,tot=.2,gap=20):
    out=[];inf=[];nx=0
    for i in range(Y0,N-3):
        if i<nx or not SG[sg](i): continue
        nx=i+gap; pk=pick(i,how,n); e=min(i+1+HD,N-1)
        if tg:
            for t in range(i+4,e+1):
                if vc[t]/vc[i]-1>=tg: e=t;break
        rs=[]
        for j in pk:
            x={};p=b0=O[j,i+1]
            for t in range(i+1,e+1): x[D[t]]=C[j,t]/p-1;p=C[j,t]
            out.append(dict(b=D[i],s=S[j],w=tot/max(1,len(pk)),liq=float(lq[j,i]),d0=D[i+1],e=D[e],x=x)); rs.append(p/b0-1)
        if rs: inf.append((D[i][2:7],round(float(np.mean(rs))*100-1.5,1)))
    return out,inf
BASE=LN+CQ+cst(Q0)
def job(a):
    sg,how,HD,tg=a; o,inf=mkp(sg,how,HD,tg); A=[r for d,r in inf if d<'22'];B=[r for d,r in inf if d>='22']
    return a,len(A),round(float(np.mean(A or [0])),1),len(B),round(float(np.mean(B or [0])),1),run('QFnopre',LN+CQ+cst(o),1,'them'),run('QFnopre',BASE+cst(o),1,'them'),inf
if __name__=='__main__':
    print('máy hiện tại',f(run('QFnopre',BASE,1,'them')),'| không có mua lúc sập',f(run('QFnopre',LN+CQ,1,'them')))
    G=[(s,h,15,None) for s in SG for h in ('nhạy','rơi mạnh','tam ma')]+[(s,'nhạy',10,.06) for s in SG]
    with Pool(4) as p: Rz=p.map(job,G,2)
    for a,na,ma_,nb,mb,r1,r2,inf in Rz: print(f'{a[0]:27s}{a[1]:9s}{a[2]}p {str(a[3] or ""):5s}16–21 {na:2d} đợt {ma_:+5.1f} | 22+ {nb:2d} đợt {mb:+5.1f} | thay {f(r1)} | cộng thêm {f(r2)}')
    for a,*_,inf in Rz:
        if a[1]=='nhạy' and 'đáy cũ' in a[0]: print(a,inf)
    i=N-1; print('nay',D[i],round(vc[i]),'từ đỉnh 60p',round(dd60(i)*100,1),'RSI',round(rsi(i)),'10p',round((vc[i]/vc[i-10]-1)*100,1),'đáy cũ gần:',[(D[p],round(vl[p])) for p in piv if i-400<=p and vl[p]<1700])
