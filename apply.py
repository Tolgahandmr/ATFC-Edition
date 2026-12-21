from pathlib import Path
import sys,shutil
d=Path(sys.argv[1])/'apps/larp-launcher'
here=Path(__file__).resolve().parent
def edit(f,a,b):
 p=d/f;s=p.read_text(encoding='utf8')
 if s.count(a)!=1:raise ValueError(f+' unexpected source: '+a[:60])
 p.write_text(s.replace(a,b),encoding='utf8')
for expr in ('core::arch::x86_64::__cpuid(1)','__cpuid(0)',' = __cpuid(1)','__cpuid_count(7, 0)'):
 k=expr.removeprefix(' = ')
 edit('src/discover.rs',expr,expr.replace(k,'unsafe { '+k+' }' if not expr.startswith('core') else '(unsafe { '+k+' })'))
edit('Cargo.toml','"Win32_UI_Input_XboxController"','"Win32_UI_Input_XboxController","Win32_UI_WindowsAndMessaging","Win32_UI_Input_KeyboardAndMouse","Win32_Graphics_Gdi"')
shutil.copy(here/'atfc.rs',d/'src/atfc.rs')
edit('src/lib.rs','pub mod store;', '#[cfg(windows)] pub mod atfc;\npub mod store;')
edit('src/main.rs','window::run(root)','let _ = larp_launcher::atfc::show(root,false);\n                window::run(root)')
edit('src/launch.rs','    let mut child = match spawn(root,','    #[cfg(windows)] let slate = crate::atfc::show(root,true);\n    let mut child = match spawn(root,')
edit('src/launch.rs','    drop(vars);','    #[cfg(windows)] if let Some(f)=slate { f(); }\n    drop(vars);')
edit('src/window.rs','w!("LMB Launcher")','w!("LMB  •  ATFC Edition")')
edit('src/window.rs','lpszClassName: class,','lpszClassName: class,\n                hIcon: LoadIconW(Some(instance),windows::core::PCWSTR(1usize as *const u16)).unwrap_or_default(),')
edit('src/updater.rs','if lower_first == "data"','if matches!(lower_first.as_str(), "atfc" | "artwork" | "lmb-atfc.ico" | ".atfc-v1" | "atfc-notices") || lower_first == "data"')
edit('src/updater.rs','if child == "dlssnr"','if matches!(child.as_str(),"profiles"|"winmm.dll"|"tr_yama.dll"|"tr_yama"|"tr_yama.asi"|"siriusceviri.com.bin") || child == "dlssnr"')
edit('src/gui.rs','''            updater::check_for_updates_with_options(
                &version,
                updater::DEFAULT_RELEASE_API,
                Some(updater::DEFAULT_FALLBACK_RELEASE_API),''','''            let Some(api) = updater::atfc_api() else {
                return Ok(updater::UpdateStatus::Skipped("ATFC: kanal ayarlanmadi".into()));
            };
            updater::check_for_updates_with_options(
                &version,
                &api,
                None,''')
edit('src/updater.rs','    let primary_res = fetch_releases_from(release_api, client);','''    let primary_res = fetch_releases_from(release_api, client).map(|mut releases| {
        if !cfg!(test) {
            let from=cur_ver.to_string();
            releases.retain(|r| atfc_match(r,&from,release_api));
        }
        releases
    });''')
edit('src/updater.rs','''        DEFAULT_RELEASE_API,
        Some(DEFAULT_FALLBACK_RELEASE_API),''','''        &atfc_api().context("ATFC channel missing")?,
        None,''')
