import sys
PP_=sys.argv[1];sys.argv=['x','0'];exec(open('catlo_n.py').read().split("\nif __name__=='__main__'")[0])
from nmy import MXN,PPM,MIN
ms={(x['s'],x['b']):x for x in json.load(open('ms1.json'))}
def key(p):
    x=ms.get((p['s'],p.get('b')));return (-((x['dil']<.2)+(x['pec']<10)),-min(x['pg'],99)) if x else (-1,0)
def keypg(p): x=ms.get((p['s'],p.get('b')));return -min(x['pg'],99) if x else 0
_se=setev;M0=list(M00);_j=j
def jx(a):   # doi ty trong 6/6
    return _j(a)
def cnt():
    ds=[d for d,_ in LAST];n=len(ds);ix={d:k for k,d in enumerate(ds)};S=[set() for _ in ds]
    for h in PL.log:
        i=h.get('i',IX[h['t'][0]] if h['k']=='PP1' else None)
        for t in range(ix[Dl[i]],ix.get(Dl[min(h['e'],N-1)],n)): S[t].add(h['s'])
    c=np.array([len(x) for x in S]);return round(c.mean(),1),int(c.max())

BASE=dict(m=99,pp=1,ppn=99,ln=8,lw=.15,s6=8,sw=.05,sp=10,st=.2,cq=3,dd=.05,part=1.,k={},mis=None)
SRC=open('sg13.py').read();SRC=SRC[SRC.index('\ndef j(a):'):].split("if __name__=='__main__'")[0]
def r7(a):
    n,o=a;o={**BASE,**o};MIN[0]=o.get('mn',{});MXN[0]=o['m'];PPM[0]=o['ppn']
    def se(*z):
        _se(*(o['mis'] or z));bm=collections.defaultdict(list)
        for p in M0: bm[p['b'][:7]].append(p)
        M[:]=[p for v in bm.values() for p in sorted(v,key=keypg)[:o['s6']]]
        for i,v in A0.items():
            L=sorted([p for q,p in v if q=='LN'],key=keypg)[:o['ln']];Z=[p for q,p in v if q=='SAP'][:o['sp']];C_=[p for q,p in v if q=='CQ'][:o['cq']]
            A0[i]=[x for x in v if x[0] not in('LN','SAP','CQ')]+[('LN',p) for p in L]+[('SAP',p) for p in Z]+[('CQ',p) for p in C_]
    globals()['setev']=se
    exec(SRC.replace("'tw':.05,'g':'S6'","'tw':%s,'g':'S6'"%o['sw']).replace('HI[0]=1','HI[0]=%s'%o['pp']),globals());jj=globals()['j']
    globals()['j']=lambda z:jj((z[0],z[1],o['dd'],z[3]))
    r=run((n,G2,1,dict(dict(lo=0.,cap=o['lw'],stot=o['st'],part=o['part']),**o['k'])));c=cnt();globals()['setev']=_se;eq=dict(LAST)
    w=max(h['c']/eq[Dl[h.get('i',IX[h['t'][0]] if h['k']=='PP1' else None)]] for h in PL.log)
    return n,r[1],r[4],r[5],c,round(float(w)*100),[round(float(z),1) for z in r[2]],r[9][1:]
SM=dict(cq=0,dd=0.)
S={'1':[('hien tai',{}),('bo lenh nho, giu ty trong',SM),
 ('A 4 ma x25%',dict(SM,m=4,pp=2,ppn=4,ln=4,lw=.25,s6=4,sw=.25,sp=4,st=.6)),
 ('B 5 ma x20%',dict(SM,m=5,pp=1.6,ln=5,lw=.2,s6=5,sw=.2,sp=5,st=.5)),
 ('C 6 ma x16,7%',dict(SM,m=6,pp=1.33,ln=6,lw=.167,s6=6,sw=.167,sp=5,st=.4)),
 ('D 7 ma x15%',dict(SM,m=7,pp=1.2,ln=7,lw=.15,s6=6,sw=.15,sp=5,st=.35)),
 ('E 8 ma x12,5%',dict(SM,m=8,pp=1,ln=8,lw=.125,s6=8,sw=.125,sp=5,st=.3)),
 ('F 3 ma x33%',dict(SM,m=3,pp=2.67,ln=3,lw=.33,s6=3,sw=.33,sp=3,st=.8))],
'2':[('5 ma: PP1 12,5, LN 25, 66 20, sap 5x8',dict(SM,m=5,ln=5,lw=.25,s6=4,sw=.2,sp=5,st=.4)),
 ('6 ma: PP1 12,5, LN 25, 66 15',dict(SM,m=6,ln=6,lw=.25,s6=4,sw=.15,sp=5,st=.4)),
 ('8 ma: PP1 12,5, LN 20, 66 15, sap 8',dict(SM,m=8,ln=8,lw=.2,s6=4,sw=.15,sp=5,st=.4)),
 ('8 ma: PP1 20, LN 20, 66 15, sap 8',dict(SM,m=8,pp=1.6,ln=8,lw=.2,s6=4,sw=.15,sp=5,st=.4)),
 ('8 ma: PP1 16, LN 15, 66 15, sap 4',dict(SM,m=8,pp=1.28,ln=8,lw=.15,s6=4,sw=.15,sp=5,st=.2)),
 ('8 ma: LN 25, 66 15, luot 1/2',dict(SM,m=8,ln=8,lw=.25,s6=4,sw=.15,sp=5,st=.4,part=.5)),
 ('B luot 1/2',dict(SM,m=5,pp=1.6,ln=5,lw=.2,s6=5,sw=.2,sp=5,st=.5,part=.5)),
 ('A luot 1/2',dict(SM,m=4,pp=2,ln=4,lw=.25,s6=4,sw=.25,sp=4,st=.6,part=.5))]}
