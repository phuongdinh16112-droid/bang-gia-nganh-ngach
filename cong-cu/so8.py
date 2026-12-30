_s=open('so6b.py').read(); _s=_s[:_s.index("\nif __name__=='__main__'")]
_a="min(h['v']*part,"; assert _s.count(_a)==1
exec(_s.replace(_a,"min(h['v']*(part(i,h) if callable(part) else part),"))
exec(open('so6.py').read().split("G=[('GOC'")[0].split("NEW=")[1].join(['NEW=','']) )
_n=__name__; __name__='x'; exec(open('lnf.py').read().split("if __name__")[0]); __name__=_n
FF=F; cp=lambda p:(FF.get((p['b'],p['s'])) or {}).get('cp'); g=lambda p,k:(FF.get((p['b'],p['s'])) or {}).get(k)
# do rong: % ma (GTGD TB20 >= 2 ty) tren TB50, tinh den dong cua phien i
CC=np.where(C>0,C,np.nan).astype(float);cs0=np.nancumsum(np.nan_to_num(CC),1)
m50=np.full(C.shape,np.nan);m50[:,49:]=(cs0[:,49:]-np.concatenate([np.zeros((C.shape[0],1)),cs0[:,:-50]],1))/50
val_=np.nan_to_num(CC*V)/1e9;c2=np.cumsum(val_,1);v20=np.zeros(C.shape);v20[:,20:]=(c2[:,20:]-c2[:,:-20])/20
mk_=(v20>=2)&np.isfinite(CC)&np.isfinite(m50);BRD=((CC>m50)&mk_).sum(0)/np.maximum(mk_.sum(0),1)*100
rs=lambda p,i,n: pr(p['s'],i)/pr(p['s'],i-n)-vc[i]/vc[i-n]
b0=IX
dil=lambda p,x=20: cp(p) is not None and cp(p)>x
G=[('GOC',{})]
G+=[(f'pha loang >{x}% -> x{w}; con lai x{u}',dict(wt=lambda p,i,x=x,w=w,u=u:w if dil(p,x) else u)) for x in(10,20,30) for w in(0,.5) for u in(1,1.33)]
G+=[('tat ca x1,33 (doi chung)',dict(wt=lambda p,i:1.33))]
G+=[(f'lai 1 lan >{x}% LNTT -> x.5',dict(wt=lambda p,i,x=x:.5 if (g(p,'mot') or 0)>x else 1)) for x in(40,60)]
G+=[('dong tien KD 4 quy am -> x.5',dict(wt=lambda p,i:.5 if (g(p,'cfo4') or 0)<0 else 1)),('no/von >2 -> x.5',dict(wt=lambda p,i:.5 if (g(p,'de') or 0)>2 else 1))]
G+=[(f'sap: do rong <{b}% -> {hi_}%, con lai {lo_}%',dict(stot=.2,sapf=lambda i,b=b,h=hi_,l=lo_:(h if BRD[i-1]<b else l)/20)) for b in(5,8,12) for hi_,lo_ in((40,20),(50,20),(50,10),(40,0))]
G+=[(f'luot x2 khi {n}, x1 con lai',dict(part=f)) for n,f in(('VNI>TB50',lambda i,h:2 if vc[i-1]>vma[50][i-1] else 1),('VNI<TB50',lambda i,h:1 if vc[i-1]>vma[50][i-1] else 2),('do rong>50',lambda i,h:2 if BRD[i-1]>50 else 1),('do rong<30',lambda i,h:2 if BRD[i-1]<30 else 1))]
G+=[(f'LN ro {l}',dict(LNC=l)) for l in(.8,.9,1.)]
G+=[(f'LN yeu hon VNI {n} phien -> x{w}',dict(wt=lambda p,i,n=n,w=w:w if rs(p,i,n)<0 else 1)) for n in(20,60) for w in(.5,)]+[(f'LN khoe hon VNI {n} phien x1,33 yeu x.67',dict(wt=lambda p,i,n=n:1.33 if rs(p,i,n)>0 else .67)) for n in(20,60)]
G+=[(f'LN do rong<{b} -> x.5',dict(wt=lambda p,i,b=b:.5 if BRD[i]<b else 1)) for b in(25,35)]
base=NEW
def job(k):
    n,a=G[k];return n,three(so(**{**NEW,**a})[0]),three(so(**{**NEW,**SLP,**a})[0])
def show(R):
    f=lambda c:' '.join('%.1f/%.1f'%tuple(map(float,z)) for z in c);b=[[float(v) for z in c for v in z] for c in R[0][1:]]
    for n,a,s in R:
        v=[[float(q) for z in c for q in z] for c in(a,s)]
        okk=all(v[q][0]>=b[q][0] and v[q][2]>=b[q][2] and v[q][1]>=b[q][1]-.3 and v[q][3]>=b[q][3]-.3 for q in(0,1))
        print('**' if okk and n!=R[0][0] else '  ',f'{n:46s}',f(a),'| truot nang',f(s))
if __name__=='__main__':
    print('co so lieu pha loang',sum(cp(p) is not None for p in LN),'/',len(LN),'pha loang>20:',sum(dil(p) for p in LN),'| do rong luc mua sap',[(d,round(float(BRD[IX[d]-1]),1)) for d in sorted({min(p['x']) for p in OLD})])
    with Pool(4) as p: R=p.map(job,range(len(G)),1)
    show(R)
