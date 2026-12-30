import pickle,numpy as np,json,warnings,sys; warnings.filterwarnings('ignore')
Z=pickle.load(open('diem.pkl','rb')); S,C,lq,MI,D=[Z[k] for k in ('S','C','lq','MI','D')]; N=len(D); A=Z['A']
O=np.array([A[s][0] for s in S]); H=np.array([A[s][1] for s in S]); L=np.array([A[s][2] for s in S]); V=np.array([np.nan_to_num(A[s][4]) for s in S])
Y0=next(i for i,d in enumerate(D) if d>='2016-01-01'); MAX=np.array([np.maximum.accumulate(c) for c in np.nan_to_num(C)])
def ev(W,X,b):
    e=[];nx=0;arm=False
    for i in range(Y0,N-3):
        r=MI[i]/MI[i-W]-1
        if r<=X: arm=True
        if arm and i>=nx and (MI[i]/MI[i-1]-1>=b if b else r<=X): e.append(i);nx=i+20;arm=False
        elif r>-.02: arm=False
    return e
def build(W,X,b,n,HD,LQ,how,tot,stop=None):
    out=[];info=[]
    for i in ev(W,X,b):
        k=[j for j in np.where(lq[:,i]>=LQ)[0] if C[j,i]==C[j,i] and C[j,i-20]==C[j,i-20]]
        key={'rơi':lambda j:C[j,i]/C[j,i-20],'khoẻ':lambda j:-(C[j,i]/C[j,i-126]) if C[j,i-126]==C[j,i-126] else 9,'lớn':lambda j:-lq[j,i]}[how]
        k.sort(key=key); pk=[]
        for j in k:
            if not(O[j,i+1]>0) or V[j,i+1]==0 or (H[j,i+1]==L[j,i+1]): continue   # trần/sàn trắng: bỏ
            pk.append(j)
            if len(pk)==n: break
        rs=[]
        for j in pk:
            x={};p=O[j,i+1];b0=p;e=min(i+1+HD,N-1)
            for t in range(i+1,e+1): x[D[t]]=C[j,t]/p-1;p=C[j,t]
            t=e
            while t+1<N and (V[j,t]==0 or (H[j,t]==L[j,t] and C[j,t]<C[j,t-1])): t+=1;x[D[t]]=C[j,t]/p-1;p=C[j,t]   # sàn trắng: chưa bán được
            out.append(dict(b=D[i],s=S[j],w=tot/n,liq=float(lq[j,i]),d0=D[i+1],e=D[t],x=x)); rs.append(p/b0-1)
        info.append((D[i][2:],round(np.mean(rs)*100-1.3,1)))
    return out,info
LN=json.load(open('bn1/lq/xx_capold.json')); J=[]
base=dict(W=10,X=-.12,b=.015,n=10,HD=20,LQ=5,how='rơi',tot=.3)
V_={'goc':{}, 'W10X10':dict(X=-.10),'W10X8':dict(X=-.08),'W20X12':dict(W=20),'W20X15':dict(W=20,X=-.15),'mua_ngay':dict(b=0),'bat1':dict(b=.01),'bat2':dict(b=.02),'cam10':dict(HD=10),'cam30':dict(HD=30),'n5':dict(n=5),'n20':dict(n=20),'lq2':dict(LQ=2),'lq20':dict(LQ=20),'khoe':dict(how='khoẻ'),'lon':dict(how='lớn'),'lonn5':dict(how='lớn',n=5),'tot50':dict(tot=.5),'tot20':dict(tot=.2)}
for t,k in V_.items():
    o,inf=build(**{**base,**k}); json.dump(LN+o,open(f'bn1/hg/{t}.json','w'))
    a=[r for d,r in inf if d<'22']; b=[r for d,r in inf if d>='22']; print(f'{t:9s} 16–21 {len(a)} đợt TB {np.mean(a):+.1f} | 22+ {len(b)} đợt TB {np.mean(b):+.1f}',inf if t in('goc','lon') else '')
