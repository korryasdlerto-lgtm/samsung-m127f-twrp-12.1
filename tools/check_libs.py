import subprocess,glob,os,sys
r=sys.argv[1]; V=r+'/vendor'; paths=[V+'/lib64',V+'/lib64/hw',r+'/system/lib64']
c={}
def D(p):
    if p in c: return c[p]
    o=subprocess.run(['readelf','-dW','--dyn-syms',p],capture_output=True,text=True).stdout
    need=[];d=set();u=set()
    for l in o.splitlines():
        if '(NEEDED)' in l: need.append(l.split('[')[1].split(']')[0]); continue
        f=l.replace('<OS specific>: 10','IFUNC').split()
        if len(f)>=8 and f[0][:-1].isdigit() and f[0].endswith(':'):
            n=f[7].split('@')[0]
            if f[6]=='UND': 
                if f[4]!='WEAK': u.add(n)
            else: d.add(n)
    c[p]=(need,d,u); return c[p]
bad=0
for p in glob.glob(V+'/bin/*')+glob.glob(V+'/bin/hw/*')+glob.glob(V+'/lib64/hw/*'):
    if os.path.isdir(p): continue
    seen=[];q=[p];miss=set()
    while q:
        x=q.pop(0)
        if x in seen: continue
        seen.append(x)
        for n in D(x)[0]:
            f=next((a+'/'+n for a in paths if os.path.exists(a+'/'+n)),None)
            q.append(f) if f else miss.add(n)
    a=set().union(*[D(x)[1] for x in seen]); un={os.path.basename(x):sorted(D(x)[2]-a-{''}) for x in seen}; un={k:v for k,v in un.items() if v}
    print(os.path.basename(p),len(seen),'libs; missing:',sorted(miss) or 'none','; undefined:',un or 'none'); bad+=bool(miss or un)
sys.exit(bool(bad))
