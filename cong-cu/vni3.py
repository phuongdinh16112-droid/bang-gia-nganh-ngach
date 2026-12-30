_t=open('vni2.py').read(); exec(_t[:_t.index('\nif __name__')])
g=np.zeros(C.shape); g[:,1:]=C[:,1:]/C[:,:-1]-1
TR=np.array([np.nansum((lq[:,i]>=2)&(C[:,i]>=H[:,i]*.9999)&(g[:,i]>=.065)) /max(1,(lq[:,i]>=2).sum()) for i in range(N)])*100
def ev3(X_,k,wait=10):   # VNI rơi X trong 10 phiên, rồi chờ phiên có ≥k% mã thanh khoản đóng cửa trần
    out=[];nx=0;arm=-99
    for i in range(Y0,N-3):
        if vc[i]/vc[i-10]-1<=X_: arm=i
        if i>=nx and i-arm<=wait and TR[i]>=k: out.append(i);nx=i+20;arm=-99
    return out
OLD=cst(Q0)
def cs3(O,cb,cs_): return cs2(O,cb,cs_)
if __name__=='__main__':
    print('% mã trần: trung vị',round(float(np.median(TR[Y0:])),1),'25/75',np.percentile(TR[Y0:],[75,90,95]).round(1),'5 phiên cuối',TR[-5:].round(1))
    for X_ in (-.07,-.08,-.09):
        for k in (3,5,8,12):
            o,inf=mk2(ev3(X_,k),'rơi mạnh'); print(f'VNI {X_:.0%} + ≥{k}% mã trần: {len(inf):2d} đợt lãi {sum(r>0 for _,r in inf):2d} |',f(run('QFnopre',LN+CQ+cst(o),1,'them')))
    NW,inf=mk2(evs('VNI',10,-.09),'rơi mạnh'); N8,_=mk2(evs('VNI',10,-.08),'rơi mạnh'); N10,_=mk2(evs('VNI',10,-.10),'rơi mạnh'); print('VNI -9%',inf)
    # cả hai: báo khi một trong hai điều kiện xảy ra
    e1=set(evs('VNI',10,-.09)); e2=set(evs('TT',10,-.12,20,.015)); al=[]; 
    for i in sorted(e1|e2):
        if not al or i-al[-1]>=20: al.append(i)
    BO,infb=mk2(al,'rơi mạnh'); print('cả hai',len(al),infb)
    for n,fl,ln,tag,acc,(cb,cs_) in SET:
        P=json.load(open(f'bn1/lq/{fl}.json')); b0={(p['b'],p['s']) for p in json.load(open(f'bn1/lq/{ln}.json'))}
        B=[p for p in P if (p['b'],p['s']) in b0 and d30(p) and not bad(p['s'],p['b'])]+[p for p in P if (p['b'],p['s']) not in b0 and not bad(p['s'],p['b'])]
        print(f'{n:15s}',' | '.join(f'{lb} {f(run(tag,B+cs2(o,cb,cs_),acc,"them"))}' for lb,o in (('đang chạy',Q0),('-8%',N8),('-9%',NW),('-10%',N10),('cả hai',BO))))
    o=json.load(open('vni_ohlc.json')); c=[x[4] for x in o]; print('−9%:',[(d,round(c[-10+k]*.91)) for k,d in enumerate(['28/12','29/12','30/12','31/12','04/01','05/01'])])
