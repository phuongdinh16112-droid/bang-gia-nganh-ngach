_s=open('so6b.py').read(); exec(_s[:_s.index("\nif __name__=='__main__'")])
NEW=dict(settle=2,cap=.15,LNC=.7,lo=.5,byw=True);SLP=dict(BC=.0115,SC_=.0135,ppx=.01,sfs=.005)
hi=lambda p,i: pr(p['s'],i)/float(np.nanmax(C[sy[p['s']],max(0,i-250):i+1]))
mom=lambda p,i,n: pr(p['s'],i)/pr(p['s'],i-n)-1
G=[('GOC',{})]
G+=[(f'chot loi +{int(x*100)}%',dict(ex=('tp',x))) for x in(.2,.3,.4,.6)]+[(f'cat lo -{int(x*100)}%',dict(ex=('sl',x))) for x in(.08,.12,.15,.2)]
G+=[(f'khoa lai: lai >{int(a*100)} roi lui {int(b*100)}',dict(ex=('tr',a,b))) for a in(.15,.3) for b in(.08,.12,.15)]+[(f'lo va duoi TB{n}',dict(ex=('ma',n))) for n in(20,50)]
G+=[(f'cam tiep {k} phien neu tren TB{n}, lai>{int(m*100)}',dict(ext=(k,n,m))) for k in(10,20) for n in(10,20) for m in(0,.1,.2)]
G+=[(f'LN nua von khi VNI duoi TB{n}',dict(lnwk=.5,lnma=n)) for n in(20,50,100,200)]
G+=[(f'mua sap {int(x*100)}% tien ranh',dict(stot=x)) for x in(0,.1,.3,.4,.5)]
G+=[('PP1 bo khi yeu',dict(lo=0)),('PP1 bo han',dict(ppf=lambda t,i,w:False)),*[(f'PP1 chi co tuc >={y}%',dict(ppf=lambda t,i,w,y=y:t[5]>=y)) for y in(6,7,8,10)]]
G+=[('luot ca CQ+sap',dict(sfks=('LN','SAP','CQ'))),('luot gap 1,5',dict(part=1.5)),('luot gap 2',dict(part=2.)),('luot nua',dict(part=.5))]
G+=[(f'cuoi quy {int(x*100)}%/ma',dict(cqw=x)) for x in(.075,.1)]
G+=[(f'LN bo ma cach dinh nam > {int(x*100)}%',dict(wt=lambda p,i,x=x:float(hi(p,i)>=1-x))) for x in(.1,.15,.2,.25)]
G+=[(f'LN bo ma da tang >{int(x*100)}% trong {n} phien',dict(wt=lambda p,i,x=x,n=n:float(mom(p,i,n)<=x))) for n in(20,60) for x in(.2,.3,.5)]
G+=[(f'LN chi ma tren TB{n}',dict(wt=lambda p,i,n=n:float(pr(p['s'],i)>=np.mean(C[sy[p['s']],i-n+1:i+1])))) for n in(20,50,100)]
G+=[(f'LN tran {c}, ro {l}',dict(cap=c,LNC=l)) for c,l in((.175,.8),(.2,.7),(.2,.8),(.15,.8),(.15,.9),(.25,.8))]
G+=[(f'gui tien ranh lai {r*100:.1f}%/nam',dict(rate=r)) for r in(.02,.04)]
def job(k):
    n,a=G[k];return n,three(so(**{**NEW,**a})[0]),three(so(**{**NEW,**SLP,**a})[0])
if __name__=='__main__':
    with Pool(4) as p: R=p.map(job,range(len(G)),1)
    f=lambda c:' '.join('%.1f/%.1f'%tuple(map(float,z)) for z in c);b=[[float(v) for z in c for v in z] for c in R[0][1:]]
    for n,a,s in R:
        v=[[float(q) for z in c for q in z] for c in(a,s)]
        okk=all(v[q][0]>=b[q][0] and v[q][2]>=b[q][2] and v[q][1]>=b[q][1]-.3 and v[q][3]>=b[q][3]-.3 for q in(0,1))
        print('**' if okk and n!='GOC' else '  ',f'{n:46s}',f(a),'| truot nang',f(s))
