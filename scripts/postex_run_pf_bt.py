import pickle,collections,sys
VD,VC,ST=pickle.load(open('px.pkl','rb')); I={d:i for i,d in enumerate(VD)}; N=len(VD)
R=pickle.load(open('rows.pkl','rb')); FB,FS=0.0015,0.0025
def sim(start,pre=.15,H=20,slots=3,liq=0.5,stop=None):
    ev=collections.defaultdict(list)
    for e in R:
        if e['s'] in ST and e['ex'] in I and e['liq']>=liq and e['ex']>=start:
            i=I[e['ex']]; c=ST[e['s']][0]
            if i>20 and c[i] and c[i-20] and c[i-1]/c[i-20]-1>pre: ev[i].append((c[i-1]/c[i-20],e['s']))
    s0=I[next(d for d in VD if d>=start)]; cash=1; pos={}; pk=1; dd=0; yr={}; n=0; w=0
    for i in range(s0,N):
        for s in list(pos):
            p=pos[s]; c=ST[s][0][i]
            if i-p['i']>=H or (stop and c/p['b']-1<=-stop):
                cash+=p['u']*c*(1-FS); n+=1; w+=c/p['b']>1.004; del pos[s]
        val=cash+sum(p['u']*ST[s][0][i] for s,p in pos.items())
        for _,s in sorted(ev.get(i,[]),reverse=True):
            if len(pos)>=slots or s in pos: continue
            amt=min(cash,val/slots); c=ST[s][0][i]
            pos[s]={'i':i,'b':c,'u':amt*(1-FB)/c}; cash-=amt
        val=cash+sum(p['u']*ST[s][0][i] for s,p in pos.items())
        pk=max(pk,val); dd=min(dd,val/pk-1); yr[VD[i][:4]]=val
    yrs=(N-s0)/250; p=1; ys=[]
    for y,v in yr.items(): ys.append(f"{y[2:]}:{(v/p-1)*100:+.0f}"); p=v
    return f"{(val**(1/yrs)-1)*100:+.1f}%/năm sụt {dd*100:.0f}% lệnh {n} thắng {w*100//max(1,n)}% | {' '.join(ys)}"
for kw in ({},{'stop':.07},{'H':10},{'pre':.25},{'slots':5}):
    for st in ('2016-01-04','2022-01-04'): print(kw,st[:4],sim(st,**kw))
