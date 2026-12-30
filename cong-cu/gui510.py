import json,re,subprocess,os,sys,unicodedata as u
from concurrent.futures import ThreadPoolExecutor
os.environ['OMP_THREAD_LIMIT']='1'
N=lambda t:''.join(c for c in u.normalize('NFD',t) if not u.combining(c)).lower()
def dl(s):
    d=json.loads(subprocess.run(['curl','-s','-m','30',f'https://cafef.vn/du-lieu/Ajax/PageNew/FileBCTC.ashx?Symbol={s}&Type=1&Year=0'],capture_output=True,text=True).stdout);d=d.get('Data') or d
    L=[x for x in d if (x.get('Time') or '')=='Q3/2026'];L.sort(key=lambda x:'hợp nhất' not in x['Name'])
    subprocess.run(['curl','-s','-m','60','-o',s+'.pdf',L[0]['Link'].replace(' ','%20')])
    x=subprocess.run(['pdftotext','-layout',s+'.pdf','-'],capture_output=True,text=True).stdout
    n=int(re.search(r'Pages:\s+(\d+)',subprocess.run(['pdfinfo',s+'.pdf'],capture_output=True,text=True).stdout)[1])
    if len(x)>20000: open(s+'-000.txt','w').write(x);return s,L[0]['Name'],n,'chu'
    subprocess.run(['pdftoppm','-r','100','-gray','-f','14','-l','32',s+'.pdf',s]);return s,L[0]['Name'],n,'anh'
with ThreadPoolExecutor(4) as ex:
    for r in ex.map(dl,sys.argv[1:]):print(*r,flush=True)
P=sorted(f for f in os.listdir('.') if f.endswith('.pgm') and not os.path.exists(f[:-4]+'.txt'))
def oc(f):subprocess.run(['tesseract',f,f[:-4],'-l','vie','--psm','6'],stderr=subprocess.DEVNULL)
with ThreadPoolExecutor(4) as ex:list(ex.map(oc,P))
for s in sys.argv[1:]:
    print('=====',s)
    for f in sorted(x for x in os.listdir('.') if x.startswith(s+'-') and x.endswith('.txt')):
        L=open(f).read().split('\n')
        for i,l in enumerate(L):
            if re.search('(tien gui co ky han|cho vay|trai phieu|chung chi tien gui|dau tu nam giu den ngay|chung khoan kinh doanh)',N(l)) and len(re.findall(r'\d{1,3}(?:[.,]\d{3}){2,}|\d{1,3}[.,]\d{3}',l)):print(f,'|',re.sub(r'\s+',' ',l)[:170])
