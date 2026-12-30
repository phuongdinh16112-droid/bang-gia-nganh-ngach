import sys,random
W_=sys.argv[1];exec(open('sapf.py').read().split("\nif __name__=='__main__':\n    for i,v")[0])
G2=(('PP1',.2),('S6',.2));M00=list(M)
def setev(seed=None,pr_=0,maxs=None):
    rn=random.Random(seed)
    for i,v in A00.items():
        o=[(q,p) for q,p in v if q!='SAP' or p['s'] in sy and FL['bo giam>3'](*r_(p['s'],i))]
        if pr_: o=[x for x in o if rn.random()>=pr_]
        A0[i]=o
    M[:]=[p for p in M00 if not pr_ or rn.random()>=pr_]
def jc(a):
    n,k,sd,pr_,new=a
    setev(sd,pr_) if new else [A0.__setitem__(i,list(v)) for i,v in A00.items()]
    SLX[0]=dict(G2) if new else {};SLX[1]=1;SLN[0]=0;PL.log=[];r=j((B,k,.05,'n1'));o=LAST
    mo={}
    for d,x in o: mo[d[:7]]=x
    m=list(mo.values());rm=[(b/a-1)*100 for a,b in zip([1]+m,m)];p=0;w=0
    for d,x in o: p=max(p,x)
    dl=[(b[1]/a[1]-1)*100 for a,b in zip(o,o[1:])]
    ov=None
    if n in('moi','goc'):
        D_=collections.defaultdict(lambda:collections.defaultdict(float));eq=dict(o)
        for h in PL.log:
            i=h.get('i',IX[h['t'][0]] if h['k']=='PP1' else None)
            for q in range(i,h['e']): D_[Dl[q]][h['s']]+=h['c']/eq[Dl[i]]
        ov=sorted(((round(w*100,1),s,d) for d,z in D_.items() for s,w in z.items()),reverse=True);seen=set();ov=[x for x in ov if not(x[1] in seen or seen.add(x[1]))][:6]
    return a,r[3],r[4],SLN[0],(round(np.mean(rm),2),round(min(rm),1),sum(x<0 for x in rm),len(rm),round(min(dl),1)),ov
S=[('goc',{},None,0,0),('moi',{},None,0,1),('truot',SLP,None,0,1),('300tr',dict(cap0=.3),None,0,1),('500tr',dict(cap0=.5),None,0,1),('2ty',dict(cap0=2.),None,0,1),('tien ve T+2',dict(settle=2),None,0,1),('khong luot',dict(surf=None),None,0,1)] if W_=='1' else [(f'lo 15% lenh #{s}',{},s,.15,1) for s in range(6)]+[(f'lo 30% lenh #{s}',{},s,.3,1) for s in range(4)]+[('2ty+truot',dict(SLP,cap0=2.),None,0,1),('truot+T2',dict(SLP,settle=2),None,0,1)]
if __name__=='__main__':
    with Pool(4) as p:
        for a,f,y,n,m,ov in p.imap(jc,S,1): print(a[0],'16-21 %.1f/%.1f | 22+ %.1f/%.1f | ca %.1f/%.1f'%tuple(f),'cat',n,[round(z,1) for z in y],'thang TB/xau nhat/so am',m,ov or '',flush=True)
