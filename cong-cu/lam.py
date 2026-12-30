_s=open('strict.py').read(); exec(_s[:_s.index("\nif __name__=='__main__'")])
def sc(P,l):
    out=[[P[0][0],1.0,1,P[0][3]*l]];v=1.0
    for k in range(1,len(P)): v*=1+(P[k][1]/P[k-1][1]-1)*l;out.append([P[k][0],v,1,P[k][3]*l])
    return out
def rr(l,gd=.125,bd=.125,isb=no,acc=1,a_=P1,b_=P2,B=Bx,LNC=.5):
    a=sim2(sc(a_,l),B,acc,gd,bd,isb,0,LNC);c=sim2(sc(b_,l),B,acc,gd,bd,isb,0,LNC)
    lk=[x for x in a if x[0]<'2022'];m=lk[-1][1];n0=[x for x in c if x[0]>='2022'];w=lk+[(d,m*v/n0[0][1]) for d,v in n0]
    return st_(a,'2016','2022'),st_(c,'2022','2027'),st_(w,'2016','2027')
def job(a):
    n,fl,ln,tag,acc,(cb,cs_)=a
    P=json.load(open(f'bn1/lq/{fl}.json')); b0={(p['b'],p['s']) for p in json.load(open(f'bn1/lq/{ln}.json'))}
    X=[p for p in P if (p['b'],p['s']) in b0 and d30(p) and not bad(p['s'],p['b'])]+[p for p in P if (p['b'],p['s']) not in b0 and not bad(p['s'],p['b'])]+cs2(Q0,cb,cs_)
    B=collections.defaultdict(list)
    for p in X:
        for d,x in p['x'].items(): B[d].append((p,x))
    q1=json.load(open(f'bn1/o16_{tag}.full'));q2=json.load(open(f'bn1/o22_{tag}.full'))
    return n,[rr(l,acc=acc,a_=q1,b_=q2,B=B) for l in(1,.75,.5,.25)]
if __name__=='__main__':
    from multiprocessing import Pool
    for l in(1,.75,.6,.5,.4,.25,0): print('PP1 x',l,'(%.1f%%/ma)'%(12.5*l),*rr(l),'| LN 15/7,5',*rr(l,.15,.075,dil(25)))
    with Pool(4) as p:
        for n,r in p.map(job,SET,1): print(n,*['| '+' '.join(str(z) for z in x) for x in r])