edit('src/updater.rs','pub const EXTERNAL_UPDATER_VAR:', '''pub fn atfc_api()->Option<String>{
 let dir=std::env::current_exe().ok()?.parent()?.to_owned();
 let f=std::fs::read_to_string(dir.join("ATFC/repo.txt")).ok()?;
 let s=f.trim();
 if !regex::Regex::new(r"^[A-Za-z0-9][A-Za-z0-9-]{0,38}/[A-Za-z0-9][A-Za-z0-9_.-]{0,99}$").ok()?.is_match(s){return None}
 Some(format!("https://api.github.com/repos/{s}/releases?per_page=100"))
}
fn atfc_match(r:&ReleaseInfo,from:&str,api:&str)->bool{
 let Some(repo)=api.strip_prefix("https://api.github.com/repos/").and_then(|s|s.strip_suffix("/releases?per_page=100")) else{return false};
 let v=r.version.trim_start_matches('v');
 let from=from.trim_start_matches('v');
 let name=format!("ATFC-{v}-from-{from}.zip");
 let url=format!("https://github.com/{repo}/releases/download/v{v}/{name}");
 !r.prerelease && r.tag==format!("v{v}") && r.asset_name.as_deref()==Some(name.as_str()) && r.asset_url.as_deref()==Some(url.as_str()) && r.asset_sha256.is_some() && r.asset_parts.is_empty()
}
pub const EXTERNAL_UPDATER_VAR:''')
edit('build.rs','let _ = fs::write(&ico_path, generate_ico());','let _ = fs::write(&ico_path, fs::read("atfc.ico").unwrap_or_else(|_| generate_ico()));')
edit('build.rs','fn main() {','''fn main() {
    if env::var("CARGO_CFG_TARGET_OS").as_deref()==Ok("windows") && env::var("CARGO_CFG_TARGET_ENV").as_deref()==Ok("gnu") {
        let out=PathBuf::from(env::var("OUT_DIR").unwrap());
        fs::write(out.join("lmb-launcher.manifest"),MANIFEST_XML).unwrap();
        fs::write(out.join("lmb-launcher.ico"),fs::read("atfc.ico").unwrap_or_else(|_|generate_ico())).unwrap();
        fs::write(out.join("atfc.rc"),RC_SOURCE).unwrap();
        assert!(Command::new("x86_64-w64-mingw32-windres").current_dir(&out).args(["-i","atfc.rc","-o","atfc.o","-O","coff"]).status().unwrap().success());
        println!("cargo:rustc-link-arg={}",out.join("atfc.o").display());
    }''')
if (here/'atfc.ico').exists():shutil.copy(here/'atfc.ico',d/'atfc.ico')
with (d/'src/updater.rs').open('a',encoding='utf8') as out:
 out.write(r'''
#[cfg(test)]
#[test]
fn atfc_channel_and_files(){
 let api="https://api.github.com/repos/demo/atfc/releases?per_page=100";
 let v=serde_json::json!({"tag_name":"v0.8.2","assets":[{"name":"ATFC-0.8.2-from-0.8.1.zip","browser_download_url":"https://github.com/demo/atfc/releases/download/v0.8.2/ATFC-0.8.2-from-0.8.1.zip","digest":format!("sha256:{}","a".repeat(64))}]});
 let mut r=parse_release_json(v.to_string().as_bytes()).unwrap();
 assert!(atfc_match(&r,"0.8.1",api));
 assert!(!atfc_match(&r,"0.8.0",api));
 assert!(!atfc_match(&r,"0.8.1",&api.replace("demo","other")));
 r.asset_sha256=None;assert!(!atfc_match(&r,"0.8.1",api));
 for p in ["ATFC/play.wav","artwork/launcher_hero.png","bin/winmm.dll","bin/mods/tr_yama.dll","bin/scripts/music.mp3","bin/xinput1_4.dll","data/a","bin/profiles/a","mfg/x"]{assert!(is_protected_user_path(Path::new(p)));}
}
''')
edit('src/updater.rs','if !cfg!(test) {\n            let from','if release_api.ends_with("/releases?per_page=100") {\n            let from')
edit('src/updater.rs','''    let status = check_for_updates_with_options(
        &installed,
        &atfc_api().context("ATFC channel missing")?,
        None,
        &opts,
        client,
    )?;''','''    let status = match atfc_api() {
        Some(api)=>check_for_updates_with_options(&installed,&api,None,&opts,client)?,
        None=>UpdateStatus::Skipped("ATFC: kanal ayarlanmadi".into()),
    };''')
