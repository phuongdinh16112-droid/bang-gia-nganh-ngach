exec(open('td7c.py').read().split("def j(a):")[0])
G=json.load(open('sg3.json'));M=[p for p in json.load(open('td2/p_M1_8.json')) if p['x']]
def pick(names,strong=True,K=8):
    L=sorted([p for n in names for p in G[n] if p['kh'] or not strong],key=lambda p:(p['b'],-p['vr']));act=[];o=[]
    for p in L:
        e=max(p['x']);act=[a for a in act if a[0]>p['b']]
        if len(act)>=K or any(a[1]==p['s'] for a in act): continue
        act.append((e,p['s']));o.append(p)
    return o
SET={'khong':[], 'A':['A F2 t'],'D':['D F2 t'],'A+D':['A F2 t','D F2 t'],'C':['C F2 t'],'D duoi':['D F2 tr15'],'D khong loc':['D F0 t']}
def j(a):
    nm,base,sg,k=a;HI[0]=1
    for i in list(EV): EV[i]=[]
    for i,v in A0.items():
        for q,p in v:
            if q=='SAP':
                if GR[i]>=0: z=dict(p);z['x']={**p['x'],Dl[min(IX[max(p['x'])]+1,N-1)]:0};EV[i+1].append((q,z))
            else: EV[i].append((q,p))
    used=[]
    if base:
        for p in M:
            if p['b']<'2016' or p['s'] not in sy: continue
            i=IX[min(p['x'])]-1
            if vc[i]>=vma[50][i]: EV[i].append(('TT',{**p,'tw':.05}));used.append((p['s'],min(p['x']),max(p['x'])))
    c=0
    for p in pick(SET[nm],sg):
        d0,d1=min(p['x']),max(p['x'])
        if p['s'] not in sy or any(s==p['s'] and a<=d1 and d0<=b for s,a,b in used): continue
        EV[IX[d0]-1].append(('TT',{**p,'tw':.05}));c+=1
    o,s,_,_=so(**{**B9,'LNC':1.,'lo':.25,'cap':.15,**k});return a,c,f3(o),list(yr(o).values())
if __name__=='__main__':
    KK=({},SLP)
    S=[(n,b,sg,k) for n,b,sg in [('khong',0,1),('khong',1,1),('A',1,1),('D',1,1),('A+D',1,1),('C',1,1),('D duoi',1,1),('A',1,0),('D',1,0),('D khong loc',1,1)] for k in KK]
    with Pool(4) as p: R=p.map(j,S,2)
    for q in range(0,len(R),2): a=R[q];print(f"{a[0][0]:12s} nen6/6={a[0][1]} vni_khoe={a[0][2]} them {a[1]:4d} lenh",' | '.join('%.1f/%.1f %.1f/%.1f %.1f/%.1f'%tuple(x[2]) for x in R[q:q+2]),a[3])
