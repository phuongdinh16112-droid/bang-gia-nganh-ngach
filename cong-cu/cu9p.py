THEM=[True]
def VA(s):
    for a,b in (("                if h['k'] not in sfks: continue\n                j=sy[h['s']];","                if h['s'] not in sy: continue\n                h.setdefault('i',i);j=sy[h['s']]\n                if 'liq' not in h: h['liq']=float(np.nanmean(C[j,i-20:i]*V[j,i-20:i]))/1e9\n                "),("i<h['e']-1 and ok(j,i):","i<h['e']-1 and ok(j,i) and (h['k']=='LN' or THEM[0] and not(i>h['e']-5 or C[j,i-1]/C[j,i-2]-1>=.03 or C[j,i-1]/C[j,i-6]-1>=.07 or C[j,i-1]>=.98*np.nanmax(H[j,i-20:i]))):")):
        assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
    return s
class PL(list):
    log=[]
    def append(self,h): PL.log.append(h.copy());PL.log[-1]['h']=h;super().append(h)
_h=open('h4.py').read();_a0='_y="am=(min(max';assert _h.count(_a0)==1
_h=_h.replace(_a0,'assert _s.count("pos=[]")==1;_s=_s.replace("pos=[]","pos=PL()");_s=VA(_s)\n'+_a0)
exec(_h[:_h.index("\nG=[('GOC',{}),('ro")])
if __name__=='__main__':
    for n,k in(('300',dict(cap0=.3)),('500',dict(cap0=.5)),('1ty',{}),('2ty',dict(cap0=2.)),('1ty truot',SLP)):
        for m in(False,True): THEM[0]=m;print(n,'THEM' if m else 'cu',f3(go(dict(LNC=1.,lo=.25),**k)))
    # rieng PP1
    _E=dict(EV);
    for i in list(EV): EV[i]=[x for x in EV[i] if x[0]=='PP1']
    for m in(False,True): THEM[0]=m;print('PP1 rieng',m,f3(go(dict(LNC=1.,lo=.25))))