edit('src/updater.rs','pub fn atfc_api()->Option<String>{','''#[cfg(test)]
pub fn atfc_api()->Option<String>{Some(DEFAULT_RELEASE_API.into())}
#[cfg(not(test))]
pub fn atfc_api()->Option<String>{''')
edit('src/updater.rs','    let (mut temp_zip, verified_sha) = download_and_verify_release(root, info, client, progress)?;', '''    #[cfg(not(test))]
    ensure!(atfc_match(info,&installed_version(root),&atfc_api().context("ATFC channel missing")?),"ATFC channel or installed version changed");
    let (mut temp_zip, verified_sha) = download_and_verify_release(root, info, client, progress)?;
    #[cfg(not(test))]
    atfc_verify(temp_zip.as_file_mut(),&info.version)?;''')
with (d/'src/updater.rs').open('a',encoding='utf8') as out:
 out.write(r'''
fn atfc_verify(file:&mut std::fs::File,ver:&str)->Result<()> {
 let mut z=zip::ZipArchive::new(file)?;
 let mut required=BTreeSet::from(["larp-launcher.exe","bin/larp.exe","bin/larp-znver5.exe","bin/version.json","bin/BUILD.txt","bin/SHA256SUMS.txt","bin/shader-replace/MANIFEST.json"]);
 ensure!(z.len()==required.len(),"Unexpected ATFC package size");
 for i in 0..z.len(){
  let f=z.by_index(i)?;
  ensure!(f.is_file() && required.remove(f.name()) && f.size()<256*1024*1024,"Unexpected ATFC file");
 }
 let f=z.by_name("bin/version.json")?;
 ensure!(f.size()<65536);
 let v:serde_json::Value=serde_json::from_reader(f)?;
 ensure!(v["version"]==ver.trim_start_matches('v') && v["cache_epoch"]=="v080-a" && v["config_schema"]==1,"Incompatible ATFC update");
 Ok(())
}
#[cfg(test)]
#[test]
fn atfc_real_package()->Result<()> {
 let Ok(path)=std::env::var("ATFC_TEST_ZIP") else{return Ok(())};
 let ver=env!("CARGO_PKG_VERSION");
 atfc_verify(&mut std::fs::File::open(&path)?,ver)?;
 assert!(atfc_verify(&mut std::fs::File::open(&path)?,"0.0.0").is_err());
 let d=tempfile::tempdir()?;let root=d.path();
 let paths=["ATFC/repo.txt","bin/plugins/a.asi","artwork/launcher_hero.png","bin/larp.exe","larp-launcher.exe","bin/version.json","bin/winmm.dll","data/save","bin/mods/tr_yama.dll","bin/mfg/a","lmb.toml"];
 for p in paths {let file=root.join(p);fs::create_dir_all(file.parent().unwrap())?;fs::write(file,if p=="bin/version.json"{r#"{"version":"0.8.0"}"#}else{"old=1"})?;}
 let bytes=fs::read(path)?;
 let digest=format!("{:x}",Sha256::digest(&bytes));
 apply_staged_update(root,&bytes,Some(&digest))?;
 assert_eq!(installed_version(root),ver);
 assert!(fs::metadata(root.join("larp-launcher.exe"))?.len()>100000);
 for p in paths {if !matches!(p,"larp-launcher.exe"|"bin/larp.exe"|"bin/version.json"){assert_eq!(fs::read(root.join(p))?,b"old=1");}}
 rollback_previous_update(root,false)?;
 assert_eq!(installed_version(root),"0.8.0");
 for p in paths {if p!="bin/version.json"{assert_eq!(fs::read(root.join(p))?,b"old=1");}}
 Ok(())
}
''')
edit('src/updater.rs',' let name=format!("ATFC-{v}-from-{from}.zip");',''' let Some(base)=from.strip_prefix("0.8.").and_then(|s|s.parse::<u32>().ok()).and_then(|n|n.checked_add(1)) else{return false};
 if v!=format!("0.8.{base}"){return false}
 let name=format!("ATFC-{v}-from-{from}.zip");''')
