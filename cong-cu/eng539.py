import builtins   # 6/6 cung tinh thanh khoan theo gia goc (29/12/2026)
ZORI=builtins.open
def ZOPX(f,*a,**k):
    if isinstance(f,str): f={'td2/p_M1_8.json':'td2/p_MR_8.json','ms1.json':'ms1r.json'}.get(f,f)
    return ZORI(f,*a,**k)
builtins.open=ZOPX
import sys,builtins,os,json as _js
OP=_js.loads(os.environ.get('OP','{}'))
WTC={}
def WTX(s,i):
    if 'vol' not in OP: return 1.
    n,lo,hi=OP['vol']
    import numpy as np
    g=globals()
    if 'V' not in WTC:
        R=np.log(C[:,1:]/C[:,:-1]);R[~np.isfinite(R)]=np.nan;WTC['V']=R
    if i not in WTC:
        v=np.nanstd(WTC['V'][:,max(0,i-1-n):i-1],axis=1);k=(LQ20[:,i-1]>=1)&(v>0);WTC[i]=(v,float(np.median(v[k])))
    v,m=WTC[i]
    if s not in sy or not v[sy[s]]>0: return 1.
    return float(min(hi,max(lo,m/v[sy[s]])))
YEU={}
def _chk():
    if 'nhip' not in OP: return
    V={a[0][:10]:float(a[1]) for a in json.load(open('vni.json'))}
    bad=[(d,vc[i],V[d]) for d,i in IX.items() if d in V and abs(vc[i]/V[d]-1)>.002 and d>='2016']
    print('vc lech ngay',len(bad),bad[:3],'khop',sum(d in V for d in IX if d>='2016'));print('YEU',[Dl[i] for i in range(len(Dl)) if Dl[i]>='2022-09-01' and Dl[i]<'2022-12-20' and not YEU['a'][i]])
def yeu(i):   # nhip yeu tinh bang phien i (goi voi phien truoc)
    m,n=OP['nhip'][:2]
    if 'a' not in YEU:
        import numpy as np
        g=globals()
        if m=='M': v=np.array(vc,float);YEU['a']=np.array([v[j]<v[max(0,j-n+1):j+1].mean() for j in range(len(v))])
        else:
            k=(LQ20>=2)&np.isfinite(M50)&np.isfinite(Cc);b=((Cc>M50)&k).sum(0)/np.maximum(1,k.sum(0));YEU['a']=b<n/100
        YEU['n']=[0,0];print('ty le phien yeu',round(float(YEU['a'][IX['2022-01-04']:].mean()),2))
    return bool(YEU['a'][i])
def WTN(i):
    if 'nhip' not in OP: return 1.
    y=yeu(i-1);YEU['n'][y]+=1
    return OP['nhip'][3] if y else 1.
K1L=[1]
def VK(eq,c): return eq/c if K1L[0] else 1.
def _mkex():
    E_=builtins.exec;n=[0]
    def ex(s,*a):
        if isinstance(s,str) and '\ndef so(' in s and "SLX[0].get(h.get('g')" in s and not s.lstrip().startswith('import sys'):
            s=s.replace(".1*p['liq']",".1*p['liq']*VK(eq,cap0)").replace(".1*h['liq']",".1*h['liq']*VK(eq,cap0)");n[0]+=1
            z0=s
            s=s.replace("*wl_*(wt(p,i) if wt else 1)","*wl_*WTX(p['s'],i)*WTN(i)").replace("(p['tw'] if k=='TT' else cqw)*eq","(p['tw']*WTX(p['s'],i) if k=='TT' and p.get('g')=='S6' else p['tw'] if k=='TT' else cqw)*eq").replace("*(lo if wk else HI[0])*eq;","*(lo if wk else HI[0])*WTX(t[2],i)*eq;")
            assert s.count('WTX(')==3,s.count('WTX(')
        f=sys._getframe(1);return E_(s,*(a or (f.f_globals,)))
    ex.n=n;return ex
_X=_mkex();builtins.exec=_X
import sys,shutil
from collections import defaultdict,Counter
_av=list(sys.argv)
sys.argv=['x','0'];exec(open('hopn.py').read().split("if __name__=='__main__':")[0])
F_=dict(m=12,ln=8,lw=.15,s6=4,sw=.10,sp=5,st=.3,cq=3,mn={'*':.039,'SAP':0},k=dict(cqw=.10));exec(open('tran20.py').read());F_['part']=gqcap()

