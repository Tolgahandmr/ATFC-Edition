// Personal component import: does not participate in the public release feed.
use super::*;
use std::io::Read;
#[derive(serde::Deserialize)]
#[serde(deny_unknown_fields)]
struct Personal { schema:u32, engine:String, files:BTreeMap<String,String> }
fn owned(p:&str)->bool{
 matches!(p,"larp-launcher.exe"|"LMB-ATFC.ico"|"artwork/launcher_hero.png"|"ATFC/repo.txt"|"ATFC/loading.jpg"|"ATFC/play.wav"|"ATFC/play.mjpg"|"ATFC/welcome.wav"|"ATFC/welcome.bgra"|"ATFC/components/Calypso-V3.zip"|"bin/vise.ini"|"bin/xinput1_4.dll"|"bin/vise_core.dll"|"bin/vise-bundle.json"|"bin/plugins/gta6-custom-radio.asi")
 || p.starts_with("bin/plugins/gta6-custom-radio/") || p.starts_with("bin/profiles/") || p.starts_with("ATFC-Notices/")
}
fn keep_existing(p:&str)->bool {p.starts_with("bin/plugins/gta6-custom-radio/") || p=="bin/vise.ini" || p.starts_with("ATFC/") && p!="ATFC/repo.txt"}
pub fn import(root:&Path,path:&Path)->Result<usize>{
 let _lock=crate::lock(root,".launcher-start.lock")?; ensure_idle_for_update(root)?;
 ensure!(!root.join(PENDING).exists(),"Önce bekleyen güncellemeyi tamamla");
 let mut z=zip::ZipArchive::new(fs::File::open(path)?)?;
 let mut f=z.by_name("personal-manifest.json")?;ensure!(f.size()<1<<20);
 let mut b=Vec::new();f.read_to_end(&mut b)?;drop(f);
 let m:Personal=serde_json::from_slice(&b)?;
 ensure!(m.schema==1 && m.engine==installed_version(root).trim_start_matches('v'),"Bu kişisel paket farklı LMB sürümüne ait");
 ensure!(z.len()==m.files.len()+1 && m.files.len()<1000,"Bileşen listesi uyuşmuyor");
 let stage=tempfile::Builder::new().prefix(".atfc-personal-").tempdir_in(root)?;
 let mut pending=Vec::new();let mut seen=BTreeSet::new();let mut total=0;
 for i in 0..z.len(){
  let mut f=z.by_index(i)?;let p=f.name().to_string();
  if p=="personal-manifest.json"{continue}
  validate_raw_zip_entry_name(&p)?;
  ensure!(f.is_file() && owned(&p) && seen.insert(p.to_ascii_lowercase()) && f.size()<256<<20,"Bilinmeyen kişisel dosya: {p}");
  let rel=f.enclosed_name().context("Geçersiz dosya yolu")?;
  for c in rel.components(){let std::path::Component::Normal(n)=c else{bail!("Geçersiz yol")};let n=n.to_string_lossy();ensure!(!n.starts_with('.')&&!n.ends_with([' ','.']),"Geçersiz yol");}
  let expected=m.files.get(&p).context("Eksik dosya özeti")?;
  total+=f.size();ensure!(total<1024<<20,"Kişisel paket çok büyük");
  let target=crate::inside(root,&rel)?;
  let mut bytes=Vec::new();f.read_to_end(&mut bytes)?;
  ensure!(&format!("{:x}",Sha256::digest(&bytes))==expected,"Dosya özeti hatası: {p}");
  if p=="bin/mfg/MFGUnlocker.dll" {ensure!(expected==crate::mfg_unlocker::RELEASE.dll_sha256,"MFG sürümü onaylanmadı");}
  if target.exists() && keep_existing(&p){continue}
  if target.exists() && fs::read(&target)?==bytes{continue}
  ensure!(!target.exists() || target.is_file(),"Hedef dosya değil");
  let file=stage.path().join("new").join(&rel);fs::create_dir_all(file.parent().unwrap())?;fs::write(&file,bytes)?;
  pending.push((rel,file,target));
 }
 // Update the stock launcher checksum without modifying any other entry.
 if let Some((_,new,_))=pending.iter().find(|(p,_,_)|p==Path::new("larp-launcher.exe")){
  let rel=PathBuf::from("bin/SHA256SUMS.txt");let target=crate::inside(root,&rel)?;
  if target.exists(){let mut sums=parse_sha256sums(&fs::read_to_string(&target)?)?;
   sums.insert("larp-launcher.exe".into(),format!("{:x}",Sha256::digest(fs::read(new)?)));
   let file=stage.path().join("new").join(&rel);
   fs::create_dir_all(file.parent().unwrap())?;
   fs::write(&file,sums.into_iter().map(|(p,h)|format!("{h}  {p}\n")).collect::<String>())?;
   pending.push((rel,file,target));
  }
 }
 let backup_base=crate::inside(root,Path::new("ATFC-backups"))?;fs::create_dir_all(&backup_base)?;
 let backup=tempfile::Builder::new().prefix("personal-").tempdir_in(&backup_base)?.keep();
 // Save every target BEFORE touching the installation.
 for (rel,_,dst) in &pending{
  if dst.exists(){let old=backup.join(rel);fs::create_dir_all(old.parent().unwrap())?;fs::copy(dst,old)?;}
  fs::create_dir_all(dst.parent().unwrap())?;
 }
 fs::write(backup.join("changed.txt"),pending.iter().map(|(p,_,_)|format!("{}\n",p.display())).collect::<String>())?;
 let mut done=Vec::new();
 for (rel,new,dst) in &pending{
  if let Err(e)=replace_staged_file(new,dst){
   // Each finished replacement is reversible. Preserve the backup if restore fails.
   let mut errors=Vec::new();
   for (r,d) in done.iter().rev(){let old=backup.join(r);let result=if old.exists(){fs::copy(&old,d).map(|_|())}else{fs::remove_file(d)};if let Err(e)=result{errors.push(e.to_string());}}
   bail!("Kurulum durduruldu: {e}; yedek: {}; geri yükleme hataları: {errors:?}",backup.display());
  }
  done.push((rel.clone(),dst.clone()));
 }
 Ok(done.len())
}
#[cfg(test)]
#[test]
fn atfc_personal_real_optional()->Result<()>{
 let Ok(path)=std::env::var("ATFC_PERSONAL_ZIP")else{return Ok(())};
 let d=tempfile::tempdir()?;let root=d.path();
 fs::create_dir_all(root.join("bin"))?;
 fs::write(root.join("bin/version.json"),br#"{"version":"0.8.1"}"#)?;
 fs::write(root.join("larp-launcher.exe"),b"old")?;
 fs::create_dir_all(root.join("data"))?;
 fs::write(root.join("data/save"),b"my save")?;
 assert!(import(root,Path::new(&path))?>0);
 assert!(root.join("ATFC/components/Calypso-V3.zip").is_file());
 assert!(root.join("bin/plugins/gta6-custom-radio.asi").is_file());
 assert!(!root.join("bin/winmm.dll").exists());
 assert!(!root.join("bin/mfg/MFGUnlocker.dll").exists());
 assert_eq!(fs::read(root.join("data/save"))?,b"my save");
 assert_eq!(import(root,Path::new(&path))?,0);
 Ok(())
}