edit('src/updater.rs',' apply_staged_update(root,&bytes,Some(&digest))?;',r''' struct Feed(BTreeMap<String,Vec<u8>>);
 impl HttpClient for Feed {
  fn get_bytes(&self,url:&str,_:usize)->Result<Vec<u8>> {self.0.get(url).cloned().context("unknown URL")}
 }
 let base=format!("0.8.{}",ver.rsplit('.').next().unwrap().parse::<u32>()?-1);
 fs::write(root.join("bin/version.json"),serde_json::json!({"version":base}).to_string())?;
 let api="https://api.github.com/repos/demo/atfc/releases?per_page=100";
 let name=format!("ATFC-{ver}-from-{base}.zip");
 let url=format!("https://github.com/demo/atfc/releases/download/v{ver}/{name}");
 let sums=format!("https://github.com/demo/atfc/releases/download/v{ver}/SHA256SUMS.txt");
 let json=serde_json::json!([{"tag_name":format!("v{ver}"),"draft":false,"prerelease":false,"assets":[
 {"name":name,"browser_download_url":url,"size":bytes.len(),"digest":format!("sha256:{digest}")},
 {"name":"SHA256SUMS.txt","browser_download_url":sums}]}]);
 let feed=Feed(BTreeMap::from([(api.to_string(),json.to_string().into_bytes()),(url,bytes),(sums,format!("{digest}  {name}\n").into_bytes())]));
 let UpdateStatus::UpdateAvailable(info)=check_for_updates(&installed_version(root),api,None,&feed)? else{bail!("no ATFC update")};
 download_and_apply_update(root,&info,&feed,None)?;
 assert!(matches!(check_for_updates(ver,api,None,&feed)?,UpdateStatus::UpToDate(_)));''')
edit('src/updater.rs',' assert_eq!(installed_version(root),"0.8.0");',' assert_eq!(installed_version(root),base);')
from ui import customize
customize(d)
from brand import customize as brand
brand(d)
with (d/'src/updater.rs').open('a',encoding='utf8') as o:o.write('\npub const ATFC_REVISION:u64='+str(int((here/'revision.txt').read_text(encoding='utf8')))+';\n')
shutil.copy(here/'channel.rs',d/'src/updater/atfc_channel.rs') if (d/'src/updater').exists() else None
(d/'src/updater').mkdir(exist_ok=True)
shutil.copy(here/'channel.rs',d/'src/updater/atfc_channel.rs')
shutil.copy(here/'stock-files.txt',d/'src/updater/atfc-stock-files.txt')
with (d/'src/updater.rs').open('a',encoding='utf8') as o:o.write('\npub mod atfc_channel;\n')
edit('src/updater.rs','''    let Some(cur_ver) = parse_engine_version(current_version) else {''','''    if release_api==atfc_channel::API {return atfc_channel::check(current_version,opts,client);}
    let Some(cur_ver) = parse_engine_version(current_version) else {''')
edit('src/updater.rs','''    #[cfg(not(test))]
    ensure!(atfc_match(info,&installed_version(root),&atfc_api(root).context("ATFC channel missing")?),"ATFC channel or installed version changed");''','''    let channel=atfc_api(root);
    let modern=channel.as_deref()==Some(atfc_channel::API);
    if modern {ensure!(atfc_channel::matches(info,&installed_version(root)),"ATFC update is no longer applicable");}
    #[cfg(not(test))]
    if !modern {ensure!(atfc_match(info,&installed_version(root),&channel.context("ATFC channel missing")?),"ATFC channel or installed version changed");}''')
