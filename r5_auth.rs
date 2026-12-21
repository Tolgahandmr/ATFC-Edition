// Private releases use the user's existing GitHub CLI session. Never read,
// store or print its credentials; invoke it only for this exact repository.
#[cfg(windows)]
fn private_channel_bytes(url:&str, max_bytes:usize)->Option<Result<Vec<u8>>> {
    use std::os::windows::process::CommandExt;
    use std::io::Read;
    let api = atfc_channel::API;
    let prefix = "https://github.com/Tolgahandmr/ATFC-Edition/releases/download/";
    let mut args:Vec<String> = Vec::new();
    if url == api {
        args.extend(["api","--hostname","github.com","repos/Tolgahandmr/ATFC-Edition/releases?per_page=100"].map(String::from));
    } else if let Some(path) = url.strip_prefix(prefix) {
        let (tag,name)=path.split_once('/')?;
        if !tag.starts_with("v8.") || !tag[1..].chars().all(|c|c.is_ascii_digit()||c=='.') ||
            !name.chars().all(|c|c.is_ascii_alphanumeric()||matches!(c,'-'|'.'|'_')) ||
            !(name=="SHA256SUMS.txt" || (name.starts_with("ATFC-")&&name.ends_with(".zip"))) {
            return Some(Err(anyhow::anyhow!("Geçersiz ATFC paket adresi")));
        }
        args.extend(["release","download",tag,"--repo","Tolgahandmr/ATFC-Edition","--pattern",name,"--output","-"].map(String::from));
    } else {return None}
    let paths = ["ProgramFiles","ProgramFiles(x86)","LOCALAPPDATA"].into_iter()
        .filter_map(std::env::var_os)
        .flat_map(|base| {
            let p=PathBuf::from(base);
            [p.join("GitHub CLI/gh.exe"),p.join("Microsoft/WinGet/Links/gh.exe")]
        });
    let exe=paths.into_iter().find(|p|p.is_file())?;
    let mut child=match std::process::Command::new(exe).args(args)
        .env("GH_PROMPT_DISABLED","1").env("GH_NO_UPDATE_NOTIFIER","1")
        .stdin(std::process::Stdio::null()).stderr(std::process::Stdio::null())
        .stdout(std::process::Stdio::piped()).creation_flags(0x08000000).spawn() {
        Ok(c)=>c,Err(e)=>return Some(Err(e.into()))
    };
    let mut b=Vec::new();
    let read=std::io::Read::take(child.stdout.take().unwrap(),max_bytes as u64+1).read_to_end(&mut b);
    if read.is_err()||b.len()>max_bytes {let _=child.kill();let _=child.wait();return Some(Err(anyhow::anyhow!("ATFC indirme sınırı aşıldı")))}
    Some(match child.wait(){
        Ok(s) if s.success()=>Ok(b),
        _=>Err(anyhow::anyhow!("Özel ATFC deposuna erişilemedi. GitHub CLI ile bir kez gh auth login yapın."))
    })
}
