# So tai khoan doc lap: tien mat + tung vi the, mua xong giu (khong can lai ty trong), phi/thue/truot tung lenh, tien ban cho ve
_s=open('luot8.py').read(); exec(_s[:_s.index("\nif __name__=='__main__'")])
T16=json.load(open('bn1/t16_QFnopre.json'));W16=json.load(open('bn1/t16_QFnopre.json.w'))
BC,SC_=.0065,.0085      # mua / ban: phi+thue+truot nhu ban kiem dinh
I0=IX[[d for d in Dl if d>='2016'][0]];I1=N-1
def pr(s,i):
    j=sy[s];k=i
    while k>0 and not C[j,k]>0: k-=1
    return float(C[j,k])
EV=collections.defaultdict(list)
for t in T16: EV[IX[t[0]]].append(('PP1',t))
for p in LN+CQ+OLD:
    ds=sorted(p['x']);a=IX[ds[0]];k='SAP' if p.get('k')=='S' else 'LN' if any(p is q for q in LN) else 'CQ'
    EV[a if k=='SAP' else a-1].append((k,p))
def so(cap=.125,LNC=.5,lo=1,surf=(.06,.08,10),settle=0,cap0=1.0,trace=None,res=0,part=1.0,byw=False,BC=BC,SC_=SC_,ppx=0,drop=(),sfs=0,ex=None,ext=None,lnwk=1,lnma=50,stot=.2,sapf=None,ppf=None,cqw=.05,surf2=None,sfks=('LN',),wt=None,rate=0):
    cash=cap0;pk={};due=[];pos=[];eq=cap0;out=[];st=collections.Counter();mn=1;peakw=0;trs=[]
    def recv(i,amt):
        nonlocal cash
        if settle: due.append((i+settle,amt))
        else: cash+=amt
    for i in range(I0,I1+1):
        d=Dl[i];cash*=1+rate/250
        for z in [z for z in due if z[0]<=i]: cash+=z[1];due.remove(z)
        ev=EV.get(i,[])
        # 1. dau phien: mua luc sap (gia mo cua)
        S=[p for k,p in ev if k=='SAP']
        if S:
            pp=sum(h['v'] for h in pos if h['k']=='PP1');idle=max(0,1-pp/eq);used=sum(h['v'] for h in pos if h['k']!='PP1')/eq
            tot=max(0,min(stot*idle,idle-used))*eq*(sapf(i) if sapf else 1)
            for p in S:
                am=min(tot/len(S),.1*p['liq'],max(cash,0));j=sy[p['s']];o=O[j,i]
                if am>0 and o>0: cash-=am;pos.append(dict(k='SAP',s=p['s'],i=i,liq=p['liq'],q=am*(1-BC)/o,e=IX[max(p['x'])],v=am,c=am))
        # 2. mua PP1 trong phien
        wk=vc[i-1]<vma[50][i-1]
        for k,t in ev:
            if k!='PP1' or (ppf and not ppf(t,i,wk)): continue
            want=W16[t[2]+'|'+t[0]]*(lo if wk else 1)*eq;am=min(want,max(cash,0));st['pp1']+=1;st['pp1thieu']+=am<want*.9;st['pp1het']+=am<want*.2
            if am>0: cash-=am;pos.append(dict(k='PP1',s=t[2],t=t,e=IX[t[1]],v=am,c=am))
        # 3. luot phan mua them
        if surf:
            dn_,up_,mx_=surf
            for h in pos:
                if h['k'] not in sfks: continue
                j=sy[h['s']];a=h.get('a')
                if a and i>a['i'] and not a.get('x'):
                    tg=a['g']*(1+up_)
                    if ok(j,i) and H[j,i]>=tg*(1+EP): w=max(tg,O[j,i])*(1-TX-FE-sfs);recv(i,a['q']*w);trs.append(w/a['g']-1);h['a']=None;h['free']=i+3
                elif not a and i>=h['i']+3 and i>=h.get('free',0) and i<h['e']-1 and ok(j,i):
                    lm=C[j,i-1]*(1-dn_)
                    if C[j,i-1]>0 and L[j,i]<=lm*(1-EP):
                        g=min(lm,O[j,i])*(1+FE+sfs);am=min(h['v']*part,.1*h['liq'],max(cash-res*eq,0))
                        if am>.002*eq: cash-=am;h['a']=dict(i=i,g=g,q=am/g,by=min(i+mx_,h['e']-1));st['luot']+=1
        # 4. cuoi phien: ban
        for h in list(pos):
            a=h.get('a');j=sy.get(h['s'])
            if a and i>=a['by']:
                c=pr(h['s'],i)
                if C[j,i]/C[j,i-1]-1<=-(BD(h['s'])-.008) and i+1<N: c=min(c,O[j,i+1])
                w=c*(1-SL-sfs)*(1-TX-FE);recv(i,a['q']*w);trs.append(w/a['g']-1);h['a']=None;h['free']=i+3
            if h['k']=='LN' and i>h['i'] and not h.get('done'):
                c=pr(h['s'],i);b=h['b0'];h['m']=max(h.get('m',b),c)
                if ex and i>=h['i']+3 and i<h['e'] and ((ex[0]=='tp' and c>=b*(1+ex[1])) or (ex[0]=='sl' and c<=b*(1-ex[1])) or (ex[0]=='tr' and h['m']>=b*(1+ex[1]) and c<=h['m']*(1-ex[2])) or (ex[0]=='ma' and c<float(np.mean(C[j,i-ex[1]+1:i+1])) and c<b)): h['e']=i
                if ext and i>=h['e'] and i<h['e0']+ext[0] and i<N-2 and not (ex and h['e']<h['e0']) and c>float(np.mean(C[j,i-ext[1]+1:i+1])) and c>b*(1+ext[2]): h['e']=i+1
            if i>=h['e']:
                if h['k']=='PP1': am=h['c']*(1+h['t'][3]-ppx)
                else: am=h['q']*pr(h['s'],i)*(1-SC_)
                recv(i,am);pos.remove(h)
                if h.get('a'):
                    a=h['a'];w=pr(h['s'],i)*(1-SL-sfs)*(1-TX-FE);recv(i,a['q']*w);trs.append(w/a['g']-1);h['a']=None;st['lai'+h['k']]+=(am-h['c'])/eq*100
        def val():
            s=cash+sum(z[1] for z in due)
            for h in pos:
                if h['k']=='PP1': j=sy.get(h['s']);h['v']=h['c']*(pr(h['s'],i)/1000/h['t'][7] if j is not None and h['t'][7] else 1)
                else: h['v']=h['q']*pr(h['s'],i)
                a=h.get('a');s+=h['v']+(a['q']*pr(h['s'],i) if a else 0)
            return s
        eq=val()
        # 5. cuoi phien: mua LN, CQ (gia dong cua)
        B=[p for k,p in ev if k=='LN' and id(p) not in drop]
        if B:
            pp=sum(h['v'] for h in pos if h['k']=='PP1')/eq;ln=sum(h['v'] for h in pos if h['k']=='LN')/eq;room=max(0,min(1-pp,LNC)-ln)
            wl_=lnwk if vc[i]<vma[lnma][i] else 1
            for p in B:
                am=(min(max(0,min(1-pp,LNC))*p['w'],cap,room) if byw else min(room/len(B),cap))*eq;am=min(am*wl_*(wt(p,i) if wt else 1),.1*p['liq'],max(cash,0));c=pr(p['s'],i)
                if am>0: cash-=am;pos.append(dict(k='LN',s=p['s'],q=am*(1-BC)/c,e=IX[max(p['x'])],e0=IX[max(p['x'])],b0=c,v=am,c=am,i=i,liq=p['liq']))
        for k,p in ev:
            if k=='CQ':
                am=min(cqw*eq,.1*p['liq'],max(cash,0));c=pr(p['s'],i)
                if am>0: cash-=am;pos.append(dict(k='CQ',s=p['s'],i=i,liq=p['liq'],q=am*(1-BC)/c,e=IX[max(p['x'])],v=am,c=am))
        eq=val();out.append((d,eq/cap0));mn=min(mn,cash/eq);w=(eq-cash-sum(z[1] for z in due))/eq;peakw=max(peakw,w);st['von']+=w/(I1-I0+1)
    if trace is not None: trace.update(out=out,trs=trs)
    return out,st,mn,peakw
