import sys
sys.argv=['x','A'];exec(open('sl_n.py').read().split("\nif __name__=='__main__':\n    P_=")[0])
A00={i:list(v) for i,v in A0.items()}
def r_(s,i): j=sy[s];return C[j,i]/C[j,i-1]-1,C[j,i]/O[j,i]-1 if O[j,i]>0 else 0,C[j,i]/C[j,i-5]-1
FL={'goc':lambda a,b,c:True,'bo san':lambda a,b,c:a>-.06,'bo giam>3':lambda a,b,c:a>-.03,'bo giam':lambda a,b,c:a>=0,'ma xanh':lambda a,b,c:b>=0,'5p>-15':lambda a,b,c:c>-.15,'5p>-20':lambda a,b,c:c>-.20}
_s0=None
def jf(a):
    n,k=a
    for i,v in A00.items():
        A0[i]=[(q,p) for q,p in v if q!='SAP' or p['s'] in sy and FL[n](*r_(p['s'],i))]
    PL.log=[];r=j((B,k,.05,'n1'));bad=sorted((round((pr(h['s'],h['e'])/O[sy[h['s']],h['i']]-1)*100),h['s'],Dl[h['i']][:7]) for h in PL.log if h['k']=='SAP' and 'i' in h)[:5]
    return a,r[3],r[4],sum(h['k']=='SAP' for h in PL.log),bad
if __name__=='__main__':
    for i,v in A00.items():
        S=[p for q,p in v if q=='SAP']
        if S and GR.get(i,-1)>=0: print(Dl[i],[(p['s'],)+tuple(round(float(x)*100) for x in r_(p['s'],i))+(round((pr(p['s'],min(IX[max(p['x'])]+1,N-1))/O[sy[p['s']],i+1]-1)*100),) for p in S])
    with Pool(4) as p:
        for a,f,y,n,b in p.imap(jf,[(n,k) for n in FL for k in({},SLP)],1): print(a[0],'truot' if a[1] else '','16-21 %.1f/%.1f | 22+ %.1f/%.1f | ca %.1f/%.1f'%tuple(f),n,[round(z,1) for z in y[-5:]],b,flush=True)
