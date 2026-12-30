def gqcap(capn=.20,mn=.01):   # đúng như alert.py: chia đều tiền trống cho mọi lệnh chờ, cả mã (mọi nhóm + phần mua thêm) không quá capn
    memo={}
    def part(i,h):
        f=sys._getframe(1).f_locals;eq=f['eq'];pos=f['pos']
        if memo.get('i')!=i:
            n=0
            for z in pos:
                if z['s'] not in sy or z.get('ns')==1 or z.get('a') and z is not h or 'i' not in z or i<z['i']+3 or i<z.get('free',0) or i>=z['e']-1: continue
                j=sy[z['s']]
                if z['k']!='LN' and (not THEM[0] or i>z['e']-5 or C[j,i-1]/C[j,i-2]-1>=.03 or C[j,i-1]/C[j,i-6]-1>=.07 or C[j,i-1]>=.98*np.nanmax(H[j,i-20:i])): continue
                n+=1
            memo.update(i=i,sh=max(f['cash'],0)/max(1,n))
        t=sum(z['v']+(z['a']['q']*pr(z['s'],i-1) if z.get('a') else 0) for z in pos if z['s']==h['s'])
        am=min(h['v'],memo['sh'],capn*eq-t);PK[0]=max(PK[0],(t+max(am,0))/eq if am>=mn*eq else 0);return am/h['v'] if am>=mn*eq else 0
    return part
PK=[0]
