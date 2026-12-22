import json,sys,os,urllib.request as u
H={'User-Agent':'asset-client'}
def g(url,p=None):
    r=u.urlopen(u.Request(url,headers=H),timeout=50).read()
    if p: os.makedirs(os.path.dirname(p) or '.',exist_ok=True);open(p,'wb').write(r)
    return r
for a in sys.argv[1:]:
    kind,n,res=a.split(':');F=json.loads(g(f'https://api.polyhaven.com/files/{n}'))
    if kind=='h': g(F['hdri'][res]['hdr']['url'],f'{n}.hdr')
    if kind=='t':
        for k in F:
            if k.lower() in('diffuse','nor_gl','rough','displacement') : g(F[k][res]['jpg']['url'],f'{n}/{k.lower()}.jpg')
    if kind=='m':
        x=F['gltf'][res]['gltf'];g(x['url'],f'{n}/{n}.gltf')
        for p,i in x['include'].items(): g(i['url'],f'{n}/{p}')
    print(n,'ok',flush=True)
