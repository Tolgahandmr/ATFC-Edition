// Independent ATFC release channel. Engine binaries are fetched from upstream;
// the ATFC repository distributes only its launcher and verified manifest.
use super::*;
use std::io::{Read,Write,Seek,SeekFrom};
pub const REPO:&str="Tolgahandmr/ATFC-Edition";
pub const API:&str="https://api.github.com/repos/Tolgahandmr/ATFC-Edition/releases?per_page=100";
const UP:&str="larp-more-better/larp-more-better";
const FILES:&str=include_str!("atfc-stock-files.txt");
const REV:u64=super::ATFC_REVISION;

fn release_id(tag:&str)->Option<(u64,u64)> {
 let v=Version::parse(tag.strip_prefix('v')?).ok()?;
 (v.major==8 && v.patch>0 && v.pre.is_empty() && v.build.is_empty()).then_some((v.minor,v.patch))
}
fn engine_patch(v:&str)->Option<u64>{
 let v=Version::parse(v.trim_start_matches('v')).ok()?;
 (v.major==0 && v.minor==8 && v.pre.is_empty()).then_some(v.patch)
}
fn expected(info:&ReleaseInfo,repo:&str)->Option<(String,u64)>{
 let (patch,rev)=release_id(&info.tag)?;
 let ver=format!("0.8.{patch}");
 let name=format!("ATFC-{ver}-R{rev}.zip");
 let prefix=format!("https://github.com/{repo}/releases/download/{}/",info.tag);
 if info.prerelease || !info.asset_parts.is_empty() || info.asset_name.as_deref()!=Some(&name)
 || info.asset_url.as_deref()!=Some(&format!("{prefix}{name}"))
 || !info.asset_sha256.as_deref().is_some_and(larp_settings::hash)
 || info.checksums_url.as_ref().is_some_and(|u|u!=&format!("{prefix}SHA256SUMS.txt")) {return None}
 Some((ver,rev))
}
pub fn matches(info:&ReleaseInfo,current:&str)->bool {
 let Some((v,r))=expected(info,REPO) else{return false};
 let Some(p)=engine_patch(current) else{return false};
 let n=engine_patch(&v).unwrap();
 n>p || (n==p && r>REV)
}
pub fn check(current:&str,opts:&UpdateCheckOptions<'_>,client:&dyn HttpClient)->Result<UpdateStatus>{
 let releases=fetch_releases_from(API,client)?;
 let best=releases.into_iter().filter(|r|matches(r,current)).max_by_key(|r|release_id(&r.tag));
 match best {
  Some(info) if !opts.ignore_skipped && opts.skipped_version.is_some_and(|s|s==info.tag)=>Ok(UpdateStatus::Skipped(format!("Skipped {}",info.tag))),
  Some(info)=>Ok(UpdateStatus::UpdateAvailable(info)),
  None=>Ok(UpdateStatus::UpToDate(current.to_owned()))
 }
}
pub fn latest(client:&dyn HttpClient)->Result<ReleaseInfo>{
 fetch_releases_from(API,client)?.into_iter().filter(|r|expected(r,REPO).is_some()).max_by_key(|r|release_id(&r.tag)).context("Doğrulanmış ATFC sürümü henüz yayınlanmadı")
}
#[derive(serde::Deserialize,serde::Serialize)]
#[serde(deny_unknown_fields)]
pub struct Manifest{
 pub schema:u32,pub engine:String,pub revision:u64,pub upstream_sha256:String,pub launcher_sha256:String,
 pub components:BTreeMap<String,String>,
}
fn manifest(z:&mut zip::ZipArchive<&mut std::fs::File>, info:&ReleaseInfo)->Result<Manifest>{
 let (engine,revision)=expected(info,REPO).context("Geçersiz ATFC sürümü")?;
 ensure!(z.len()==2,"ATFC paketi beklenmeyen dosyalar içeriyor");
 let mut names=BTreeSet::from(["larp-launcher.exe","atfc-manifest.json"]);
 for i in 0..z.len(){let f=z.by_index(i)?;ensure!(f.is_file() && names.remove(f.name()) && f.size()<64<<20,"Geçersiz ATFC dosyası");}
 let f=z.by_name("atfc-manifest.json")?;ensure!(f.size()<65536);
 let m:Manifest=serde_json::from_reader(f)?;
 ensure!(m.schema==1 && m.engine==engine && m.revision==revision && larp_settings::hash(&m.upstream_sha256) && larp_settings::hash(&m.launcher_sha256),"ATFC manifest uyuşmazlığı");
 ensure!(m.components==BTreeMap::from([("launcher".into(),format!("R{revision}")),("mfg".into(),"1.7.3:upstream".into()),("personal".into(),"preserve".into())]),"Bilinmeyen bileşen şeması");
 Ok(m)
}
fn build_combined(root:&Path, info:&ReleaseInfo, overlay:&mut std::fs::File, stock:&[u8])->Result<tempfile::NamedTempFile>{
 let mut z=zip::ZipArchive::new(overlay)?;
 let m=manifest(&mut z,info)?;
 ensure!(format!("{:x}",Sha256::digest(stock))==m.upstream_sha256,"LMB arşivi SHA-256 hatası");
 let mut launcher=Vec::new();z.by_name("larp-launcher.exe")?.read_to_end(&mut launcher)?;
 ensure!(launcher.starts_with(b"MZ") && format!("{:x}",Sha256::digest(&launcher))==m.launcher_sha256,"Launcher SHA-256 hatası");
 let mut source=zip::ZipArchive::new(std::io::Cursor::new(stock))?;
 let prefix=format!("LarpMoreBetter-{}/",m.engine);
 let mut allowed:BTreeSet<&str>=FILES.lines().collect();
 ensure!(source.len()==allowed.len(),"LMB dosya listesi değişti; uyumluluk kontrolü gerekli");
 let mut temp=tempfile::Builder::new().prefix(".atfc-combined-").tempfile_in(root)?;
 let mut w=zip::ZipWriter::new(temp.as_file_mut());
 let opt=zip::write::SimpleFileOptions::default().compression_method(zip::CompressionMethod::Stored);
 for i in 0..source.len(){
   let mut entry=source.by_index(i)?;
   let raw=entry.name().to_owned();
   let p=raw.strip_prefix(&prefix).context("LMB arşiv kökü değişti")?;
   ensure!(entry.is_file() && allowed.remove(p) && !is_protected_user_path(Path::new(p)) && entry.size()<=MAX_ENTRY_BYTES,"Beklenmeyen LMB dosyası: {p}");
   // Never let upstream recomplauncher config bypass ATFC's channel. Preserve existing
   // user's selection and launch options. Fresh installs use the ATFC launcher directly.
   if p=="recomplauncher.json" {continue}
   if p=="bin/version.json" {
     let mut b=Vec::new();entry.read_to_end(&mut b)?;
     let v:serde_json::Value=serde_json::from_slice(&b)?;
     ensure!(v["version"]==m.engine && v["min_launcher"]==m.engine && v["cache_epoch"]=="v080-a" && v["config_schema"]==1 && v["shader_hash"]=="1b3ed57b2809074f3ad7d4a28fca95720ed75ce97af8cacba46905224044d077","Motor/önbellek şeması değişmiş");
     w.start_file(p,opt)?;w.write_all(&b)?;
   } else if p=="larp-launcher.exe"{w.start_file(p,opt)?;w.write_all(&launcher)?;}
   else if p=="bin/SHA256SUMS.txt" {
     let mut text=String::new();entry.read_to_string(&mut text)?;
     let sums=parse_sha256sums(&text)?;
     ensure!(sums.contains_key("larp-launcher.exe"),"LMB checksum listesi eksik");
     let mut out=String::new();
     for (k,v) in sums {if k=="recomplauncher.json"{continue} out.push_str(&format!("{}  {}\n",if k=="larp-launcher.exe"{&m.launcher_sha256}else{&v},k));}
     w.start_file(p,opt)?;w.write_all(out.as_bytes())?;
   } else {
     w.start_file(p,opt)?;std::io::copy(&mut entry,&mut w)?;
   }
 }
 ensure!(allowed.is_empty(),"Eksik motor dosyası");
 w.start_file("bin/atfc-release.json",opt)?;w.write_all(&serde_json::to_vec_pretty(&m)?)?;
 w.finish()?;temp.as_file_mut().seek(SeekFrom::Start(0))?;
 Ok(temp)
}
pub fn combined(root:&Path, info:&ReleaseInfo, overlay:&mut std::fs::File, client:&dyn HttpClient,progress:Option<&Arc<Mutex<UpdateProgress>>>)->Result<tempfile::NamedTempFile>{
 let mut z=zip::ZipArchive::new(&mut *overlay)?;
 let m=manifest(&mut z,info)?;
 drop(z);overlay.seek(SeekFrom::Start(0))?;
 let url=format!("https://github.com/{UP}/releases/download/v{}/LarpMoreBetter-{}.zip",m.engine,m.engine);
 set_progress(progress,UpdateStage::Downloading,0,None,"LMB resmi paket indiriliyor…");
 let b=client.get_bytes_with_progress(&url,512<<20,&[],&mut |done,total|set_progress(progress,UpdateStage::Downloading,done,total,"LMB resmi paket indiriliyor…"))?;
 set_progress(progress,UpdateStage::Verifying,0,None,"LMB ve ATFC birleştiriliyor…");
 build_combined(root,info,overlay,&b)
}
pub fn install_new(root:&Path,client:&dyn HttpClient,progress:Option<&Arc<Mutex<UpdateProgress>>>)->Result<()> {
 ensure!(root.read_dir()?.next().is_none(),"Kurulum klasörü boş olmalı");
 let info=latest(client)?;
 let (mut z,_)=download_and_verify_release(root,&info,client,progress)?;
 let mut full=combined(root,&info,z.as_file_mut(),client,progress)?;
 apply_staged_update_reader(root,full.as_file_mut(),None,None,progress,replace_staged_file,replace_staged_file)?;
 let mfg=crate::mfg_unlocker::RELEASE.download(&client_adapter(client))?;
 mfg.install(root)?;
 fs::create_dir_all(root.join("ATFC"))?;
 fs::write(root.join("ATFC/repo.txt"),format!("{REPO}\n"))?;
 Ok(())
}
struct Adapter<'a>(&'a dyn HttpClient);
fn client_adapter(c:&dyn HttpClient)->Adapter<'_>{Adapter(c)}
impl HttpClient for Adapter<'_>{fn get_bytes(&self,url:&str,limit:usize)->Result<Vec<u8>>{self.0.get_bytes(url,limit)}}
#[cfg(test)]
#[test]
fn atfc_v3_channel_order(){
 let info=|p,r|{let tag=format!("v8.{p}.{r}");let name=format!("ATFC-0.8.{p}-R{r}.zip");
 parse_release_json(serde_json::json!({"tag_name":tag,"assets":[{"name":name,"browser_download_url":format!("https://github.com/{REPO}/releases/download/{tag}/{name}"),"digest":format!("sha256:{}","a".repeat(64))}]}).to_string().as_bytes()).unwrap()};
 assert!(!matches(&info(1,REV),"0.8.1"));assert!(matches(&info(1,REV+1),"0.8.1"));
 assert!(matches(&info(4,REV),"0.8.1"));assert!(!matches(&info(1,REV+1),"0.8.2"));
 assert!(!matches(&info(1,REV+1),"0.9.0"));
}
#[cfg(test)]
#[test]
fn atfc_v3_real_full_roundtrip()->Result<()> {
 let (Ok(stock),Ok(pack))=(std::env::var("ATFC_STOCK_ZIP"),std::env::var("ATFC_OVERLAY_ZIP")) else{return Ok(())};
 let stock=fs::read(stock)?;let data=fs::read(&pack)?;
 let digest=format!("{:x}",Sha256::digest(&data));
 let tag=format!("v8.{}.{}",engine_patch(env!("CARGO_PKG_VERSION")).unwrap(),REV);
 let name=format!("ATFC-{}-R{REV}.zip",env!("CARGO_PKG_VERSION"));
 let info=parse_release_json(serde_json::json!({"tag_name":tag,"assets":[{"name":name,"browser_download_url":format!("https://github.com/{REPO}/releases/download/{tag}/{name}"),"digest":format!("sha256:{digest}")}]}).to_string().as_bytes())?;
 let d=tempfile::tempdir()?;let root=d.path();
 let mut f=fs::File::open(&pack)?;
 let mut combined=build_combined(root,&info,&mut f,&stock)?;
 apply_staged_update_reader(root,combined.as_file_mut(),None,None,None,replace_staged_file,replace_staged_file)?;
 assert_eq!(installed_version(root),env!("CARGO_PKG_VERSION"));
 assert!(root.join("bin/larp.exe").is_file());
 for p in ["ATFC/play.wav","bin/CalypsoTR.dll","bin/winmm.dll","bin/mfg/MFGUnlocker.dll","bin/plugins/gta6-custom-radio.asi","data/save","lmb.toml"]{
  let path=root.join(p);fs::create_dir_all(path.parent().unwrap())?;fs::write(path,b"preserve")?;
 }
 let base=fs::read(root.join("bin/larp.exe"))?;
 fs::write(root.join("bin/larp.exe"),b"old engine")?;
 let mut f=fs::File::open(&pack)?;let mut combined=build_combined(root,&info,&mut f,&stock)?;
 apply_staged_update_reader(root,combined.as_file_mut(),None,None,None,replace_staged_file,replace_staged_file)?;
 assert_eq!(fs::read(root.join("bin/larp.exe"))?,base);
 rollback_previous_update(root,false)?;
 assert_eq!(fs::read(root.join("bin/larp.exe"))?,b"old engine");
 for p in ["ATFC/play.wav","bin/CalypsoTR.dll","bin/winmm.dll","bin/mfg/MFGUnlocker.dll","bin/plugins/gta6-custom-radio.asi","data/save","lmb.toml"]{assert_eq!(fs::read(root.join(p))?,b"preserve");}
 let mut f=fs::File::open(&pack)?;assert!(build_combined(root,&info,&mut f,b"tampered").is_err());
 Ok(())
}
