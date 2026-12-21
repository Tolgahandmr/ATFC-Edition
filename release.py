"""ATFC patch releases. Never copy a user's install into a release."""
import hashlib,json,os,re,subprocess,sys,tarfile,tomllib,urllib.request,zipfile
from pathlib import Path
UP='larp-more-better/larp-more-better'
NAMES={'bin/BUILD.txt','bin/SHA256SUMS.txt','bin/larp-znver5.exe','bin/larp.exe','bin/shader-replace/MANIFEST.json','bin/version.json','larp-launcher.exe'}
def require(ok,what):
 if not ok:raise ValueError(what)
def sha(b):return hashlib.sha256(b).hexdigest()
def fetch(url,maxsize=8<<20):
 with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'ATFC-builder'}),timeout=120) as r:
  b=r.read(maxsize+1)
 require(len(b)<=maxsize,'download too large')
 return b
def select(meta):
 tag=meta['tag_name']
 require(not meta.get('draft') and not meta.get('prerelease') and re.fullmatch(r'v0\.8\.[1-9][0-9]*',tag),'manual migration needed')
 v=tag[1:];old='0.8.'+str(int(v.split('.')[-1])-1)
 name=f'LarpMoreBetter-{v}-dropin-from-{old}.zip'
 a,=[a for a in meta['assets'] if a['name']==name]
 require(a['browser_download_url']==f'https://github.com/{UP}/releases/download/{tag}/{name}','origin')
 require(re.fullmatch('sha256:[0-9a-f]{64}',a.get('digest') or ''),'missing release digest')
 return v,old,a
def unpack(meta,data):
 v,old,a=select(meta)
 require('sha256:'+sha(data)==a['digest'],'digest mismatch')
 import io
 with zipfile.ZipFile(io.BytesIO(data)) as z:
  require(len(z.namelist())==7 and set(z.namelist())==NAMES,'unknown or duplicate file')
  require(all(x.file_size<256<<20 for x in z.infolist()),'member size')
  files={p:z.read(p) for p in NAMES}
 info=json.loads(files['bin/version.json'])
 require(info['version']==info['min_launcher']==v and info['cache_epoch']=='v080-a' and info['config_schema']==1 and info['shader_hash']=='1b3ed57b2809074f3ad7d4a28fca95720ed75ce97af8cacba46905224044d077','incompatible manifest')
 sums={line[66:]:line[:64] for line in files['bin/SHA256SUMS.txt'].decode('utf-8-sig').splitlines()}
 for p,b in files.items():
  if p!='bin/SHA256SUMS.txt':require(sums.get(p)==sha(b),p)
 return v,old,files
def package(meta,data,exe,dest):
 v,old,f=unpack(meta,data)
 require(exe.startswith(b'MZ') and len(exe)>100000 and b'ATFC/repo.txt' in exe,'missing ATFC launcher')
 p='bin/SHA256SUMS.txt'
 prev=sha(f['larp-launcher.exe']).encode()+b'  larp-launcher.exe'
 require(f[p].count(prev)==1,'launcher checksum')
 f[p]=f[p].replace(prev,sha(exe).encode()+b'  larp-launcher.exe')
 f['larp-launcher.exe']=exe
 dest.mkdir(exist_ok=True)
 out=dest/f'ATFC-{v}-from-{old}.zip'
 with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
  for k in sorted(f):z.writestr(k,f[k])
 with zipfile.ZipFile(out) as z:
  require(set(z.namelist())==NAMES and all(z.read(k)==b for k,b in f.items()),'zip roundtrip')
 (dest/'SHA256SUMS.txt').write_text(sha(out.read_bytes())+'  '+out.name+'\n',encoding="ascii",newline="\n")
 return out
def source_tar(src,dest):
 with tarfile.open(dest,'w:gz') as t:
  for x in sorted(src.rglob('*')):
   rel=x.relative_to(src)
   if rel.parts[0] in {'vendor','target','.cargo','.git'}:continue
   if x.is_file() and not x.is_symlink():t.add(x,arcname='launcher/'+rel.as_posix())
  t.add(src.parent/'LICENSE',arcname='LICENSE')
  t.add('README.md',arcname='ATFC.md')
BASELINE=1
def next_release(upstream,published):
 """Do not skip intermediate versions. Baseline is installed separately."""
 stable={int(x['tag_name'].split('.')[-1]):x for x in upstream
         if not x.get('draft') and not x.get('prerelease')
         and re.fullmatch(r'v0\.8\.[1-9][0-9]*',x.get('tag_name',''))}
 if not stable or max(stable)<=BASELINE:return None
 for n in range(BASELINE+1,max(stable)+1):
  tag=f'v0.8.{n}'
  if tag in published:continue
  require(n in stable,f'missing upstream release {tag}; manual inspection required')
  return stable[n]
 return None
def remote_releases(repo,token=None):
 url=f'https://api.github.com/repos/{repo}/releases?per_page=100'
 # GitHub API requests on the Actions runner should use the job token for its own repo.
 headers={'User-Agent':'ATFC-builder','Accept':'application/vnd.github+json'}
 if token:headers['Authorization']='Bearer '+token
 with urllib.request.urlopen(urllib.request.Request(url,headers=headers),timeout=45) as response:
  data=json.load(response)
  require(isinstance(data,list),'bad release feed')
  require('rel="next"' not in response.headers.get('Link',''),'too many releases; manual migration needed')
  return data
def main():
 if sys.argv[1]=='poll':
  event=os.environ.get('GITHUB_EVENT_NAME')
  auto=os.environ.get('AUTO')=='yes'
  manual=os.environ.get('REHEARSAL')=='yes'
  if event=='schedule' and not auto:return
  upstream=remote_releases(UP)
  if manual and event=='workflow_dispatch':
   meta=next((x for x in upstream if x.get('tag_name')=='v0.8.1'),None)
   require(meta is not None,'0.8.1 rehearsal unavailable')
  else:
   published=remote_releases(os.environ['GITHUB_REPOSITORY'],os.environ.get('GH_TOKEN'))
   tags={r['tag_name'] for r in published if not r.get('draft') and not r.get('prerelease')}
   meta=next_release(upstream,tags)
   if meta is None:
    print('No pending compatible ATFC releases.')
    return
  v,old,a=select(meta)
  data=fetch(a['browser_download_url'],256<<20)
  unpack(meta,data)
  Path('delta.zip').write_bytes(data)
  Path('latest.json').write_text(json.dumps(meta),encoding='ascii')
  with open(os.environ['GITHUB_OUTPUT'],'a') as f:
   print('tag=v'+v,file=f)
   print('rehearsal='+('yes' if manual else 'no'),file=f)
 else:
  src=Path('upstream/launcher')
  meta=json.loads(Path('latest.json').read_text())
  v=select(meta)[0]
  require(tomllib.loads((src/'apps/larp-launcher/Cargo.toml').read_text(encoding='utf8'))['package']['version']==v,'wrong source version')
  package(meta,Path('delta.zip').read_bytes(),(src/'target/release/larp-launcher.exe').read_bytes(),Path('dist'))
  source_tar(src,Path(f'dist/ATFC-source-{v}.tar.gz'))
if __name__=='__main__':main()