edit('src/updater.rs','''    #[cfg(not(test))]
    atfc_verify(temp_zip.as_file_mut(),&info.version)?;''','''    let mut combined=if modern { Some(atfc_channel::combined(root,info,temp_zip.as_file_mut(),client,progress)?) } else {None};
    #[cfg(not(test))]
    if !modern {atfc_verify(temp_zip.as_file_mut(),&info.version)?;}''')
edit('src/updater.rs','''        temp_zip.as_file_mut(),
        Some(&verified_sha),
        running.as_deref(),''','''        if let Some(z)=&mut combined {z.as_file_mut()} else {temp_zip.as_file_mut()},
        if modern {None}else{Some(&verified_sha)},
        running.as_deref(),''')
# Calypso payload is never engine-owned, even in emergency update paths.
edit('src/updater.rs','"profiles"|"winmm.dll"','"profiles"|"calypsotr.dll"|"calypsoceviri.bin"|"calypsotrfont.gfx"|"winmm.dll"')
shutil.copy(here/'personal.rs',d/'src/updater/atfc_personal.rs')
with (d/'src/updater.rs').open('a',encoding='utf8') as o:o.write('\npub mod atfc_personal;\n')
# Native folder picker and progress window for both the initial online install
# and the private component archive. No hidden install or elevation.
edit('src/main.rs','''    let action = parse_cli_args(&refs)?;''','''    #[cfg(windows)]
    if refs.is_empty() && exe.file_name().is_some_and(|s|s.to_string_lossy().eq_ignore_ascii_case("ATFC-Setup.exe")){
        return window::atfc_setup(root);
    }
    let action = parse_cli_args(&refs)?;''')
