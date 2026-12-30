# di theo ma lon dan dat: moi 5 phien, lay K ma tang manh nhat L phien trong nhom GTGD>=LQ ty, tren MA50; giu toi khi ra khoi top 2K hoac thung MA50
import bisect
exec(open("sg4c.py").read().split("\ndef j(a):")[0])
import pickle
def mk():
    Z={}
    for f in os.listdir('ohlc'):
        if len(f)!=8: continue
        s=f[:-5]
        if s not in sy: continue
        q=sorted(json.load(open('ohlc/'+f)))
        if len(q)<300: continue
        k=1e9 if q[-1][4]>500 else 1e6;D={a[0]:a for a in q};c=np.full(len(Dl),np.nan);o=c.copy();v=np.zeros(len(Dl))
        for d,a in D.items():
            if d in IX: c[IX[d]]=a[4];o[IX[d]]=a[1] or a[4];v[IX[d]]=a[4]*a[5]/k
        for i in range(1,len(c)):
            if np.isnan(c[i]): c[i]=c[i-1]
        Z[s]=(c,o,v)
    return Z
Z=mk();S_=sorted(Z);Cc=np.array([Z[s][0] for s in S_]);Oo=np.array([Z[s][1] for s in S_]);Vv=np.array([Z[s][2] for s in S_])
cs=np.cumsum(np.nan_to_num(Vv),1);LQ20=np.zeros_like(cs);LQ20[:,20:]=(cs[:,20:]-cs[:,:-20])/20
cc=np.cumsum(np.nan_to_num(Cc),1);M50=np.full_like(cc,np.nan);M50[:,50:]=(cc[:,50:]-cc[:,:-50])/50
CAP=np.full_like(Cc,np.nan)   # von hoa tai tung ngay: so CP suy tu bao cao gan nhat x gia
_e=collections.defaultdict(list)
for x in json.load(open('ms1.json')):
    if x['pec']<900 and x['core']>0 and x['b'] in IX: _e[x['s']].append((IX[x['b']],x['pec']*x['core']*3.2))
    elif x['pe']<900 and x['b'] in IX: _e[x['s']].append((IX[x['b']],None))
si={s:k for k,s in enumerate(S_)}
for s,L_ in _e.items():
    if s not in si: continue
    k=si[s];L_=sorted(z for z in L_ if z[1])
    for n_,(i,mc) in enumerate(L_):
        e=L_[n_+1][0] if n_+1<len(L_) else len(Dl);p0=Cc[k,i-1]
        if p0>0: CAP[k,i:e]=mc*Cc[k,i:e]/p0
def trades(TOP,L,K,XS,MA,gate,off=0,ev=5):   # TOP ma von hoa lon nhat; manh hon VN-Index XS trong L phien; tren MA
    mm=np.full_like(cc,np.nan);mm[:,MA:]=(cc[:,MA:]-cc[:,:-MA])/MA;H={};o=[]
    for i in range(IX[next(d for d in Dl if d>='2016')],len(Dl)-2):
        for s,(p,a) in list(H.items()):
            p['x'][Dl[i]]=float(Cc[s,i]/(Cc[s,i-1] if i>a else Oo[s,i])-1-(.0065 if i==a else 0))
            if p.get('sell'): p['x'][Dl[i]]=float((Oo[s,i] if Vv[s,i]>0 else Cc[s,i])/Cc[s,i-1]-1-.0085);del p['sell'];o.append(p);del H[s]
        for s,(p,a) in H.items():
            if i>a and Cc[s,i]<mm[s,i]: p['sell']=1
        if (i-off)%ev==0 and len(H)<K and (not gate or vc[i]>=vma[50][i]):
            big=np.argsort(-np.nan_to_num(CAP[:,i]))[:TOP];r=[(Cc[s,i]/Cc[s,i-L]-vc[i]/vc[i-L],s) for s in big if CAP[s,i]>0 and Cc[s,i]>mm[s,i] and LQ20[s,i]>=20]
            for x,s in sorted(r,reverse=True):
                if x<XS or len(H)>=K: break
                if s not in H and Vv[s,i+1]>0 and Oo[s,i+1]/Cc[s,i]-1<.06: H[s]=(dict(s=S_[s],b=Dl[i],liq=float(LQ20[s,i]),x={}),i+1)
    o+=[p for p,a in H.values()];return [p for p in o if len(p['x'])>1]
def j(a):
    global LAG
    nm,k,w,ex=a;LAG=1;HI[0]=1;tr=trades(*nm) if nm else [];tr=[p for p in tr if not(ex=='VIC25' and p['s']=='VIC' and p['b'][:4]=='2025' or ex=='Vin' and p['s'] in('VIC','VHM','VRE','VPL') or ex=='top3' and 0)]
    if ex=='top3': tr=sorted(tr,key=lambda p:-np.prod([1+y for y in p['x'].values()]))[3:]
    for i in list(EV): EV[i]=[]
    for i,v in A0.items():
        for q,p in v:
            if q=='SAP':
                if GR[i]>=0: z=dict(p);z['x']={**p['x'],Dl[min(IX[max(p['x'])]+1,N-1)]:0};EV[i+1].append((q,z))
            else: EV[i].append((q,p))
    for p in M:
        if p['b']<'2016' or p['s'] not in sy: continue
        i=IX[min(p['x'])]-1
        if vc[i-LAG]>=vma[50][i-LAG]: EV[i].append(('TT',{**p,'tw':.05,'g':'S6'}))
    for p in tr:
        p['x']=dict(sorted(p['x'].items()));i_=IX[min(p['x'])]-(1 if 'cu' in ex else 0);z=max(p['x'])
        if i_<min(IX[z],N-2): EV[i_].append(('TT',{**p,'tw':w,'ns':1 if 'n1' in ex else 2 if 'n2' in ex else 0,'g':'DD'}))
    o,s,_,_=so(**{**B9,'LNC':1.,'lo':.25,'cap':.15,**k});globals().__setitem__('LAST',o);rt=lambda f:[float(np.prod([1+y for y in p['x'].values()])-1)*100 for p in tr if f(p)]
    vin=[(p['s'],p['b'],round(float(np.prod([1+y for y in p['x'].values()])-1)*100)) for p in tr if p['s'] in('VIC','VHM','VRE','VPL') and p['b']>='2025']
    a1,b1=rt(lambda p:p['b']<'2022'),rt(lambda p:p['b']>='2022');return (nm,w,ex),w,(len(a1),np.mean(a1) if a1 else 0,len(b1),np.mean(b1) if b1 else 0),f3(o),list(yr(o).values()),vin
