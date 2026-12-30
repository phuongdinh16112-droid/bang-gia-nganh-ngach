import urllib.request,urllib.parse,re,json,html,subprocess,os,unicodedata,sys
from concurrent.futures import ThreadPoolExecutor
os.environ['OMP_THREAD_LIMIT']='1'
G=lambda u:urllib.request.urlopen(urllib.request.Request(urllib.parse.quote(u,safe=':/?=&%'),headers={'User-Agent':'Mozilla/5.0'}),timeout=50).read()
n=lambda s:unicodedata.normalize('NFD',s.replace('đ','d').replace('Đ','D')).encode('ascii','ignore').decode().lower()
def tin(s):
    o=[]
    for t in(1,2):
        for pg in range(1,4):
            try: h=G(f'https://cafef.vn/du-lieu/Ajax/Events_RelatedNews_New.aspx?symbol={s}&floorID=0&configID=0&PageIndex={pg}&PageSize=60&Type={t}').decode('utf8','ignore')
            except Exception: continue
            o+=[(m[1],html.unescape(m[3])) for m in re.finditer(r'(\d\d/\d\d/\d{4})[^<]*</span>.*?href=[\'"]([^\'"]+)[\'"][^>]*title="(.*?)">',h,re.S)]
    return s,[x for x in dict.fromkeys(o) if x[0][-4:]=='2026' and re.search('cổ đông lớn|mua|bán|giao dịch cổ phiếu|sở hữu|thoái',x[1],re.I)][:14]
def bc(s):
    d=json.loads(G(f'https://cafef.vn/du-lieu/Ajax/PageNew/FileBCTC.ashx?Symbol={s}&Type=1&Year=2026'));L=re.findall(r'https?://[^"\s]+\.pdf',json.dumps(d));L=[u for u in L]
    q=[u for u in L if re.search(r'q3|quy_?3|3q|Q3',u,re.I)] or L;return s,q[:1],len(L)
def ocr(a):
    s,u=a;f=f'{s}_q3.pdf';open(f,'wb').write(G(u));np=int(re.search(r'Pages:\s+(\d+)',subprocess.run(['pdfinfo',f],capture_output=True,text=True).stdout)[1])
    t=subprocess.run(['pdftotext','-layout',f,'-'],capture_output=True,text=True).stdout
    if len(t)<np*200:
        def pg(i):
            subprocess.run(['pdftoppm','-r','110','-gray','-f',str(i),'-l',str(i),'-singlefile',f,f'{s}q{i}']);return subprocess.run(['tesseract',f'{s}q{i}.pgm','-','-l','vie','--psm','6'],capture_output=True,text=True).stdout
        with ThreadPoolExecutor(4) as ex: t='\n'.join(ex.map(pg,range(max(1,np//2),np+1)))
    open(f'{s}_q3.txt','w').write(t);return s,np,len(t)
if __name__=='__main__':
    if sys.argv[1]=='tin':
        with ThreadPoolExecutor(5) as ex:
            for s,L in ex.map(tin,'SAB D2D TNC DHA SGN'.split()): print('##',s);[print('  ',*x) for x in L]
            for r in ex.map(bc,'SAB TNC SGN DHA D2D'.split()): print(r)
    else:
        for s in sys.argv[2:]:
            _,q,_=bc(s);print(ocr((s,q[0])) if q else (s,'khong co'),flush=True)
            L=[l for l in open(f'{s}_q3.txt') if l.strip()]
            for i,l in enumerate(L):
                if re.search(r'chi tiet von|von gop cua|vietnam beverage|america llc|co dong lon|vietjet|ho nai|\bcang hang khong.*\d{2}[,.]\d',n(l)): print('    ',l.strip()[:200])