with (d/'src/window.rs').open('a',encoding='utf8') as o:o.write(r'''
pub fn atfc_setup(source:&Path)->Result<()> {
 use core::updater::{self,UpdateProgress,WinHttpClient};
 let parent=unsafe {
  CoInitializeEx(None,COINIT_APARTMENTTHREADED).ok()?;
  let f=folder(HWND::default(), w!("ATFC: mevcut LMB klasörünü veya yeni kurulumun üst klasörünü seç"));
  CoUninitialize();f?
 };
 let Some(parent)=parent else{return Ok(())};
 let personal=source.join("ATFC-personal.zip");
 let existing=parent.join("bin/version.json").is_file();
 let target=if existing{parent.clone()}else{parent.join("ATFC-Edition")};
 if existing {ensure!(personal.is_file(),"Mevcut ATFC kurulumunu launcher'dan güncelle. Kişisel paket için ATFC-personal.zip dosyası gerekiyor.");}
 else {ensure!(!target.exists(),"ATFC-Edition zaten var. Başka klasör seç veya mevcut launcher'ı kullan.");}
 let msg=format!("{}\n\n{}\n\n{}",target.display(),
 if existing{"ATFC bileşenleri kurulacak, değişen dosyalar yedeklenecek. Önce oyunu ve launcher'ı kapat."}
 else{"Doğrulanmış ATFC ve resmi LMB paketi internetten indirilecek. TR ve MFG isteğe bağlı. Oyun verileri dahil değildir."},
 if personal.is_file(){"Yerel kişisel paket de eklenecek."}else{"Türkçe yama ve kişisel medya ayrı yerel paket gerektirir."});
 if unsafe{MessageBoxW(None,&HSTRING::from(msg),w!("ATFC Edition | Kurulum"),MB_OKCANCEL|MB_ICONINFORMATION)} != IDOK {return Ok(())}
 let progress=std::sync::Arc::new(std::sync::Mutex::new(UpdateProgress::default()));let worker=progress.clone();
 let tgt=target.clone();
 let (tx,rx)=std::sync::mpsc::channel::<Result<()>>();
 let _=std::thread::spawn(move||{
  let result=(||->Result<()>{
   if existing {updater::atfc_personal::import(&tgt,&personal)?;}
   else{
    let stage=tempfile::Builder::new().prefix("ATFC-install-").tempdir_in(tgt.parent().unwrap())?;
    updater::atfc_channel::install_new(stage.path(),&WinHttpClient,Some(&worker))?;
    if personal.is_file(){updater::atfc_personal::import(stage.path(),&personal)?;}
    // Atomic new directory commit; a failure never replaces an existing installation.
    std::fs::rename(stage.path(),&tgt)?;
   }
   Ok(())
  })();
  let _=tx.send(result);
 });
 let hwnd=unsafe{
  let w=480;let h=144;
  let rect=CreateWindowExW(WS_EX_TOPMOST,w!("STATIC"),w!("ATFC Edition · Kuruluyor…"),WS_POPUP|WS_CAPTION|WS_VISIBLE|WINDOW_STYLE(1),
  (GetSystemMetrics(SM_CXSCREEN)-w)/2,(GetSystemMetrics(SM_CYSCREEN)-h)/2,w,h,None,None,None,None)?;
  rect
 };
 let result=loop{
  unsafe {
   let mut message=MSG::default();
   while PeekMessageW(&mut message,None,0,0,PM_REMOVE).as_bool(){let _=TranslateMessage(&message);DispatchMessageW(&message);}
   let detail=progress.lock().map(|p|p.summary()).unwrap_or_default();
   let label=if detail.is_empty(){"ATFC Edition\nKurulum dosyaları hazırlanıyor…".to_owned()}else{format!("ATFC Edition\n{detail}")};
   let _=SetWindowTextW(hwnd,&HSTRING::from(label));
  }
  match rx.recv_timeout(Duration::from_millis(150)){Ok(v)=>break v,Err(std::sync::mpsc::RecvTimeoutError::Timeout)=>{},Err(e)=>break Err(e.into())}
 };
 unsafe{let _=DestroyWindow(hwnd);}
 result?;
 unsafe{let _=MessageBoxW(None,w!("Kurulum tamamlandı. ATFC Launcher açılıyor."),w!("ATFC Edition"),MB_OK|MB_ICONINFORMATION);}
 std::process::Command::new(target.join("larp-launcher.exe")).current_dir(&target).spawn()?;
 Ok(())
}
''')
# R3 optional components: the home controls are direct actions, not just badges.
shutil.copy(here/'calypso.rs',d/'src/updater/calypso.rs')
with (d/'src/updater.rs').open('a',encoding='utf8') as o:o.write('\npub mod calypso;\n')
edit('src/gui.rs','const ATFC_HOME_UPDATE: u32 = 2081;','const ATFC_HOME_UPDATE: u32 = 2081;\nconst ATFC_TR: u32 = 2082;\nconst ATFC_HOME_MFG: u32 = 2083;')
edit('src/gui.rs','    PickMfgUnlocker,','    PickMfgUnlocker,\n    PickCalypso,')
edit('src/gui.rs','    pub fn install_mfg_unlocker_file(','''    pub fn install_calypso_file(&mut self, path:PathBuf)->Result<()> {
        self.require_settings_writer()?;
        updater::calypso::install(&self.root,&path)?;
        self.refresh_mods();self.recheck();
        self.toast("Calypso V3 kuruldu".into(),None);
        Ok(())
    }
    pub fn install_mfg_unlocker_file(''')
edit('src/gui.rs','            MFG_DOWNLOAD => self.download_mfg_unlocker(|| {','''            ATFC_TR => {
                self.require_settings_writer()?;
                if updater::calypso::installed(&root){
                    updater::calypso::remove(&root)?;
                    self.refresh_mods();self.recheck();
                    self.toast("Türkçe yama kaldırıldı · yedek korundu".into(),None);
                }else{
                    let exe=updater::calypso::cache(&root);
                    let zip=updater::calypso::zip_cache(&root);
                    if exe.is_file(){self.install_calypso_file(exe)?;}
                    else if zip.is_file(){self.install_calypso_file(zip)?;}
                    else{return Ok(Action::PickCalypso);}
                }
            }
            ATFC_HOME_MFG => {
                if mfg_unlocker::installed_mfg_unlockers(&root).next().is_some(){self.remove_mfg_unlocker_file()?;}
                else {self.download_mfg_unlocker(||mfg_unlocker::RELEASE.download(&updater::WinHttpClient))?;}
            }
            MFG_DOWNLOAD => self.download_mfg_unlocker(|| {''')
