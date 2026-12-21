# Called by apply.py after applying the base ATFC patch.
from pathlib import Path
def customize(d):
 def edit(f,a,b,all=False,optional=False):
  p=d/f;s=p.read_text(encoding='utf8')
  n=s.count(a)
  if not n and optional:return
  if not n or (n!=1 and not all):raise ValueError(f'{f}: expected anchor ({n} matches): {a[:95]}')
  p.write_text(s.replace(a,b),encoding='utf8')
 paint='src/gui/paint.rs';gui='src/gui.rs';up='src/updater.rs';test='src/gui/tests.rs'
 edit(paint,'p.text_center("LMB",','p.text_center("ATFC",')
 edit(paint,'label(p, "LAUNCHER",','label(p, "EDITION",')
 edit(paint,'label(p, "Launcher", x + 48., y + 274., 57., PINK);','label(p, "ATFC Edition", x + 48., y + 274., 57., PINK);')
 edit(paint,'let sub = fit(p, &self.subtitle(), 560., 17.);','''let ready = self.update.as_ref().is_some_and(|u| u.has_download());
        let (update_id, update_label) = if self.busy() || self.update_job.is_some() {
            (0, "Bekleyin…")
        } else if ready && !self.game_running {
            (UPDATE_APPLY, "Güncelle")
        } else {
            (UPDATE_CHECK, "Güncellemeleri kontrol et")
        };
        let r = Rect::new(x + 368., y + 399., 256., 38.);
        self.button(p, update_id, r, update_label, ready && !self.game_running);
        let version = format!("ATFC {}", updater::format_display_version(&self.version));
        let line = if ready { "Yeni sürüm hazır".to_owned() } else { self.update_status_line() };
        let t = fit(p, &format!("{version} · {line}"), 256., 14.);
        label(p, &t, r.x, y + 457., 14., SUB);
        let sub = fit(p, &self.subtitle(), 310., 17.);''')
 # Don't hide game path under new update status.
 edit(paint,'let t = fit(p, &name, 560., 15.);','let t = fit(p, &name, 306., 15.);')
 for a,b in [('Launcher Updates','ATFC Güncellemeleri'),('Checking…','Kontrol ediliyor…'),('Check for Updates','Güncellemeleri kontrol et'),('Update & Restart','Güncelle ve yeniden başlat'),('Skip this version','Bu sürümü atla'),('Roll back to {}','{} sürümüne dön'),('Roll back previous update','Önceki sürüme dön'),('Release Notes','Sürüm notları')]:
  edit(paint,'"'+a+'"','"'+b+'"',all=True)
 edit(paint,'''            "Installed {} · Channel: {}",
            updater::format_display_version(&self.version),
            updater::UpdateChannel::parse(&self.cfg.updates.channel).label()''','''            "ATFC {} · Kararlı kanal",
            updater::format_display_version(&self.version)''')
 # Tools button has 230px width, use concise label.
 edit(paint,'''            Rect::new(x + 998., y + 118., 230., 36.),
            check_label,''','''            Rect::new(x + 998., y + 118., 230., 36.),
            if self.update_job.is_some() { check_label } else { "Güncelleme kontrolü" },''')
 for a,b in [('Update & Restart','Güncelle'),('Release Notes','Sürüm notları'),('Later','Sonra'),('ATFC: kanal ayarlanmadi','ATFC kanalı bağlı değil'),('Checking for updates…','Güncellemeler kontrol ediliyor…'),('Update available ({tag})','ATFC {tag} hazır'),('Up to date ({v})','Güncel ({v})'),('Offline · update check unavailable','Güncelleme kontrolü başarısız'),('Update available: {tag}','ATFC {tag} hazır'),('Up to date ({disp})','Güncel ({disp})'),('Updating launcher','ATFC güncelleniyor'),('Rolling back previous update','Önceki sürüm geri yükleniyor')]:
  edit(gui,'"'+a+'"','"'+b+'"',all=True,optional=True)
  edit(test,'"'+a+'"','"'+b+'"',all=True,optional=True)
 edit(test,'"Update available (v0.7.1)"','"ATFC v0.7.1 hazır"')
 edit(gui,'format!("{cur} → {} available", u.tag)','format!("ATFC {cur} → {} hazır", u.tag)')
 edit(gui,'format!("{cur} → {} available · {preview}", u.tag)','format!("ATFC {cur} → {} hazır · {preview}", u.tag)')
 edit(gui,'''                "Installed {} · {}",
                updater::format_display_version(&self.version),
                updater::UpdateChannel::parse(&self.cfg.updates.channel).label()''','''                "ATFC {} · Hazır",
                updater::format_display_version(&self.version)''')
 # Keep the test and production update path identical except mocked API configuration.
 edit(gui,'if self.update_job.is_some() {\n            if manual','if self.busy() { return; }\n        if self.update_job.is_some() {\n            if manual')
 # Include direction and percent; compute transfer speed from a monotonic timer.
 edit(up,'pub detail: String,\n}','pub detail: String,\n    pub download_started: Option<std::time::Instant>,\n    pub start_bytes: u64,\n}',all=False)
 edit(up,'guard.stage = stage;','''if stage == UpdateStage::Downloading && guard.stage != UpdateStage::Downloading {
            guard.download_started=Some(std::time::Instant::now());guard.start_bytes=bytes_done;
        }
        guard.stage = stage;''')
 edit(up,'''                    format!(
                        "Downloading update · {} / {} ({:.0}%)",
                        format_bytes(self.bytes_done),
                        format_bytes(total),
                        pct
                    )''','''                    let mut line=format!("{:.0}% · {} / {}",pct,format_bytes(self.bytes_done),format_bytes(total));
                    if let Some(start)=self.download_started {
                        let seconds=start.elapsed().as_secs_f64();
                        let rate=self.bytes_done.saturating_sub(self.start_bytes) as f64 / seconds.max(0.001);
                        if seconds>=0.3 && rate>0.0 && rate.is_finite() {
                            let eta=((total.saturating_sub(self.bytes_done) as f64/rate).ceil() as u64).min(359999);
                            line.push_str(&format!(" · {}/sn · {}:{:02}",format_bytes(rate as u64),eta/60,eta%60));
                        }
                    }
                    line''')
 for a,b in [('Checking for updates…','ATFC kontrol ediliyor…'),('Downloading update · {}','ATFC indiriliyor · {}'),('Downloading update…','ATFC indiriliyor…'),('Verifying SHA-256 checksum…','SHA-256 doğrulanıyor…'),('Extracting update safely…','Güncelleme dosyaları hazırlanıyor…'),('Applying update & preserving user files…','Kuruluyor · Kişisel dosyalar korunuyor…'),('Restarting updated launcher…','ATFC yeniden başlatılıyor…'),('Fetching SHA256SUMS.txt…','Paket doğrulaması hazırlanıyor…')]:
  edit(up,'"'+a+'"','"'+b+'"',all=True,optional=True)
 # check availability only when package and checksum belong to ATFC channel
 edit(up,'&& r.asset_sha256.is_some() && r.asset_parts.is_empty()','''&& r.asset_sha256.as_deref().is_some_and(|s|s.len()==64 && s.bytes().all(|b|b.is_ascii_hexdigit()))
    && r.asset_parts.is_empty()
    && r.checksums_url.as_ref().is_none_or(|s|s==&format!("https://github.com/{repo}/releases/download/v{v}/SHA256SUMS.txt"))''')
 # Add tests for update progress and the primary button.
 with (d/'src/updater.rs').open('a',encoding='utf8') as o:
  o.write(r'''
#[test]
fn atfc_transfer_eta(){
 let p=UpdateProgress{stage:UpdateStage::Downloading,bytes_done:1024*1024,bytes_total:Some(4*1024*1024),download_started:Some(std::time::Instant::now()-std::time::Duration::from_secs(2)),..Default::default()};
 let s=p.summary();assert!(s.contains("25%"));assert!(s.contains("/sn"));assert!((p.fraction().unwrap()-0.25).abs()<0.001);
}
''')
 edit(gui,'            detail: "Preparing update…".into(),','            detail: "Paket hazırlanıyor…".into(),\n            ..Default::default()')
 # Separate home button ID so banners and home do not share hit targets.
 edit(gui,'const UPDATE_CHECK: u32 = 2040;','const ATFC_HOME_UPDATE: u32 = 2081;\nconst UPDATE_CHECK: u32 = 2040;')
 edit(paint,'''        let (update_id, update_label) = if self.busy() || self.update_job.is_some() {
            (0, "Bekleyin…")
        } else if ready && !self.game_running {
            (UPDATE_APPLY, "Güncelle")
        } else {
            (UPDATE_CHECK, "Güncellemeleri kontrol et")
        };''','''        let connected = updater::atfc_api().is_some();
        let (update_id, update_label) = if self.busy() || self.update_job.is_some() {
            (0, "Bekleyin…")
        } else if !connected {
            (ATFC_HOME_UPDATE, "Güncelleme kanalını bağla")
        } else if ready && !self.game_running {
            (ATFC_HOME_UPDATE, "Güncelle")
        } else {
            (ATFC_HOME_UPDATE, "Güncellemeleri kontrol et")
        };''')
 edit(paint,'''        let line = if ready { "Yeni sürüm hazır".to_owned() } else { self.update_status_line() };
        let t = fit(p, &format!("{version} · {line}"), 256., 14.);''','''        let line = if !connected {"Kanal bağlı değil"} else if ready {"Yeni sürüm hazır"} else if self.update_job.is_some() {"Kontrol ediliyor"} else {"Kararlı kanal"};
        let t = fit(p, &format!("{version} · {line}"), 256., 14.);''')
 edit(gui,'            UPDATE_CHECK => {\n                self.start_update_check(true);','''            ATFC_HOME_UPDATE => {
                if self.busy() || self.update_job.is_some() { return Ok(Action::None); }
                if updater::atfc_api().is_none() {
                    let dir=root.join("ATFC");
                    fs::create_dir_all(&dir)?;
                    let path=dir.join("repo.txt");
                    if !path.exists() { fs::write(&path,"GitHubKullaniciAdi/ATFC-Edition\\n").context("Kanal dosyası yazılamadı")?; }
                    return Ok(Action::Open(path));
                }
                if self.update.as_ref().is_some_and(|u|u.has_download()) && !self.game_running {
                    return self.activate(UPDATE_APPLY,dir,fraction);
                }
                self.start_update_check(true);
            }
            UPDATE_CHECK => {
                self.start_update_check(true);''')
 # The template must not be accepted as a configured repository.
 edit(up,' let s=f.trim();',' let s=f.trim();\n if s=="GitHubKullaniciAdi/ATFC-Edition" {return None}')
 # Use the installation root rather than the executable path so the test harness
 # and the application validate exactly the same channel.
 edit(up,'''#[cfg(test)]
pub fn atfc_api()->Option<String>{Some(DEFAULT_RELEASE_API.into())}
#[cfg(not(test))]
pub fn atfc_api()->Option<String>{
 let dir=std::env::current_exe().ok()?.parent()?.to_owned();''','''pub fn atfc_api(dir:&Path)->Option<String>{''')
 edit(up,''' if !regex::Regex::new(r"^[A-Za-z0-9][A-Za-z0-9-]{0,38}/[A-Za-z0-9][A-Za-z0-9_.-]{0,99}$").ok()?.is_match(s){return None}''',''' static VALID:std::sync::OnceLock<regex::Regex>=std::sync::OnceLock::new();
 if !VALID.get_or_init(||regex::Regex::new(r"^[A-Za-z0-9][A-Za-z0-9-]{0,38}/[A-Za-z0-9][A-Za-z0-9_.-]{0,99}$").unwrap()).is_match(s){return None}''')
 edit(up,'match atfc_api() {','match atfc_api(root) {')
 edit(up,'&atfc_api().context("ATFC channel missing")?','&atfc_api(root).context("ATFC channel missing")?')
 edit(gui,'        let http = self.http.clone();\n        let version = if self.version.trim().is_empty()','        let http = self.http.clone();\n        let root=self.root.clone();\n        let version = if self.version.trim().is_empty()')
 edit(gui,'updater::atfc_api()','updater::atfc_api(&root)',all=True)
 edit(paint,'updater::atfc_api()','updater::atfc_api(&self.root)')
 edit(up,'&& v["cache_epoch"]=="v080-a" && v["config_schema"]==1','&& v["cache_epoch"]=="v080-a" && v["config_schema"]==1 && v["min_launcher"]==ver.trim_start_matches(\'v\') && v["shader_hash"]=="1b3ed57b2809074f3ad7d4a28fca95720ed75ce97af8cacba46905224044d077"')
 # Rehearse true channel parsing in the headless test.
 p=d/up;s=p.read_text(encoding='utf8');start=s.index('    fn run_cli_check_reports_structured_update_status_without_network()');end=s.index('\n    #[test]',start)
 s=s[:start]+r'''    fn run_cli_check_reports_structured_update_status_without_network() -> Result<()> {
        let d=tempfile::tempdir()?;let root=d.path();
        fs::create_dir_all(root.join("bin"))?;
        fs::write(root.join("bin/version.json"),br#"{"version":"0.8.1"}"#)?;
        let client=MockHttp{responses:Map::new()};
        assert_eq!(run_cli_check(root,None,&client)?.status,"skipped");
        fs::create_dir_all(root.join("ATFC"))?;fs::write(root.join("ATFC/repo.txt"),"demo/atfc")?;
        let api=atfc_api(root).unwrap();
        let digest=format!("sha256:{}","a".repeat(64));
        let payload=serde_json::json!([{"tag_name":"v0.8.2","assets":[{"name":"ATFC-0.8.2-from-0.8.1.zip","browser_download_url":"https://github.com/demo/atfc/releases/download/v0.8.2/ATFC-0.8.2-from-0.8.1.zip","digest":digest}]}]);
        let client=MockHttp{responses:Map::from([(api,Ok(payload.to_string().into_bytes()))])};
        assert_eq!(run_cli_check(root,None,&client)?.status,"update_available");
        assert_eq!(run_cli_check(root,Some("stable"),&client)?.latest_tag.as_deref(),Some("v0.8.2"));
        Ok(())
    }
'''+s[end:]
 p.write_text(s,encoding='utf8')
 # Existing upstream downloader tests still cover upstream staging internals; new
 # production GUI tests exercise the strict ATFC route without any bypasses.
 edit(test,'b.text.contains("v0.7.0 → v0.7.1 available")','b.text.contains("v0.7.0 → v0.7.1 hazır")')
 p=d/test;s=p.read_text(encoding='utf8')
 start=s.index('fn startup_update_check_silent_offline_and_tools_overlay_controls()')
 end=s.index('\n#[test]',start)
 f=s[start:end]
 f=f.replace('a.version = "v0.7.0".into();','a.version = "0.8.1".into();\n    atfc_channel_fixture(d.path())?;')
 f=f.replace('updater::DEFAULT_RELEASE_API.into()','ATFC_FIXTURE_API.into()')
 f=f.replace('''(
            ATFC_FIXTURE_API.into(),
            Err("HTTP 403 rate limit".into()),
        ),
        (
            updater::DEFAULT_FALLBACK_RELEASE_API.into(),
            Ok(release_json.to_vec()),
        ),''','''(ATFC_FIXTURE_API.into(),Ok(release_json.to_vec())),''')
 f=f.replace('v0.7.1','v0.8.2').replace('https://git.gtahub.st/larp-more-better/larp-more-better/releases/tag/v0.8.2','https://github.com/demo/atfc/releases/tag/v0.8.2')
 f=f.replace('"name": "LarpMoreBetter-v0.8.2.zip", "browser_download_url": "https://git.gtahub.st/dl/lmb-071.zip"','"name": "ATFC-0.8.2-from-0.8.1.zip", "browser_download_url": "https://github.com/demo/atfc/releases/download/v0.8.2/ATFC-0.8.2-from-0.8.1.zip", "digest":"sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"')
 f=f.replace('https://git.gtahub.st/dl/SHA256SUMS.txt','https://github.com/demo/atfc/releases/download/v0.8.2/SHA256SUMS.txt').replace('via GTA HUB fallback','via the ATFC channel')
 s=s[:start]+f+s[end:]
 for name in ['gui_update_apply_downloads_verifies_sha256_and_preserves_user_files','gui_update_rollback_button_restores_previous_version_and_lmb_toml']:
  start=s.index('fn '+name+'()')
  end=s.find('\n#[test]',start);end=len(s) if end<0 else end
  f=s[start:end]
  f=f.replace('    use sha2::{Digest, Sha256};\n    use std::io::Write;\n','')
  f=f.replace('let mut a = app(d.path())?;','let mut a = app(d.path())?;\n    atfc_channel_fixture(d.path())?;\n    a.version="0.8.1".into();')
  f=f.replace('a.version = "v0.7.0".into();','').replace('br#"{"version":"v0.7.0"}"#','br#"{"version":"0.8.1"}"#')
  i=f.index('    let mut zip_buf');j=f.index('    frame(&mut a)?;',i)
  f=f[:i]+'''    let (info,feed)=atfc_update_fixture()?;
    a.http=Arc::new(feed);a.update=Some(info);
'''+f[j:]
  f=f.replace('r#"{"version":"v0.7.1"}"#','ATFC_FIXTURE_VERSION').replace('r#"{"version":"v0.7.0"}"#','r#"{"version":"0.8.1"}"#')
  # exercise new home button for the actual update
  f=f.replace('click(&mut a, UPDATE_APPLY)?;','click(&mut a, ATFC_HOME_UPDATE)?;')
  s=s[:start]+f+s[end:]
 s+=r'''
const ATFC_FIXTURE_API:&str="https://api.github.com/repos/demo/atfc/releases?per_page=100";
const ATFC_FIXTURE_VERSION:&str=r#"{"version":"0.8.2","min_launcher":"0.8.2","cache_epoch":"v080-a","config_schema":1,"shader_hash":"1b3ed57b2809074f3ad7d4a28fca95720ed75ce97af8cacba46905224044d077"}"#;
fn atfc_channel_fixture(root:&Path)->Result<()> {
 fs::create_dir_all(root.join("ATFC"))?;
 fs::write(root.join("ATFC/repo.txt"),"demo/atfc")?;
 fs::write(root.join("bin/version.json"),br#"{"version":"0.8.1"}"#)?;
 Ok(())
}
fn atfc_update_fixture()->Result<(updater::ReleaseInfo,MapHttp)> {
 use std::io::Write;
 use sha2::{Digest,Sha256};
 let mut z=zip::ZipWriter::new(std::io::Cursor::new(Vec::new()));
 for (p,b) in [
 ("bin/version.json",ATFC_FIXTURE_VERSION.as_bytes()),("bin/larp.exe",b"new-engine-bytes".as_slice()),("bin/larp-znver5.exe",b"cpu".as_slice()),("bin/BUILD.txt",b"build".as_slice()),("bin/SHA256SUMS.txt",b"sums".as_slice()),("bin/shader-replace/MANIFEST.json",b"{}".as_slice()),("larp-launcher.exe",b"MZfixture".as_slice())] {
  z.start_file(p,zip::write::SimpleFileOptions::default())?;z.write_all(b)?;
 }
 let bytes=z.finish()?.into_inner();let digest=format!("{:x}",Sha256::digest(&bytes));
 let name="ATFC-0.8.2-from-0.8.1.zip";
 let url=format!("https://github.com/demo/atfc/releases/download/v0.8.2/{name}");
 let sums="https://github.com/demo/atfc/releases/download/v0.8.2/SHA256SUMS.txt";
 let info=updater::parse_release_json(serde_json::json!({"tag_name":"v0.8.2","assets":[{"name":name,"browser_download_url":url,"digest":format!("sha256:{digest}")},{"name":"SHA256SUMS.txt","browser_download_url":sums}]}).to_string().as_bytes())?;
 Ok((info,MapHttp(larp_settings::Map::from([(url,Ok(bytes)),(sums.into(),Ok(format!("{digest}  {name}\n").into_bytes()))]))))
}
#[test]
fn atfc_home_channel_and_preview()->Result<()> {
 let d=tempfile::tempdir()?;let mut a=app(d.path())?;
 assert_eq!(click(&mut a,ATFC_HOME_UPDATE)?,Action::Open(d.path().join("ATFC/repo.txt")));
 atfc_channel_fixture(d.path())?;
 a.version="0.8.1".into();
 if let Some(art)=std::env::var_os("ATFC_PREVIEW_ART"){a.art=PathBuf::from(art);a.sources=None;a.resampled=false;}
 let (info,_)=atfc_update_fixture()?;a.update=Some(info);
 for (w,h) in [(1280,800),(1024,680)] {
  a.paint(OutputSpec::new(w,h,1))?;a.soft_publish();
  assert!(a.hits.iter().any(|h|h.node==ATFC_HOME_UPDATE));
  if let Some(out)=std::env::var_os("ATFC_PREVIEW_DIR") {
   let out=PathBuf::from(out);fs::create_dir_all(&out)?;
   larp_ui::soft::write_png(&a.software(),&out.join(format!("home-{w}.png")))?;
  }
 }
 Ok(())
}
'''
 p.write_text(s,encoding='utf8')
 p=d/test;s=p.read_text(encoding='utf8');i=s.index('fn recomplauncher_suppresses_the_startup_update_check()');j=s.index('\n#[test]',i)
 f=s[i:j].replace('let mut a = app(d.path())?;','let mut a = app(d.path())?;\n    atfc_channel_fixture(d.path())?;').replace('assert_eq!(calls.load(Ordering::SeqCst), 4);','assert_eq!(calls.load(Ordering::SeqCst), 2);')
 p.write_text(s[:i]+f+s[j:],encoding='utf8')
 edit(paint,'Rect::new(x + 47., y + 25., 46., 30.)','Rect::new(x + 47., y + 25., 54., 30.)')
 edit(gui,'    "Display & HDR",\n    "Controls",\n    "Overlay & HUD",','    "Display",\n    "Controls",\n    "Overlay",')
 edit(gui,'    "Pre-Launch",\n    "Mods",','    "Prelaunch",\n    "Mods",')
