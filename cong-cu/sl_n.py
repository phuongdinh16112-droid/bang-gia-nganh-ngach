# cat lo: SLX=(nguong theo nhom, che do) che do 0: ban ngay cuoi phien cham nguong (ATC), 1: ban cuoi phien hom sau; tu phien thu 3 (hang ve)
import sys
_q=open('td_va2.txt').read()
_new='''    a="            if i>=h['e']:\\n                if h['k']=='PP1': am=h['c']*(1+h['t'][3]-ppx)\\n";assert s.count(a)==1
    for u,w in (("if am>0 and o>0: cash-=am;pos.append(dict(k='SAP'","if am>0 and o>0 and NM(pos,p['s'],am/eq,'SAP'): cash-=am;pos.append(dict(k='SAP'"),("if am>0: cash-=am;pos.append(dict(k='PP1'","if am>0 and NP(pos,t[2],am/eq): cash-=am;pos.append(dict(k='PP1'"),("if am>0: cash-=am;pos.append(dict(k='LN'","if am>0 and NM(pos,p['s'],am/eq,'LN'): cash-=am;pos.append(dict(k='LN'"),("if am>0: cash-=am;pos.append(dict(k='CQ'","if am>0 and NM(pos,p['s'],am/eq,p.get('g','CQ')): cash-=am;pos.append(dict(k='CQ'")):
        assert s.count(u)==1,(u,s.count(u));s=s.replace(u,w)
    s=s.replace(a,"""            _x=SLX[0].get(h.get('g') if h.get('g') in('S6','DD') else h['k'])
            if _x and i<h['e'] and h['s'] in sy and ok(sy[h['s']],i):
                h.setdefault('i',i);_c=pr(h['s'],i)
                if h['k']=='PP1': _b=h['t'][7]*1000
                else: _b=h['c']*(1-BC)/h['q'] if h['q'] else 0
                if h.get('sl') or (SLX[1]==0 and i>=h['i']+3 and _b and _c<=_b*(1-_x)):
                    _p=_c
                    if _c/C[sy[h['s']],i-1]-1<=-(BD(h['s'])-.008) and i+1<N: _p=min(_c,O[sy[h['s']],i+1])
                    SLN[0]+=1;SLN.append((h['s'],h['k'],h.get('i'),h['t'][0] if h['k']=='PP1' else '',i,_p,_b))
                    am=h['c']*(_p/_b*(1-BC)*(1-SC_)-ppx) if h['k']=='PP1' else h['q']*_p*(1-SC_)
                    recv(i,am);pos.remove(h)
                    if h.get('a'): a=h['a'];recv(i,a['q']*_p*(1-SL-sfs)*(1-TX-FE));h['a']=None
                    continue
                if SLX[1]==1 and i>=h['i']+2 and _b and _c<=_b*(1-_x): h['sl']=1
"""+a)
'''
src=open('td_eng3.py').read().replace("open('td_va2.txt').read()","open('td_va2_n.txt').read()")
i=_q.rindex('    return s');open('td_va2_n.txt','w').write(_q[:i]+_new+_q[i:])
import builtins;_opx=builtins.open
def opx_(f,*a,**k): return _opx('td_eng3_n.py' if f=='td_eng3.py' else f,*a,**k)
_opx('td_eng3_n.py','w').write(src.replace("_q=open('cu9p.py').read()","_q=open('cu9p.py').read().replace('class PL(list):','SLX=[{},0];SLN=[0];from nmy import MXN,NM,NP\\nclass PL(list):',1)"))
builtins.open=opx_
exec(open('sg13.py').read().split("if __name__=='__main__'")[0])
B=(10,120,1,.2,50,0,0,1)
def jj(a):
    g,m,k=a;SLX[0]=dict(g);SLX[1]=m;SLN[0]=0;PL.log=[]
    r=j((B,k,.05,'n1'));return a,r[3],r[4],SLN[0]
if __name__=='__main__':
    P_=sys.argv[1];al=('PP1','LN','S6','SAP','CQ')
    if P_=='A': S=[((),0,{})]+[(tuple((g,x) for g in al),m,{}) for x in(.07,.10,.15,.20) for m in(0,1)]
    if P_=='B': S=[(((g,x),),0,{}) for g in al[:4] for x in(.07,.10,.15,.20)]
    if P_=='C': S=[(((g,x),),1,{}) for g in al[:4] for x in(.10,.15)]+[((),0,SLP)]+[(((g,.15),),0,SLP) for g in al[:4]]
    with Pool(4) as p:
        for a,f,y,n in p.imap(jj,S,1): print(dict(a[0]),'hom sau' if a[1] else 'ngay','truot' if a[2] else '','16-21 %.1f/%.1f | 22+ %.1f/%.1f | ca %.1f/%.1f'%tuple(f),'cat',n,[round(z,1) for z in y[-5:]],flush=True)
