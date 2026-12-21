"""Produce immutable ATFC releases from checked upstream full packages.
The public archive contains only ATFC-owned launcher + metadata, not engine or personal media."""
from release import fetch,require,sha,source_tar,remote_releases,UP
import sys,os,re,json,zipfile,io,tomllib,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent
REV=int((ROOT/'revision.txt').read_text())
FILES=set((ROOT/'stock-files.txt').read_text().splitlines())
def select_full(meta):
 tag=meta['tag_name']
 require(not meta.get('draft') and not meta.get('prerelease') and re.fullmatch(r'v0\.8\.[1-9][0-9]*',tag),'new engine ABI requires review')
 v=tag[1:]
 name=f'LarpMoreBetter-{v}.zip'
 a,=[a for a in meta['assets'] if a['name']==name]
 require(a['browser_download_url']==f'https://github.com/{UP}/releases/download/{tag}/{name}','upstream origin')
 require(re.fullmatch(r'sha256:[0-9a-f]{64}',a.get('digest') or ''),'missing upstream SHA256')
 return v,a
def latest(up,published,revision=REV):
 stable=[m for m in up if not m.get('draft') and not m.get('prerelease') and re.fullmatch(r'v\d+\.\d+\.\d+',m.get('tag_name',''))]
 if not stable:return None
 m=max(stable,key=lambda m:tuple(map(int,m['tag_name'][1:].split('.'))))
 v,a=select_full(m)
 tag=f'v8.{v.split(".")[-1]}.{revision}'
 return None if tag in published else m
def inspect(meta,data):
 v,a=select_full(meta)
 require('sha256:'+sha(data)==a['digest'],'upstream archive SHA256')
 prefix=f'LarpMoreBetter-{v}/'
 with zipfile.ZipFile(io.BytesIO(data)) as z:
  require(len(z.infolist())==len(FILES) and set(z.namelist())=={prefix+f for f in FILES},'upstream file inventory changed')
  require(all(i.file_size<=512<<20 and not i.is_dir() for i in z.infolist()),'member limit')
  info=json.loads(z.read(prefix+'bin/version.json'))
  require(info['version']==info['min_launcher']==v and info['cache_epoch']=='v080-a' and info['config_schema']==1 and info['shader_hash']=='1b3ed57b2809074f3ad7d4a28fca95720ed75ce97af8cacba46905224044d077','motor/cache ABI changed')
  raw=z.read(prefix+'bin/SHA256SUMS.txt').decode('utf-8-sig')
  sums={l[66:]:l[:64] for l in raw.splitlines()}
  require(set(sums)==FILES-{'bin/SHA256SUMS.txt'},'checksum inventory changed')
  for k,h in sums.items():require(sha(z.read(prefix+k))==h,f'bad upstream checksum: {k}')
 return v,a
def package(meta,stock,exe,dest,revision=REV):
 v,a=inspect(meta,stock)
 require(exe.startswith(b'MZ') and len(exe)>100000 and b'Tolgahandmr/ATFC-Edition' in exe,'ATFC executable missing')
 manifest={'schema':1,'engine':v,'revision':revision,'upstream_sha256':a['digest'][7:],'launcher_sha256':sha(exe),'components':{'launcher':f'R{revision}','mfg':'1.7.3:optional','personal':'preserve'}}
 dest.mkdir(exist_ok=True,parents=True)
 out=dest/f'ATFC-{v}-R{revision}.zip'
 with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
  z.writestr('atfc-manifest.json',json.dumps(manifest,indent=2))
  z.writestr('larp-launcher.exe',exe)
 with zipfile.ZipFile(out) as z:require(not z.testzip() and z.read('larp-launcher.exe')==exe,'ATFC archive roundtrip')
 (dest/'ATFC-Setup.exe').write_bytes(exe)
 (dest/'SHA256SUMS.txt').write_text(sha(out.read_bytes())+'  '+out.name+'\n'+sha(exe)+'  ATFC-Setup.exe\n',encoding='ascii',newline='\n')
 return out