edit('src/window.rs','            Action::PickMfgUnlocker => {','''            Action::PickCalypso => {
                let filters=[COMDLG_FILTERSPEC{pszName:w!("Calypso V3 (*.zip;*.exe)"),pszSpec:w!("*.zip;*.exe")}];
                let files=pick_files(hwnd,w!("Orijinal Calypso V3 ZIP veya EXE dosyasını seç"),false,&filters)?;
                if let Some(path)=files.into_iter().next(){a.install_calypso_file(path)?;}
            }
            Action::PickMfgUnlocker => {''')
# Home optional controls, under the play/preset area.
p=d/'src/gui/paint.rs';s=p.read_text(encoding='utf8');a=s.index('        let mods_pill_text =');b=s.index('        let mut slot = 0.;',a)
s=s[:a]+'''        let can=self.writable()&&!self.busy()&&!self.game_running;
        let tr=updater::calypso::installed(&self.root);
        let mfg=mfg_unlocker::installed_mfg_unlockers(&self.root).next().is_some();
        let fm=self.root.join("bin/plugins/gta6-custom-radio.asi").is_file();
        self.button(p,HOME_MODS_PILL,Rect::new(x+48.,y+466.,134.,36.),"Modlar",self.cfg.mods.clean_launch);
        self.button(p,if can{ATFC_TR}else{0},Rect::new(x+190.,y+466.,143.,36.),if tr{"TR Kaldır"}else{"TR Kur"},tr);
        self.button(p,if can&&self.mfg_controls_visible(){ATFC_HOME_MFG}else{0},Rect::new(x+341.,y+466.,156.,36.),if !self.mfg_controls_visible(){"MFG —"}else if mfg{"MFG Kaldır"}else{"MFG Kur"},mfg);
        let r=Rect::new(x+505.,y+466.,119.,36.);
        p.rect(r,if fm{Rgba::hex(0x263b42)}else{PANEL},9.);
        p.text_center(if fm{"Aleyna FM"}else{"FM —"},r.x+r.w/2.,r.y+23.,ty(15.),if fm{GREEN}else{SUB});
'''+s[b:];p.write_text(s,encoding='utf8')
# Existing user shortcut, game controls and the original Graphics MFG settings remain.
# The redesigned active tab has a rose underline, not a cyan fill.
edit('src/gui/tests.rs','''    let [red, green, _, _] = pixel(a, r.x + 8., r.y + r.h * 0.5);
    green > 200 && red < 160''','''    let [red, green, _, _] = pixel(a, r.x + 15., r.bottom()-2.);
    red > 200 && green < 180''')
with (d/'src/gui/tests.rs').open('a',encoding='utf8') as o:o.write(r'''
#[test]
fn atfc_r3_showcase()->Result<()> {
 let Some(out)=std::env::var_os("ATFC_PREVIEW_DIR")else{return Ok(())};
 let d=tempfile::tempdir()?;let mut a=app(d.path())?;
 if let Some(art)=std::env::var_os("ATFC_PREVIEW_ART"){a.art=PathBuf::from(art);a.sources=None;a.resampled=false;}
 a.version="0.8.1".into();
 let out=PathBuf::from(out);fs::create_dir_all(&out)?;
 for (page,name) in [(Page::Home,"home"),(Page::Graphics,"graphics"),(Page::Mods,"mods"),(Page::Tools,"tools")] {
  a.goto(page);a.until=0.;a.paint(OutputSpec::new(1280,800,1))?;a.soft_publish();
  larp_ui::soft::write_png(&a.software(),&out.join(format!("r3-{name}.png")))?;
 }
 Ok(())
}
''')