KD=dict(cq=0);H8=dict(KD,m=8,ln=8,lw=.2,s6=4,sw=.15,sp=5,st=.4)
S['3']=[('8 ma +dan',H8),('7 ma +dan',dict(H8,m=7,ln=7)),('6 ma +dan',dict(H8,m=6,ln=6)),('5 ma +dan LN25 66 20',dict(H8,m=5,ln=5,lw=.25,sw=.2)),('9 ma +dan',dict(H8,m=9)),('8 ma +dan PP1 15',dict(H8,pp=1.2)),('8 ma +dan PP1 20',dict(H8,pp=1.6)),('8 ma +dan, sap 4x10',dict(H8,sp=4))]
S['4']=[('8 ma truot nang',dict(H8,k=SLP)),('8 ma 300tr',dict(H8,k=dict(cap0=.3))),('8 ma 2ty',dict(H8,k=dict(cap0=2.))),('8 ma sap 5x4%',dict(H8,st=.2)),('8 ma sap 5x6%',dict(H8,st=.3)),('8 ma 66 10%',dict(H8,sw=.1)),('8 ma 66 4x20%',dict(H8,sw=.2)),('8 ma LN 15%',dict(H8,lw=.15))]
S['5']=[('8 ma LN 18%',dict(H8,lw=.18)),('8 ma LN 25%',dict(H8,lw=.25)),('8 ma 66 3 ma',dict(H8,s6=3)),('8 ma 66 5 ma',dict(H8,s6=5)),('12 ma dan+CQ',dict(H8,m=12,cq=3)),('10 ma',dict(H8,m=10)),('8 ma, CQ',dict(H8,cq=3)),('hien tai + sap 40%',dict(st=.4))]
L18=dict(H8,lw=.18);L15=dict(H8,lw=.15)
S['6']=[('L20 lo #%d'%s,dict(H8,mis=(s,.15))) for s in range(4)]+[('L15 lo #%d'%s,dict(L15,mis=(s,.15))) for s in range(4)]
S['7']=[('L18 lo #%d'%s,dict(L18,mis=(s,.15))) for s in range(4)]+[('L18 truot',dict(L18,k=SLP)),('L18 300tr',dict(L18,k=dict(cap0=.3))),('L18 2ty',dict(L18,k=dict(cap0=2.))),('L18 66 3x15',dict(L18,s6=3))]
S['8']=[('L15 truot',dict(L15,k=SLP)),('L15 300tr',dict(L15,k=dict(cap0=.3))),('L15 2ty',dict(L15,k=dict(cap0=2.))),('L15 sap 5x4',dict(L15,st=.2)),('L18 sap 5x4',dict(L18,st=.2)),('L18 bo VIC-dan',dict(L18,dd=0.)),('L18 7 ma',dict(L18,m=7)),('L18 10 ma',dict(L18,m=10))]
if __name__=='__main__':
    with Pool(4) as p:
        for r in p.imap(r7,S[PP_],1): print('%-38s'%r[0],'16-21 %.1f/%.1f | 22+ %.1f/%.1f | ca %.1f/%.1f'%tuple(r[1]),'lenh %d lo10 %d'%r[2:4],'ma %.1f/%d'%r[4],'w1 %d%%'%r[5],r[6],r[7],flush=True)