def full_package(meta,stock,exe,dest,revision=REV):
 """Produce a fresh-install ZIP, with no third-party personal media."""
 v,a=inspect(meta,stock)
 name=f'ATFC-{v}-R{revision}.zip'
 with zipfile.ZipFile(dest/name) as overlay:
  m=json.loads(overlay.read('atfc-manifest.json'))
  require(overlay.read('larp-launcher.exe')==exe and m['launcher_sha256']==sha(exe)
          and m['upstream_sha256']==a['digest'][7:] and m['revision']==revision,'overlay mismatch')
 out=dest/f'ATFC-Full-{v}-R{revision}.zip'
 source=dest/f'ATFC-source-{v}-R{revision}.tar.gz'
 require(source.is_file(),'missing source archive')
 root='ATFC-Edition/'
 with zipfile.ZipFile(io.BytesIO(stock)) as original,zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
  for member in original.infolist():
   p=member.filename.removeprefix(f'LarpMoreBetter-{v}/')
   if p=='recomplauncher.json':continue
   b=original.read(member)
   if p=='larp-launcher.exe':b=exe
   if p=='bin/SHA256SUMS.txt':
    sums={l[66:]:l[:64] for l in b.decode('utf-8-sig').splitlines()}
    sums.pop('recomplauncher.json',None);sums['larp-launcher.exe']=sha(exe)
    b=''.join(f'{h}  {k}\n' for k,h in sorted(sums.items())).encode()
   z.writestr(root+p,b)
  z.writestr(root+'bin/atfc-release.json',json.dumps(m,indent=2))
  z.writestr(root+'ATFC/repo.txt','Tolgahandmr/ATFC-Edition\n')
  z.write(source,root+'ATFC-Notices/'+source.name)
  z.write(ROOT/'LICENSE',root+'ATFC-Notices/ATFC-LICENSE.txt')
  z.writestr(root+'ATFC-OKU.txt','ATFC Edition\nZIP dosyasını boş bir klasöre çıkar, larp-launcher.exe çalıştır. Oyun verilerini seç. TR Kur ve MFG Kur isteğe bağlı. Kişisel medya ve TR arşivi dahil değildir.\n'.encode('utf-8-sig'))
 with zipfile.ZipFile(out) as z:
  require(not z.testzip(),'full package CRC')
  require(sha(z.read(root+'larp-launcher.exe'))==sha(exe),'full launcher')
  require(sha(z.read(root+'bin/larp.exe'))==sha(zipfile.ZipFile(io.BytesIO(stock)).read(f'LarpMoreBetter-{v}/bin/larp.exe')),'full engine')
  require(not any(p.lower().endswith(('winmm.dll','calypsotr.dll','mfgunlocker.dll')) for p in z.namelist()),'optional files activated')
 with (dest/'SHA256SUMS.txt').open('a',encoding='ascii',newline='\n') as f:
  f.write(f'{sha(out.read_bytes())}  {out.name}\n{sha(source.read_bytes())}  {source.name}\n')
 return out

def main():
 action=sys.argv[1]
 if action=='poll':
  event=os.environ.get('GITHUB_EVENT_NAME')
  auto=os.environ.get('AUTO')=='yes';manual=os.environ.get('REHEARSAL')=='yes'
  if event=='schedule' and not auto:return
  ups=remote_releases(UP,os.environ.get('GH_TOKEN'))
  published=remote_releases(os.environ['GITHUB_REPOSITORY'],os.environ.get('GH_TOKEN'))
  m=latest(ups,set() if manual else {x['tag_name'] for x in published if not x.get('draft')})
  if not m:print('No pending ATFC release');return
  v,a=select_full(m);data=fetch(a['browser_download_url'],512<<20)
  inspect(m,data);Path('stock.zip').write_bytes(data)
  Path('latest.json').write_text(json.dumps(m),encoding='ascii')
  with open(os.environ['GITHUB_OUTPUT'],'a') as f:
   print('source=v'+v,file=f);print('tag=v8.'+v.split('.')[-1]+'.'+str(REV),file=f)
   print('rehearsal='+('yes' if manual else 'no'),file=f)
 elif action=='pack':
  src=Path('upstream/launcher');m=json.loads(Path('latest.json').read_text())
  v,_=select_full(m)
  require(tomllib.loads((src/'apps/larp-launcher/Cargo.toml').read_text(encoding='utf8'))['package']['version']==v,'wrong source tag')
  package(m,Path('stock.zip').read_bytes(),(src/'target/release/larp-launcher.exe').read_bytes(),Path('dist'))
  source_tar(src,Path(f'dist/ATFC-source-{v}-R{REV}.tar.gz'))
  full_package(m,Path('stock.zip').read_bytes(),(src/'target/release/larp-launcher.exe').read_bytes(),Path('dist'))
 else:raise ValueError(action)
if __name__=='__main__':main()
