# Tính lại cả tài khoản từ nhật ký (data/journal.json): python3 tk.py ra số chuẩn 02/01/2027: 33,3%/năm, sụt −18,6%. Chạy tk_tai.py trước. Cách thử: run(gw={'SAP':.10}, slip=.005, cap0=2, late=1, miss=1, etf=('E1VFVN30',50,1))
import json,bisect,sys,random,numpy as np
J=json.load(open('/home/user/bang-gia-nganh-ngach/data/journal.json'))['t'];PF=json.load(open('/home/user/bang-gia-nganh-ngach/data/perf.json'));E=json.load(open('etf.json'))
V=[x for x in E['VNINDEX'] if x[0]>='2015'];DS=[x[0] for x in V];IX={d:i for i,d in enumerate(DS)};VC=np.array([x[2] for x in V]);N=len(DS);I0=next(i for i,d in enumerate(DS) if d>='2016')
def ff(L,k):
    a=np.full(N,np.nan)
    for r in L:
        if r[0] in IX:a[IX[r[0]]]=r[k]
    for i in range(1,N):
        if np.isnan(a[i]):a[i]=a[i-1]
    return a
ETF={k:(ff(E[k],1),ff(E[k],2)) for k in('E1VFVN30','FUEVFVND')}
C={};H={};L_={};O={};LQ={}
for s in {x[2] for x in J}:
    q=sorted(json.load(open(f'ohlc/{s}.json')));C[s]=ff(q,4);H[s]=ff(q,2);L_[s]=ff(q,3);O[s]=ff(q,1)
    w=np.zeros(N)
    for d,c,dv,_,_ in json.load(open(f'raw30/{s}.json')):
        if d in IX:w[IX[d]]=(c or 0)*(dv or 0)/1e9
    k=np.cumsum(w);m=np.full(N,np.nan);m[20:]=(k[20:]-k[:-20])/20;LQ[s]=m
