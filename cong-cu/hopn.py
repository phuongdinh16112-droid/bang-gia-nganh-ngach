import sys
P3=sys.argv[1];sys.argv=['x','1'];exec(open('itmn.py').read().split("\nif __name__=='__main__'")[0])
import random
def r8(a):
    n,o,t=a;s0=_se;tt=dict(t);G=dict(G2);G.update(tt.get('sl',{}))
    def pre(*z):
        for i_ in A0:
            if i_ not in A00: A0[i_]=[]
        s0(*z)
        if tt.get('late'):
            NV={}
            for i,v in A0.items():
                for q,p in v:
                    if q in('LN','SAP') and len(p['x'])>3:
                        j_=i+1
                        if q=='SAP': GR[j_]=GR[i];p=dict(p);p['x']=dict(sorted(p['x'].items())[1:])
                        NV.setdefault(j_,[]).append((q,p))
                    else: NV.setdefault(i,[]).append((q,p))
            for i in set(A0)|set(NV): A0[i]=NV.get(i,[]);EV.setdefault(i,[]);EV.setdefault(i+1,[])
        if tt.get('nosap'):
            for i in A0: A0[i]=[x for x in A0[i] if not(x[0]=='SAP' and Dl[i][:4] in tt['nosap'])]
        if tt.get('drop'):
            for i in A0: A0[i]=[x for x in A0[i] if (x[1][2] if x[0]=='PP1' else x[1]['s'],Dl[i][:7]) not in tt['drop']]
        if tt.get('shuf') is not None:
            rn=random.Random(tt['shuf'])
            for i in A0:
                S_=[x for x in A0[i] if x[0]=='SAP'];K_=[x for x in A0[i] if x[0]!='SAP']
                if tt.get('mode')!='khac': rn.shuffle(S_)
                if tt.get('mode')!='sap': rn.shuffle(K_)
                A0[i]=S_+K_
    global keypg;kp=keypg
    if tt.get('rnd') is not None:
        rn2=random.Random(tt['rnd']);mm={}
        keypg=lambda p:mm.setdefault((p['s'],p.get('b')),rn2.random())
    globals()['_se']=pre;gm=list(M0)
    if tt.get('late'): M0[:]=[dict(p,x=dict(sorted(p['x'].items())[1:])) for p in M0]
    if tt.get('drop'): M0[:]=[p for p in M0 if (p['s'],Dl[IX[min(p['x'])]-1][:7]) not in tt['drop']]
    g=globals();og=g['G2'];g['G2']=tuple(G.items())
    try: r=r7((n,{**o,**tt.get('o',{})}))
    finally: g['_se']=s0;M0[:]=gm;g['keypg']=kp;g['G2']=og
    return r,list(LAST),[(h['s'],Dl[h.get('i',IX[h['t'][0]] if h['k']=='PP1' else None)][:7],h['c'],(h['t'][3]+1 if h['k']=='PP1' else pr(h['s'],min(h['e'],N-1))/(h['c']/h['q'])),h['i'] if 'i' in h else IX[h['t'][0]]) for h in PL.log]
TS={'1':[('mua tre 1 ngay',dict(late=1)),('bo dot sap 2022',dict(nosap=('2022',))),('bo het mua luc sap',dict(nosap=tuple(str(y) for y in range(2016,2027)))),('tien ve T+2',dict(o=dict(k=dict(settle=2))))],
'2':[('xao thu tu #1',dict(shuf=1)),('xao thu tu #2',dict(shuf=2)),('khong luot T+',dict(o=dict(k=dict(surf=None)))),('luot 1/2',dict(o=dict(part=.5)))],
'4':[('chon ngau nhien #%d'%s,dict(rnd=s)) for s in range(4)],
'5':[('cat lo LN 15',dict(sl={'LN':.15})),('cat lo LN 20',dict(sl={'LN':.2})),('cat lo sap 15',dict(sl={'SAP':.15})),('tat ca 15',dict(sl={k:.15 for k in('PP1','S6','LN','SAP','DD')}))],
'6':[('tat ca 20',dict(sl={k:.2 for k in('PP1','S6','LN','SAP','DD')})),('66 cat 15',dict(sl={'S6':.15})),('66 cat 10',dict(sl={'S6':.10})),('PP1 cat 15',dict(sl={'PP1':.15}))]}

L10=dict(L18,m=10)
C1=dict(m=10,ln=8,lw=.165,s6=4,sw=.10,sp=5,st=.25,cq=3)
C2=dict(m=12,ln=8,lw=.15,s6=4,sw=.10,sp=10,st=.30,cq=3)
C3=dict(L10,st=.3,k=dict(lnwk=.15/.18))
PA={'A nay':{},'B 10ma':L10,'C1 nua buoc':C1,'C2 trai sap':C2,'C3 yeu thi nho':C3}
mk=lambda o,k:dict(o,k=dict(o.get('k',{}),**k))
if __name__=='__main__':
    q=P3
    if q=='a': S=[(n+' | goc',o,{}) for n,o in PA.items()]+[('B khac #1',L10,dict(shuf=1,mode='khac')),('B khac #4',L10,dict(shuf=4,mode='khac')),('B sap #4',L10,dict(shuf=4,mode='sap'))]
    if q=='b': S=[(n+' | truot',mk(o,SLP),{}) for n,o in PA.items() if n[0]=='C']+[(n+' | 300',mk(o,dict(cap0=.3)),{}) for n,o in PA.items() if n[0]=='C']+[(n+' | bo 2022',o,dict(nosap=('2022',))) for n,o in PA.items() if n[0]=='C'][:2]
    if q=='c': S=[(n+' | sap #%d'%s,o,dict(shuf=s,mode='sap')) for n,o in PA.items() if n[0] in 'C' for s in (4,6,3)][:8]
    if q=='d': S=[(n+' | lo #%d'%s,dict(o,mis=(s,.15)),{}) for n,o in PA.items() if n[:2] in ('C1','C2') for s in range(4)]
    P0=dict(sp=5);W_=dict(lnwk=.15/.18)
    P1=dict(m=12,lw=.18,s6=4,sw=.10,sp=5,cq=3,k=W_);P2=dict(m=12,lw=.15,s6=4,sw=.10,sp=5,cq=3)
    X=lambda n,o:[(n+' goc',o,{}),(n+' truot',mk(o,SLP),{}),(n+' 300',mk(o,dict(cap0=.3)),{}),(n+' 2ty',mk(o,dict(cap0=2.)),{})]+[(n+' sap #%d'%s,o,dict(shuf=s,mode='sap')) for s in (3,4,5,6)]
    Y=lambda n,o:[(n+' lo #%d'%s,dict(o,mis=(s,.15)),{}) for s in range(4)]+[(n+' tre',o,dict(late=1)),(n+' bo2022',o,dict(nosap=('2022',)))]
    if q in '012': S=X('P'+q,[P0,P1,P2][int(q)])
    if q in '345': S=Y('P'+str(int(q)-3),[P0,P1,P2][int(q)-3])
    if q=='6': S=[('A sap #%d'%s,{},dict(shuf=s,mode='sap')) for s in (4,6)]+[('B sap #%d'%s,L10,dict(shuf=s,mode='sap')) for s in (1,2,3,5,6,7)]
    with Pool(4) as p:
        for r,_,_ in p.imap(r8,S,1): print('%-26s'%r[0],'16-21 %.1f/%.1f | 22+ %.1f/%.1f | ca %.1f/%.1f'%tuple(r[1]),'ma %.1f/%d'%r[4],r[6],flush=True)
