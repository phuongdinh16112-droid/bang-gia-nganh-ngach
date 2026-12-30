import sys
P_=sys.argv[1]
exec(open('kb9.py').read().split("\nS=[(")[0].replace("W_=sys.argv[1];","").replace("open('sapf.py')","open('sapf_n.py')"))
AL=('PP1','LN','S6','SAP','CQ','DD')
def run(a):
    n,sl,m,k=a;setev();SLX[0]=dict(sl);SLX[1]=m;SLN[0]=0;del SLN[1:];PL.log=[]
    r=j((B,dict(k),.05,'n1'));LG=[dict(h) for h in PL.log];R=[];K=collections.Counter()
    for h in LG:
        z=[c for c in SLN[1:] if c[0]==h['s'] and c[1]==h['k'] and (c[3]==h['t'][0] if h['k']=='PP1' else c[2]==h.get('i'))]
        g=h.get('g') if h.get('g') in('S6','DD') else h['k'];K[g]+=1
        if z: x=z[0][5]/z[0][6]*.996-1
        elif h['k']=='PP1': x=h['t'][3]
        else: x=pr(h['s'],min(h['e'],N-1))*.996/(h['c']/h['q'])-1 if h['q'] else 0
        R.append((float(x)*100,h['s'],g))
    v=[x[0] for x in R]
    pk=0;w=(0,'','');pd=''
    for d_,x_ in LAST:   # DDW: doan sut sau nhat
        if x_>pk: pk=x_;pd=d_
        if x_/pk-1<w[0]: w=(round(x_/pk-1,3),pd,d_)
    return n,r[3],r[4],SLN[0],len(v),sum(x<=-10 for x in v),sum(x<=-20 for x in v),min(R),dict(K),w
def al(x,g=AL): return tuple((q,x) for q in g)
S=[('dang dung',G2,1,{})]
if P_=='1': S+=[(f'tat ca {int(x*100)}% '+('ATC cung ngay' if m==0 else 'hom sau'),al(x),m,{}) for x in(.05,.07,.10,.12,.15,.20) for m in(0,1)]
if P_=='2': S+=[(f'rieng {g} {int(x*100)}%',tuple(dict(G2,**{g:x}).items()),1,{}) for g in AL for x in(.10,.15)]
if P_=='3': S=[('yeu bo PP1',G2,1,dict(lo=0.)),('yeu bo PP1, truot',G2,1,dict(SLP,lo=0.)),('dang dung, truot',G2,1,SLP)]+[(f'yeu bo PP1 + tat ca {int(x*100)}%',al(x),m,dict(lo=0.)) for x in(.10,.15) for m in(0,1)]+[('tat ca 10% truot',al(.1),0,SLP),('tat ca 15% truot',al(.15),0,SLP),('khong cat gi',(),1,{}),('khong cat, bo PP1 yeu',(),1,dict(lo=0.))]
if __name__=='__main__':
    with Pool(4) as p:
        for r in p.imap(run,S,1): print('%-32s'%r[0],'16-21 %.1f/%.1f | 22+ %.1f/%.1f | ca %.1f/%.1f'%tuple(r[1]),'cat',r[3],'| lenh %d, lo>=10%%: %d, >=20%%: %d, nang nhat %.1f %s %s'%(r[4],r[5],r[6],*r[7]),[round(float(z),1) for z in r[2]],r[8] if 'bo PP1' in r[0] or r[0]=='dang dung' else '',flush=True)
