import random
_t=open('so8.py').read()
_t=_t.replace("""assert _s.count(_a)==1""","""assert _s.count(_a)==1
_y="am=(min(max(0,min(1-pp,LNC))*p['w'],cap,room) if byw else min(room/len(B),cap))*eq;";assert _s.count(_y)==1
_s=_s.replace(_y,"cp_=cap*(CAPX[0](p,i) if CAPX[0] else 1);rm_=max(0,min(1-pp,LNC)-sum(h['v'] for h in pos if h['k']=='LN')/eq);am=(min(max(0,min(1-pp,LNC))*max(p['w'],1/max(1,NTOT(p,i))),cp_,rm_) if byw else min(room/len(B),cp_))*eq;")""");CAPX=[None]
from collections import defaultdict
def NTOT(p,i): return nn(p,i) if CAPX[0] else 1e9
exec(_t[:_t.index("\nG=[('GOC'")])
B9={**NEW,'LNC':.9};f3=lambda o:[float(z) for x in three(o) for z in x]
ent=defaultdict(list)
for p in LN: ent[p['b']].append(IX[min(p['x'])]-1)
nn=lambda p,i:sum(e<=i for e in ent[p['b']])
def cx(m,a): return lambda p,i:a if nn(p,i)>=m else 1
A_=dict(LNC=1.,c=(5,1.2));P25=dict(lo=.25);P0=dict(lo=0)
def go(k,**e):
    k={**k,**e};c=k.pop('c',None);CAPX[0]=cx(*c) if c else None
    return so(**{**B9,**k})[0]
G=[('GOC',{}),('ro 100%',dict(LNC=1.))]
G+=[(f'>={m} ma: {15*a:.0f}%/ma, ro {l:.0%}',dict(LNC=l,c=(m,a))) for m in(4,5,6) for a in(1.133,1.2,1.333,1.667) for l in(.9,1.)]
G+=[(f'PP1 yeu {12.5*l:.1f}%',dict(lo=l)) for l in(0,.125,.25,.375)]
G+=[(f'GOP >=5:18% ro100 + PP1 yeu {12.5*l:.1f}%',dict(A_,lo=l)) for l in(0,.25)]+[('GOP ro100 + PP1 yeu 3,1%',dict(LNC=1.,lo=.25)),('GOP ro100 + PP1 yeu 0',dict(LNC=1.,lo=0))]
C3=[('GOC',{}),('A >=5:18% ro100',A_),('A+PP1 yeu 3,1%',{**A_,**P25}),('A+PP1 yeu 0',{**A_,**P0}),('chi PP1 yeu 0',P0)]
CP=[('300tr',dict(cap0=.3)),('500tr',dict(cap0=.5)),('2ty',dict(cap0=2.))]
T=[('g',i) for i in range(len(G))]+[('c',i,j) for i in range(3) for j in range(len(C3))]+[('r',s) for s in range(60)]+[('y',j) for j in range(len(C3))]
def J(a):
    a=T[a]
    if a[0]=='g': n,k=G[a[1]];return n,f3(go(k))+f3(go(k,**SLP))
    if a[0]=='c': return CP[a[1]][0]+' '+C3[a[2]][0],f3(go(C3[a[2]][1],**CP[a[1]][1]))
    if a[0]=='y': return C3[a[1]][0],list(yr(go(C3[a[1]][1])).values())
    r=random.Random(a[1]);dr={id(p) for p in r.sample(LN,25)};return [f3(go(k,drop=dr)) for _,k in C3]
if __name__=='__main__':
    with Pool(4) as p: R=p.map(J,range(len(T)),2)
    b=np.array(R[0][1])
    for t,r in zip(T,R):
        if t[0]=='g':
            v=np.array(r[1]);ok_=all(v[[0,2,6,8]]>=b[[0,2,6,8]]-.05) and all(v[[1,3,7,9]]>=b[[1,3,7,9]]-.3)
            print('**' if ok_ and r[0]!='GOC' else '  ',f'{r[0]:40s}','%.1f/%.1f %.1f/%.1f %.1f/%.1f | truot %.1f/%.1f %.1f/%.1f %.1f/%.1f'%tuple(v))
        elif t[0] in 'cy': print(f'  {r[0]:28s}',r[1])
    Z=np.array([r for t,r in zip(T,R) if t[0]=='r'])
    for j,(n,_) in enumerate(C3): print(f'rut 20% x60 {n:20s}',Z[:,j].mean(0).round(1),'hon lai 16-21/22+/ca',(Z[:,j][:,[0,2,4]]>=Z[:,0][:,[0,2,4]]).mean(0).round(2),'sut ca ky sau hon >0,5:',(Z[:,j,5]<Z[:,0,5]-.5).mean().round(2))
    print('von dung',{k:round(float(v),2) for k,v in so(**B9)[1].items() if k in('von','pp1','pp1het')})
