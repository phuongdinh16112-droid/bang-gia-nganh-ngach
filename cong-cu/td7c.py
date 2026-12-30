exec(open('td_eng3.py').read())
A0={i:list(v) for i,v in EV.items()}
GR={i:float(np.mean([pr(p['s'],i)/O[sy[p['s']],i]-1 for k,p in v if k=='SAP' and O[sy[p['s']],i]>0])) for i,v in A0.items() if any(k=='SAP' for k,_ in v)}
AL={'cu':(1,.25,.15),'moi':(1.33,.25,.2)}
def j(a):
    al,gr,tt,k=a;HI[0]=AL[al][0]
    for i in list(EV): EV[i]=[]
    for i,v in A0.items():
        for q,p in v:
            if q=='SAP' and gr:
                if GR[i]>=0: z=dict(p);z['x']={**p['x'],Dl[min(IX[max(p['x'])]+1,N-1)]:0};EV[i+1].append((q,z))
            else: EV[i].append((q,p))
    if tt:
        for p in json.load(open('td2/p_N50_8.json')):
            if not p['x'] or p['b']<'2016' or p['s'] not in sy: continue
            i=IX[min(p['x'])]-1
            if vc[i]>=vma[50][i]: EV[i].append(('TT',{**p,'tw':.05}))
    o,s,_,_=so(**{**B9,'LNC':1.,'lo':.25,'cap':AL[al][2],**k});return a,f3(o),list(yr(o).values()),round(float(s['von'])*100)
if __name__=='__main__':
    KK=({},SLP,dict(cap0=.3),dict(cap0=.5),dict(cap0=2.))
    S=[(al,g,t,k) for al in AL for g in(0,1) for t in(0,1) for k in KK]
    with Pool(3) as p: R=p.map(j,S,4)
    for q in range(0,len(R),5): a=R[q];print(a[0][:3],'von',a[3],' | '.join('%.1f/%.1f %.1f/%.1f %.1f/%.1f'%tuple(x[1]) for x in R[q:q+5]),a[2])
