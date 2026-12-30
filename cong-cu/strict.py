exec(open('tlt.py').read().split("if __name__=='__main__'")[0])
Dl=[str(d) for d in D];IX={d:i for i,d in enumerate(Dl)};sy={s:i for i,s in enumerate(S)}
def prod(p):
    v=1
    for d in sorted(p['x']): v*=1+p['x'][d]
    return (v-1)*100
PT=[t for t in json.load(open('bn1/t16_QFnopre.json')) if t[0]<'2022']+[t for t in json.load(open('bn1/t22_QFnopre.json')) if t[0]>='2022']
if __name__=='__main__':
    print('PP1',len(PT),'co T+0:',sum(abs(t[3]-t[4])>1e-4 for t in PT))
    dz=[(t[3]-((t[8]/t[7])-1))*100 for t in PT];print('PP1 lai - gia (diem): min/tb/max',np.round([min(dz),np.mean(dz),max(dz)],2))
    for t in sorted(PT,key=lambda t:-abs((t[3]-(t[8]/t[7]-1))*100+1.5))[:6]: print(t)
    for nm,L_ in(('LN',LN),('CQ',CQ),('SAP',OLD)):
        q=[]
        for p in L_:
            j=sy.get(p['s']);ds=sorted(p['x']);
            if j is None: print(nm,'khong co gia',p['s']);continue
            a=IX[ds[0]];z=IX[ds[-1]];base=O[j,a] if nm=='SAP' else C[j,a-1];q.append((prod(p)-(C[j,z]/base-1)*100,p['s'],p['b'],p['d0'],ds[0],ds[-1],round(prod(p),1)))
        q.sort();v=[x[0] for x in q];print(nm,len(q),'lai - gia: min/tb/max',np.round([min(v),np.mean(v),max(v)],2),q[:3],q[-3:])
    # dung lai PP1 tu danh sach lenh + ty trong
    for fn,w_,a,b in(('16','bn1/t16_QFnopre.json','2016','2022'),('22','bn1/t22_QFnopre.json','2022','2027')):
        T=json.load(open(w_));W=json.load(open(w_+'.w'));F=json.load(open(f'bn1/o{fn}_QFnopre.full'))
        ds=[x[0] for x in F];eq=1.0;cash=1.0;pos=[];cv=[];TB=collections.defaultdict(list);TS=collections.defaultdict(list);miss=0
        for t in T: TB[t[0]].append(t);TS[t[1]].append(t)
        val=1.0
        for d in ds:
            i=IX[d]
            for t in TS.get(d,[]):
                for h in pos:
                    if h[0] is t: cash+=h[1]*(1+t[3]);pos.remove(h);break
            for t in TB.get(d,[]):
                w=W.get(t[2]+'|'+t[0])
                if w is None: miss+=1;continue
                am=w*val;cash-=am;pos.append([t,am,sy.get(t[2])])
            v=cash
            for t,am,j in pos: v+=am*(C[j,i]/1000/t[7]*(1-.0065) if j is not None and C[j,i]>0 else 1)
            val=v;cv.append((d,v))
        g=[(x[0],x[1]) for x in F]
        print('PP1',fn,'may',st_(g,a,b),'dung lai tu lenh',st_(cv,a,b),'thieu ty trong',miss)
