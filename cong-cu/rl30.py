import os,json as J_
def mkRL():
    R=np.full(np.array(C).shape,np.nan)
    for s in sy:
        p=f'raw30/{s}.json'
        if not os.path.exists(p): continue
        w=np.zeros(R.shape[1])
        for d,c,dv,v_,tv in J_.load(open(p)):
            if d in IX and c: w[IX[d]]=(dv or 0)*c/1e9
        k=np.cumsum(w);R[sy[s],20:]=(k[20:]-k[:-20])/20
    return R
