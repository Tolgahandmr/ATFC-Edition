// Calypso V3: only the exact user-supplied installer is recognized.
// Never execute the third-party EXE and never fetch it from an unofficial source.
use super::*;
use std::io::Read;
const EXE_SHA:&str="c5a4f99b645dd42876a44331b5e28a7659b93d776480cc39ddee58009d0232f9";
const ZIP_SHA:&str="3d01a20bb579de3b8de902430c269514e9026905b67fc5c48c7bfef2c34bba4f";
const PAYLOAD:[(&str,usize,usize,&str);4]=[
 ("CalypsoTR.dll",19073933,73728,"c1a32bfd030d1de6690347f73c6cb36a4910da25289341ee02f5818e3f7a206c"),
 ("CalypsoCeviri.bin",3623553,15450376,"eb0f8e42da87c84b5d4319099255dcbad92bc3b74f79bb462947a5abcd14d416"),
 ("CalypsoTRFont.gfx",3006197,617352,"a98fcbde3ee7d201eefaa6612af4dd7e5acb4477695716138eda02f8f9a84d11"),
 ("winmm.dll",19147665,57856,"8621d4621b8c46af4f0ce48cd573ad237cd517ddca9ccdb9e5b92c38d028122f"),
];
fn digest(b:&[u8])->String{format!("{:x}",Sha256::digest(b))}
pub fn cache(root:&Path)->PathBuf{root.join("ATFC/components/Calypso-V3.exe")}
pub fn zip_cache(root:&Path)->PathBuf{root.join("ATFC/components/Calypso-V3.zip")}
pub fn installed(root:&Path)->bool{
 PAYLOAD.iter().all(|(n,_,len,_)|root.join("bin").join(n).metadata().is_ok_and(|m|m.is_file()&&m.len()==*len as u64))
}
fn validated_exe(p:&Path)->Result<Vec<u8>> {
 ensure!(p.metadata()?.is_file()&&p.metadata()?.len()<32<<20,"Calypso dosyası çok büyük");
 let bytes=fs::read(p)?;
 let exe=if bytes.starts_with(b"PK") {
   ensure!(digest(&bytes)==ZIP_SHA,"Yalnızca gönderilen orijinal Calypso V3 ZIP destekleniyor");
   let mut z=zip::ZipArchive::new(std::io::Cursor::new(bytes))?;
   ensure!(z.len()==1,"Calypso arşiv içeriği farklı");
   let mut f=z.by_index(0)?;
   ensure!(f.is_file() && f.size()<32<<20,"Geçersiz Calypso yükleyicisi");
   let mut b=Vec::new();f.read_to_end(&mut b)?;b
 }else{bytes};
 ensure!(digest(&exe)==EXE_SHA,"Calypso V3 yükleyici özeti uyuşmuyor");
 for (n,off,len,hash) in PAYLOAD{ensure!(exe.get(off..off+len).is_some_and(|b|digest(b)==hash),"Calypso kaynağı hatalı: {n}");}
 Ok(exe)
}
pub fn install(root:&Path,source:&Path)->Result<()> {
 let _lock=crate::lock(root,".launcher-start.lock")?;
 ensure_idle_for_update(root)?;
 ensure!(!root.join(PENDING).exists(),"Bekleyen güncellemeyi tamamla");
 let ver=installed_version(root);
 ensure!(ver.trim_start_matches('v').starts_with("0.8."),"Bu Calypso V3 paketi için uyumluluk kontrolü gerekli");
 let exe=validated_exe(source)?;
 // Refuse unrelated proxy DLLs or modified translations rather than overwrite them.
 let mut targets=Vec::new();
 for (n,off,len,hash) in PAYLOAD{
  let path=crate::inside(root,&Path::new("bin").join(n))?;
  if path.exists(){ensure!(path.metadata()?.is_file()&&path.metadata()?.len()==len as u64&&digest(&fs::read(&path)?)==hash,"Çakışan dosya: {n}. Önce eski yamayı kendi kaldırıcı aracıyla kaldır.");}
  else{targets.push((path,off,len));}
 }
 let dst=crate::inside(root,Path::new("ATFC/components/Calypso-V3.exe"))?;
 if !dst.exists(){fs::create_dir_all(dst.parent().unwrap())?;crate::atomic(&dst,&exe)?;}
 else{ensure!(digest(&fs::read(&dst)?)==EXE_SHA,"Yerel Calypso önbelleği değişmiş");}
 let mut done:Vec<PathBuf>=Vec::new();
 for (path,off,len) in targets{
  if let Err(e)=crate::atomic(&path,&exe[off..off+len]){
   for q in done.iter().rev(){let _=fs::remove_file(q);}
   return Err(e);
  }
  done.push(path);
 }
 Ok(())
}
pub fn remove(root:&Path)->Result<()> {
 let _lock=crate::lock(root,".launcher-start.lock")?;
 ensure_idle_for_update(root)?;
 ensure!(!root.join(PENDING).exists(),"Bekleyen güncellemeyi tamamla");
 let mut targets=Vec::new();
 for (n,_,len,hash) in PAYLOAD{
  let p=crate::inside(root,&Path::new("bin").join(n))?;
  if p.exists(){ensure!(p.metadata()?.is_file()&&p.metadata()?.len()==len as u64&&digest(&fs::read(&p)?)==hash,"Farklı dosya bulundu: {n}. Dosyalar korunuyor.");targets.push((n,p));}
 }
 let base=crate::inside(root,Path::new("ATFC/calypso-backups"))?;fs::create_dir_all(&base)?;
 let backup=tempfile::Builder::new().prefix("removed-").tempdir_in(&base)?.keep();
 let mut moved:Vec<(PathBuf,PathBuf)>=Vec::new();
 // Unload proxy first; other files follow. Every original file is recoverable.
 targets.reverse();
 for (n,p) in targets{
  let dst=backup.join(n);
  if let Err(e)=fs::rename(&p,&dst){
   for (a,b) in moved.iter().rev(){let _=fs::rename(b,a);}
   return Err(e.into());
  }
  moved.push((p,dst));
 }
 Ok(())
}
#[cfg(test)]
#[test]
fn calypso_real_optional_roundtrip()->Result<()>{
 let Ok(source)=std::env::var("ATFC_CALYPSO_ZIP")else{return Ok(())};
 let d=tempfile::tempdir()?;let root=d.path();
 fs::create_dir_all(root.join("bin/mfg"))?;
 fs::write(root.join("bin/version.json"),br#"{"version":"0.8.1"}"#)?;
 fs::write(root.join("bin/mfg/MFGUnlocker.dll"),b"keep MFG")?;
 assert!(!installed(root));
 fs::write(root.join("bin/winmm.dll"),b"different proxy")?;
 assert!(install(root,Path::new(&source)).is_err());
 assert_eq!(fs::read(root.join("bin/winmm.dll"))?,b"different proxy");
 fs::remove_file(root.join("bin/winmm.dll"))?;
 install(root,Path::new(&source))?;assert!(installed(root));
 remove(root)?;assert!(!installed(root));
 assert_eq!(fs::read(root.join("bin/mfg/MFGUnlocker.dll"))?,b"keep MFG");
 install(root,&cache(root))?;assert!(installed(root));
 Ok(())
}