import urllib.request as UQ,os
if not os.path.exists('cqavg.json'):
    from concurrent.futures import ThreadPoolExecutor
    def ga(p):
        x=sorted(p['x']);b=p['b'];e=x[-1]
        u=f"https://www.fireant.vn/api/Data/Companies/HistoricalQuotes?symbol={p['s']}&startDate={b}&endDate={e}"
        try:
            q={z['Date'][:10]:z for z in json.loads(UQ.urlopen(UQ.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read())}
            return [(p['s'],d,q[d]['TotalValue']/q[d]['Volume']/q[d]['PriceClose'] if d in q and q[d]['Volume'] and q[d]['PriceClose'] else None) for d in(b,e)]
        except Exception as z: return [(p['s'],b,None),(p['s'],e,None)]
    with ThreadPoolExecutor(6) as ex: json.dump([y for z in ex.map(ga,CQ) for y in z],open('cqavg.json','w'))
AV=json.load(open('cqavg.json'));print('gia TB: thieu',sum(1 for a in AV if not a[2]),'cua',len(AV),[(a[0],a[1],round(a[2],3)) for a in AV if a[2] and abs(a[2]-1)>.04])
for s_,d_,f_ in AV:
    if f_ and .8<f_<1.2 and d_ in IX: C[sy[s_],IX[d_]]*=f_
zO,zR=json.load(open('cqadd.json'));zO=[z for z in zO if z[4]]
for z_ in zO:
    for d_,f_ in((z_[1],z_[4]),(z_[2],z_[5])):
        if f_ and .8<f_<1.2: C[sy[z_[0]],IX[d_]]*=f_
exec(open('rl30.py').read());zRL=mkRL();zm=0   # thanh khoan theo gia goc
zF=np.array(C,float);zAD=json.load(open('lnad.json'));zDL={tuple(x) for x in json.load(open('lndl.json'))}
def zpx(j,i):
    while i>0 and not zF[j,i]>0: i-=1
    return zF[j,i]
def zlnp(b,s,e,l):
    a,x=IX[b],IX[e];j=sy[s];return dict(b=b,s=s,w=1/8,liq=l,d0=b,e=e,x={Dl[i]:float(zpx(j,i)/zpx(j,i-1)-1) for i in range(a+1,x+1)})
zN=[zlnp(*z) for z in zAD];zQ=[dict(zlnp(z[1],z[0],z[2],z[3]),w=1/17,fx=1) for z in zO];zRM={tuple(z) for z in zR}
def zinj():
    for D_ in(A00,A0):
        for i in list(D_): D_[i]=[x for x in D_[i] if not(x[0]=='LN' and (x[1]['b'],x[1]['s']) in zDL)]
        for p in zN:
            i=IX[p['b']];L=list(D_.get(i,[]));k=[y for y,x in enumerate(L) if x[0]=='LN'];L.insert((k[-1]+1) if k else len(L),('LN',p));D_[i]=L;EV.setdefault(i,[]);EV.setdefault(i+1,[])
def zinq():
    for D_ in(A00,A0):
        for i in list(D_): D_[i]=[x for x in D_[i] if not(x[0]=='CQ' and (x[1]['s'],x[1]['b']) in zRM)]
        for p in zQ:
            i=IX[p['b']];D_[i]=list(D_.get(i,[]))+[('CQ',p)];EV.setdefault(i,[]);EV.setdefault(i+1,[])
zinq();CQ[:]=[p for p in CQ if (p['s'],p['b']) not in zRM]+zQ
zinj()
LN[:]=[p for p in LN if (p['b'],p['s']) not in zDL]+zN
for zp in [p for D_ in (A0,A00) for L in D_.values() for q,p in L if isinstance(p,dict)]+list(M0)+list(LN)+list(CQ)+list(OLD):
    if isinstance(zp,dict) and 'liq' in zp and zp.get('s') in sy and zp.get('b') in IX and not zp.get('fx'):
        zr=zRL[sy[zp['s']],IX[zp['b']]-1]
        if zr>0: zp['liq']=float(zr);zp['fx']=1;zm+=1
print('sua thanh khoan',zm)
zW=np.full_like(LQ20,np.nan)   # ma dan chi so: nguong 20 ty tinh theo gia goc (29/12/2026)
for s in S_:
    p_=f'raw30/{s}.json'
    if not os.path.exists(p_): continue
    w_=np.zeros(len(Dl))
    for d,c,dv,v_,tv in json.load(open(p_)):
        if d in IX and c: w_[IX[d]]=(dv or 0)*c/1e9
    k_=np.cumsum(w_);zW[S_.index(s),20:]=(k_[20:]-k_[:-20])/20
LQ20[:]=np.where(np.isnan(zW)|((zW==0)&(LQ20>0)),LQ20,zW)
if OP.get('m0'):
    _rr=run
    def run(a): return _rr((a[0],a[1],0,a[3]))

if OP.get('cho'):
    _md,_n=OP['cho'];_src=open('sg13.py').read();_a=_src.index('def trades(TOP');_b=_src.index('\ndef j(a):')
    assert trades.__code__.co_varnames[:8]==('TOP','L','K','XS','MA','gate','off','ev'),trades.__code__.co_varnames[:8]
    _t=_src[_a:_b]
    _t=_t.replace("H={};o=[]","H={};o=[];BL={}")
    _t=_t.replace("del p['sell'];o.append(p);del H[s]","del p['sell'];o.append(p);del H[s];BL.update(_ngh(np.prod([1+y for y in p['x'].values()])<1,i,s,BL))")
    _t=_t.replace("if s not in H and Vv","if s not in H and i-BL.get(s if _md=='A' else -1,-999)>=_n and Vv")
    def _ngh(lo,i,s,BL):
        BL['n']=BL.get('n',0)+1 if lo else 0
        if _md=='A': return {s:i} if lo else {}
        ok={'B':lo,'C':lo and vc[i]<vma[50][i],'D':BL['n']>=2,'P':not lo}[_md]
        return {-1:i} if ok else {}
    assert _t.count('BL')==4,_t.count('BL');exec(_t,globals())
if OP.get('nhip') and OP['nhip'][2]==0:
    _src=open('sg13.py').read();_t=_src[_src.index('def trades(TOP'):_src.index('\ndef j(a):')]
    _q="(not gate or vc[i]>=vma[50][i])";assert _t.count(_q)==1;exec(_t.replace(_q,"not yeu(i+OP.get('dl',0))"),globals())
_kt=trades
def trades(*a):
    o=_kt(*a)
    if OP.get('dr'): o=[p for p in o if (p['s'],min(p['x'])[:7]) not in {tuple(z) for z in OP['dr']}]
    if OP.get('bodd'): o=[]
    if OP.get('bovic'): o=[p for p in o if p['s']!='VIC']
    if OP.get('hayl'):
        z=[]
        for p in o:
            c=[np.prod([1+y for y in q['x'].values()])<1 for q in o if q['s']==p['s'] and max(q['x'])<min(p['x'])]
            if not(len(c)>=2 and sum(c)*2>len(c)): z.append(p)
        o=z
    if OP.get('late'): o=[dict(p,x=dict(sorted(p['x'].items())[1:])) for p in o if len(p['x'])>3]
    print('DD goi',a,len(o),[(p['s'],min(p['x'])) for p in o if '2022-09-25'<p['b']<'2022-12-31']);return o
_F=dict(F_)
if OP.get('truot'): _F=mk(_F,SLP)
if OP.get('cap0'): _F=mk(_F,dict(cap0=OP['cap0']))
if OP.get('mis'): _F['mis']=(OP['mis'],.15)
_r,_,_=r8(('F',_F,dict(sl={'PP1':.2,'S6':.2,'DD':.15},**({'late':1} if OP.get('late') else {}))));sys.argv=_av
import lnf
DD='/home/user/bang-gia-nganh-ngach/data/';rd=lambda x,n=2:round(float(x),n)
PL.log[:]=[h for h in PL.log if h['c']>1e-9];R_=_r;cv=LAST;print(R_[2:5]);S3=f3(cv);print('so',S3)
real=json.load(open(DD+'perf.json'))['real'];real.update(s16=S3[4],s22=S3[2],sd=S3[5],sd22=S3[3],c16=2.3,c22=4.3,d=-9.4);h_=real['how']
pass
real['how']=h_
LG=[dict(h) for h in PL.log];CL=SLN[1:]
for h in LG:
    z=[c for c in CL if c[0]==h['s'] and c[1]==h['k'] and (c[3]==h['t'][0] if h['k']=='PP1' else c[2]==h['i'])]
    if z: h['cut']=(z[0][4],z[0][5],z[0][6]);h['e']=z[0][4]
print('so lan cat',len(CL),sum('cut' in h for h in LG))

E_=[];ce={IX[d]:e for d,e in cv}
for h in LG:
    g=h.get('g') if h.get('g') in('S6','DD') else h['k']
    i=h['i'] if 'i' in h else IX[h['t'][0]]
    if 'cut' in h: x=h['cut'][1]/h['cut'][2]*.996-1
    elif h['k']=='PP1': x=h['t'][3]
    else: x=pr(h['s'],min(h['e'],N-1))*.996/(h['c']/h['q'])-1 if h['q'] else 0
    E_.append((Dl[i],h['s'],g,float(x)*100,float(h['c']/ce.get(i,1))))
res=dict(op=OP,S=[float(z) for z in S3],E=E_,sl=len(CL),m=SLX[1])
for n_,a_,b_ in(('16-21','2016','2022'),('22+','2022','2099')):
    L_=[z for z in E_ if a_<=z[0]<b_];h_=[z for z in L_ if z[3]<=-10];res[n_]=dict(n=len(L_),nang=len(h_),mat=round(sum(z[3]*z[4] for z in h_),1),gop=round(sum(z[3]*z[4] for z in L_),1),tehai=round(min(z[3] for z in L_),1),lon=round(min(z[3]*z[4] for z in L_),2))
print('LN',YEU.get('n'));_chk();print('KQ|',_js.dumps({k:v for k,v in res.items() if k!='E'}))
_js.dump(res,open(os.environ['OUTF'],'w'))