def job(a):
    n,kw=a;o,st,mn,pk=so(**kw);return n,FMT(o),yr(o),{k:round(float(v),2) for k,v in st.items()},round(mn,4),round(pk,2)
CFG=[('A cu, khong luot',dict(surf=None)),('B dang chay (luot)',dict()),('C chia von moi, khong luot',dict(cap=.15,LNC=.7,lo=.5,surf=None)),('D chia von moi + luot',dict(cap=.15,LNC=.7,lo=.5)),('E LN15/60+PP1 yeu+luot',dict(cap=.15,LNC=.6,lo=.5)),('F LN12,5/50+PP1 yeu+luot',dict(lo=.5)),('G LN15/70, PP1 giu 12,5+luot',dict(cap=.15,LNC=.7))]
if __name__=='__main__':
    G=[(n+f' | tien ve T+{s}',dict(k,settle=s)) for n,k in CFG for s in(0,2)]+[(f'{n} | von {c}',dict(k,settle=2,cap0=c)) for n,k in(CFG[1],CFG[3],CFG[4]) for c in(.3,.5)]
    with Pool(4) as p:
        for r in p.map(job,G,1): print(r[0],'|',r[1],'|',{k:v for k,v in r[3].items()},'tien thap nhat',r[4],'von max',r[5]);print('     ',list(r[2].values()))