MAX={'LN':.15,'DD':.05,'PP1':.125,'S6':.10,'CQ':.10,'SAP':.06}
def run(gw=None,cap0=1.,etf=None,late=0,slip=0.,miss=None,drop=(),tr=100.,out=False,J=J,sf=1):
    gw=gw or {};rn=random.Random(miss) if miss is not None else None;B={}
    for n,x in enumerate(J):
        if n in drop or (rn and rn.random()<.15):continue
        b=IX.get(x[0]) 
        if b is None:b=bisect.bisect_left(DS,x[0])
        B.setdefault(min(b+late,N-1),[]).append((n,x))
    eq=1.;cash=1.;H_=[];cv=[];eu=0.;gop=np.zeros(len(J));mix=[]
    for i in range(I0,N):
        if etf:   # lenh quy lam o gia mo cua theo tin hieu phien truoc
            o,c=ETF[etf[0]];ma=VC[i-etf[1]:i].mean();on=VC[i-1]>ma and not np.isnan(o[i-1])
            if eu and not on:cash+=eu*o[i]*(1-.0025-slip);eu=0.
        for h in [h for h in H_ if h['e']<=i]:
            v=h['c']*h['R'];cash+=v+(h['a'][0]*C[h['s']][i]/h['a'][1]*.9975 if h.get('a') else 0);gop[h['n']]=(h['R']-1)*h['c']/h['e0'];H_.remove(h)
        for n,x in B.get(i,[]):
            g=x[9];w=gw.get(g,MAX[g])/MAX[g]*x[10];
            if w<=0:continue
            lq=LQ[x[2]][i-1]
            if lq>0:w=min(w,max(.1*lq/cap0,x[10] if cap0<=1 else 0))
            if w<.035:continue
            a=w*eq
            if a>cash and etf and eu:
                sell=min(eu,(a-cash)/(ETF[etf[0]][0][i]*(1-.0025-slip)));cash+=sell*ETF[etf[0]][0][i]*(1-.0025-slip);eu-=sell
            a=min(a,max(cash,0))
            if a<.035*eq:continue
            b0=i-late;e=IX.get(x[1]) or min(bisect.bisect_left(DS,x[1]),N-1)
            if e<=i:continue
            s=x[2];k=x[7]/(C[s][e]) if C[s][e] else 1;pin=x[6]/k if k else C[s][b0]
            if not(L_[s][b0]*.97<=pin<=H[s][b0]*1.03):pin=O[s][b0] or C[s][b0]
            R=1+x[8]/100
            if late:R*=pin/O[s][i] if O[s][i] else 1;pin=O[s][i]
            R*=(1-2*slip);cash-=a;H_.append(dict(b=i,n=n,c=a,R=R,p=pin,s=s,e=e,e0=eq))
        if sf:
            for h in H_:   # ban phan mua them
                a=h.get('a')
                if a and i>a[2]:
                    s=h['s'];px=None
                    if H[s][i]>a[1]*1.08*1.0005:px=max(a[1]*1.08,O[s][i])
                    elif i-a[2]>=10 or i>=h['e']-1:px=C[s][i]
                    if px:cash+=a[0]*px/a[1]*(1-.0025-slip);h['a']=None;h['z']=i+3
            W=[]
            for h in H_:
                s,g=h['s'],J[h['n']][9]
                if g=='DD' or h.get('a') or i<max(h['b']+3,h.get('z',0)) or i>h['e']-(2 if g=='LN' else 5):continue
                y=C[s]
                if g!='LN' and (y[i-1]/y[i-2]-1>=.03 or y[i-1]/y[i-6]-1>=.07 or y[i-1]>=.98*max(H[s][i-20:i])):continue
                W.append(h)
            sh=max(cash+(eu*ETF[etf[0]][0][i] if etf and eu else 0),0)/max(len(W),1)
            for h in W:
                s=h['s'];lim=C[s][i-1]*.94;lq=LQ[s][i-1];a=min(sh,h['c'],.2*eq-h['c'],.1*lq/cap0*eq if lq>0 else 9)
                if a<.01*eq or not L_[s][i]<lim*.9995:continue
                if a>cash and etf and eu:
                    z=min(eu,(a-cash)/(ETF[etf[0]][0][i]*(1-.0025-slip)));cash+=z*ETF[etf[0]][0][i]*(1-.0025-slip);eu-=z
                a=min(a,cash)
                if a<.01*eq:continue
                cash-=a*(1+.0015+slip);h['a']=(a,min(lim,O[s][i]),i)
        val=sum(h['a'][0]*C[h['s']][i]/h['a'][1] for h in H_ if h.get('a'))+sum(h['c']*max(.3,C[h['s']][i]/h['p']) for h in H_)
        if etf:
            o,c=ETF[etf[0]]
            if on and not eu:
                a=cash*etf[2]
                if a>.02*eq:eu=a*(1-.0015-slip)/o[i];cash-=a
            val+=eu*c[i] if eu else 0
        eq=cash+val;cv.append(eq);mix.append(1-cash/eq)
    cv=np.array(cv);d=DS[I0:]
    def st(a,b):
        k=[j for j,z in enumerate(d) if a<=z<b];j0=max(k[0]-1,0);z=cv[j0:k[-1]+1];n=len(k)/250;return round(100*((z[-1]/z[0])**(1/n)-1),1),round(100*(z/np.maximum.accumulate(z)-1).min(),1)
    r=[*st('2016','2022'),*st('2022','2028'),*st('2016','2028')]
    return (r,cv,gop,np.mean(mix)) if out else r
if __name__=='__main__':
    r,cv,g,m=run(out=True);print('chuan',r,'von lam viec',round(m,2));k=PF['curve'];d=DS[I0:]
    a=np.array([cv[d.index(x[0])] for x in k if x[0] in d]);b=np.array([x[1] for x in k if x[0] in d]);print('luu c16',PF['k'],'tuong quan log',np.corrcoef(np.diff(np.log(a)),np.diff(np.log(b)))[0,1].round(3),'cuoi',a[-1],b[-1])
    for y in range(2016,2027):
        j=[i for i,z in enumerate(d) if z[:4]==str(y)];print(y,round(100*(cv[j[-1]]/cv[max(j[0]-1,0)]-1),1),PF['years'][y-2016][1],end=' | ')
