import json,sys; exec(open('hoang2.py').read().split("LN=json.load")[0]); import nguyco as R, collections, os
os.makedirs('bn1/gk',exist_ok=True)
FE={'xx_capold':(.0065,.0085),'cap_a':(.005,.006),'y_c':(.0115,.0135)}
no=lambda s,d:False; f1=lambda s,d:R.co(s,d,2) or R.lo2(s,d); f2=lambda s,d:R.co(s,d,1) or R.lo2(s,d); f3=lambda s,d:R.co(s,d,1) or R.lo(s,d)
def bd(W,X,b,n,HD,LQ,tot,bad):
    out=[];info=[]
    for i in ev(W,X,b):
        k=[j for j in np.where(lq[:,i]>=LQ)[0] if C[j,i-20]==C[j,i-20]]; k.sort(key=lambda j:C[j,i]/C[j,i-20]); pk=[]
        for j in k:
            if not(O[j,i+1]>0) or V[j,i+1]==0 or H[j,i+1]==L[j,i+1] or bad(S[j],D[i]): continue
            pk.append(j)
            if len(pk)==n: break
        rs=[]
        for j in pk:
            x={};p=b0=O[j,i+1];e=min(i+1+HD,N-1)
            for t in range(i+1,e+1): x[D[t]]=C[j,t]/p-1;p=C[j,t]
            t=e
            while t+1<N and (V[j,t]==0 or (H[j,t]==L[j,t] and C[j,t]<C[j,t-1])): t+=1;x[D[t]]=C[j,t]/p-1;p=C[j,t]
            out.append(dict(b=D[i],s=S[j],w=tot/n,liq=float(lq[j,i]),d0=D[i+1],e=D[t],x=x)); rs.append(p/b0-1)
        info.append((D[i][2:7],round(float(np.mean(rs))*100-1.5,1),' '.join(S[j] for j in pk)))
    return out,info
for bt,bad in (('khong',no),('nang',f1),('nhe',f2),('nhe+lo',f3)):
  LNs={ln:[p for p in json.load(open(f'bn1/vao2/{ln}@dinh30@0.json')) if not bad(p['s'],p['b'])] for ln in FE}; print(bt,'LN còn',len(LNs['xx_capold']))
  for t,k in {'0':None,'c15':{},'c10':dict(HD=10),'c20':dict(HD=20),'X10':dict(X=-.10),'X8':dict(X=-.08),'W20':dict(W=20),'n5':dict(n=5),'n20':dict(n=20),'t30':dict(tot=.3),'ngay':dict(b=0)}.items():
    o,inf=bd(**{**dict(W=10,X=-.12,b=.015,n=10,HD=15,LQ=5,tot=.2,bad=bad),**k}) if k is not None else ([],[])
    if t=='c15': print(bt,*[z[:2] if bt!='co+lo' else z for z in inf])
    for ln,(cb,cs) in FE.items():
        q=[]
        for p in o:
            x=dict(p['x']); d=sorted(x); x[d[0]]=(1+x[d[0]])/(1+cb)-1; x[d[-1]]=(1+x[d[-1]])*(1-cs)-1; q.append(dict(p,x=x))
        json.dump(LNs[ln]+q,open(f'bn1/gk/{ln}@{bt}@{t}.json','w'))
import sys
