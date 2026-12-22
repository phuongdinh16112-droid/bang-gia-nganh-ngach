import json,urllib.request,time,sys
kind,sym,res,out=sys.argv[1:5]
U="https://services.entrade.com.vn/chart-api/v2/ohlcs/"+kind+"?from={}&to={}&symbol="+sym+"&resolution="+res
now=int(time.time()); t=int(time.mktime((2019,1,1,0,0,0,0,0,0))); B={}
while t<now:
    e=min(t+86400*20,now); d={}
    for k in range(4):
        try: d=json.load(urllib.request.urlopen(urllib.request.Request(U.format(t,e),headers={"User-Agent":"Mozilla/5.0"}),timeout=40)); break
        except Exception: time.sleep(3)
    for i in range(len(d.get("t",[]))): B[d["t"][i]]=[d["t"][i],d["o"][i],d["h"][i],d["l"][i],d["c"][i],d["v"][i]]
    t=e
R=sorted(B.values()); json.dump(R,open(out,"w")); print(out,len(R),time.strftime("%Y-%m-%d",time.gmtime(R[0][0])))