# R4: use a persistent local icon when available and set both Win32 window
# icon sizes before showing the window. The embedded icon remains the fallback.
edit('build.rs','    println!("cargo:rerun-if-changed=build.rs");','''    println!("cargo:rerun-if-changed=build.rs");
    println!("cargo:rerun-if-changed=atfc.ico");
    println!("cargo:rerun-if-env-changed=ATFC_PRIVATE_ICON");
    if let Ok(path)=env::var("ATFC_PRIVATE_ICON") { println!("cargo:rerun-if-changed={path}"); }''')
edit('build.rs','fs::read("atfc.ico").unwrap_or_else(|_|generate_ico())','atfc_icon()')
edit('build.rs','fs::read("atfc.ico").unwrap_or_else(|_| generate_ico())','atfc_icon()')
edit('build.rs','fn main() {','''fn atfc_icon() -> Vec<u8> {
    let path = env::var("ATFC_PRIVATE_ICON").unwrap_or_else(|_| "atfc.ico".into());
    fs::read(&path).expect("ATFC icon is required")
}
fn main() {''')
edit('build.rs','name="LarpMoreBetter.LmbLauncher"','name="ATFC.Edition.Launcher"')
edit('build.rs','<description>LMB Launcher</description>','<description>ATFC Edition Launcher</description>')
edit('build.rs','VALUE "FileDescription", "LMB Launcher\\0"','VALUE "FileDescription", "ATFC Edition Launcher\\0"')
edit('build.rs','VALUE "ProductName", "Larp More Better\\0"','VALUE "ProductName", "ATFC Edition\\0"')
edit('src/window.rs','    hwnd: HWND,\n    chain: Option<Chain>,','    hwnd: HWND,\n    atfc_icons: [Option<HICON>;2],\n    chain: Option<Chain>,')
edit('src/window.rs','            let _ = DestroyWindow(self.hwnd);','''            let _ = DestroyWindow(self.hwnd);
            for icon in self.atfc_icons.into_iter().flatten() { let _ = DestroyIcon(icon); }''')
edit('src/window.rs','            let dark = 1i32;','''            // Load a preserved personal ICO from the launcher root after an update,
            // otherwise use the embedded ATFC resource. Explicitly set small and big
            // icons so Windows taskbar and Alt-Tab do not use upstream branding.
            let file = std::env::current_exe().ok().and_then(|p|p.parent().map(|d|d.join("LMB-ATFC.ico"))).filter(|p|p.is_file());
            let sizes=[(ICON_BIG,SM_CXICON,SM_CYICON),(ICON_SMALL,SM_CXSMICON,SM_CYSMICON)];
            let mut atfc_icons=[None,None];
            for (i,(which,x,y)) in sizes.into_iter().enumerate(){
                let (cx,cy)=(GetSystemMetricsForDpi(x,dpi as u32),GetSystemMetricsForDpi(y,dpi as u32));
                let local=file.as_ref().and_then(|p|LoadImageW(None,&HSTRING::from(p.as_os_str()),IMAGE_ICON,cx,cy,LR_LOADFROMFILE).ok()).map(|h|HICON(h.0));
                let icon=local.or_else(||LoadImageW(Some(instance),windows::core::PCWSTR(1usize as *const u16),IMAGE_ICON,cx,cy,LR_DEFAULTCOLOR).ok().map(|h|HICON(h.0)));
                if let Some(icon)=icon {
                    let _=SendMessageW(hwnd,WM_SETICON,Some(WPARAM(which as usize)),Some(LPARAM(icon.0 as isize)));
                    atfc_icons[i]=Some(icon);
                }
            }
            let dark = 1i32;''')
edit('src/window.rs','                hwnd,\n                chain: None,','                hwnd,\n                atfc_icons,\n                chain: None,')

# R5.
exec(compile((here/'r5.py').read_text(encoding='utf8'),str(here/'r5.py'),'exec'))
