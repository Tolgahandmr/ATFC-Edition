# R5 design and memory profile. Called at end of apply.py, with d, edit and here.
def replace_all(f, pairs):
    p=d/f
    s=p.read_text(encoding='utf8')
    for a,b in pairs:
        s=s.replace(a,b)
    p.write_text(s,encoding='utf8')
def replace_between(f,a,b,new):
    p=d/f;s=p.read_text(encoding='utf8'); i=s.index(a);j=s.index(b,i+len(a))
    p.write_text(s[:i]+new+s[j:],encoding='utf8')

# Keep the stock engine, but apply its supported memory controls atomically.
edit('src/preset_library.rs','pub fn discover(root: &Path) -> Vec<Preset> {','''pub fn atfc_816(dlss: bool) -> Preset {
    let mut doc = BUILTIN_PRESETS[3].settings.clone();
    // Balanced Series X base, full textures, controlled streaming, no RR.
    doc.set("meta", "console", "series-x");
    for (key, value) in [
        ("upscaler", if dlss {"dlss"} else {"fsr"}),
        ("directional_shadow_quality", "medium"),
        ("local_shadow_quality", "medium"),
        ("reflection_quality", "medium"),
        ("volumetrics_quality", "medium"),
        ("texture_detail", "full"),
        ("prewarm_tier", "essential"),
        ("latency_mode", if dlss {"reflex"} else {"off"}),
    ] { doc.set("graphics", key, value); }
    doc.set("graphics", "rr_raw", LmbValue::Bool(false));
    Preset::new(if dlss {"ATFC 8/16 (DLSS)"} else {"ATFC 8/16 (FSR)"}, doc)
}
pub fn discover(root: &Path) -> Vec<Preset> {''')
# Apply the stock low-spec reset and custom overrides in one saved transaction.
edit('src/preset_library.rs','        presets::apply_preset(doc, preset);','''        if preset.name.starts_with("ATFC 8/16 (") {
            let mfg = doc.get("graphics", "mfg_unlocker").cloned();
            presets::apply_preset(doc, &BUILTIN_PRESETS[3]);
            presets::apply_preset(doc, preset);
            if let Some(v) = mfg { doc.set("graphics", "mfg_unlocker", v); }
        } else {
            presets::apply_preset(doc, preset);
        }''')
edit('src/preset_library.rs','    let mut presets = BUILTIN_PRESETS.to_vec();','''    let mut presets = BUILTIN_PRESETS.to_vec();
    presets.extend([atfc_816(true), atfc_816(false)]);''')
edit('src/gui.rs','const ATFC_HOME_MFG: u32 = 2083;','const ATFC_HOME_MFG: u32 = 2083;\nconst ATFC_816: u32 = 2084;')
edit('src/gui.rs','            ATFC_HOME_UPDATE => {','''            ATFC_816 => {
                if self.writable() && !self.busy() {
                    let dlss = self.hw.vendor_name() == "nvidia" &&
                        matches!(self.hw.arch_name(), "turing" | "ampere" | "ada" | "blackwell");
                    self.apply_template(&preset_library::atfc_816(dlss))?;
                }
            }
            ATFC_HOME_UPDATE => {''')
edit('src/gui.rs','self.save_now(&format!("{name} applied"), |cfg| {','self.save_now(&format!("{name} uygulandı"), |cfg| {')
# Render translations at UI boundary so registry names / search semantics / engine tokens do not change.
shutil.copy(here/'tr.rs',d/'src/gui/tr.rs')
edit('src/gui.rs','mod rows;','mod rows;\nmod tr;')
edit('src/gui.rs','|| matches.iter().any(|hit| match (*hit, row.source) {','|| tr::normalize(tr::translate(row.title)).contains(&tr::normalize(query))\n                            || matches.iter().any(|hit| match (*hit, row.source) {')
edit('src/gui/paint.rs','    p.text(s, x, y, ty(size), c, false);','    p.text(tr::translate(s), x, y, ty(size), c, false);')
edit('src/gui/paint.rs','    let mut t = s.chars().take(150).collect::<String>();','    let mut t = tr::translate(s).chars().take(150).collect::<String>();')
# Keep ids, input logic and exact dimensions. Nine independent page backgrounds.
edit('src/gui.rs','    alternate: Option<Image>,','''    bg_page: Option<usize>,
    bg_from: Option<Image>,
    bg_target: Option<Image>,
    bg_started: f64,
    bg_step: u8,''')
edit('src/gui.rs','            alternate: None,','''            bg_page: None,
            bg_from: None,
            bg_target: None,
            bg_started: 0.,
            bg_step: 0,''')
replace_between('src/gui/paint.rs','    fn background(&mut self','    fn reduced(&self)',(here/'r5_bg.rs').read_text(encoding='utf8'))
edit('src/gui/paint.rs','        self.background(w, h, s, x, y);\n        self.seq += 1;\n        self.animate = false;','''        self.animate = false;
        self.background(w, h, s, x, y);
        self.seq += 1;''')
edit('src/gui/paint.rs','                    251','                    105')
# R5 home: actions together, one-click profile on its own, separate optional mods.
replace_between('src/gui/paint.rs','        if !self.logo_art {\n            p.rect(Rect::new(x+48.','        let mut slot = 0.;',(here/'r5_home.rs').read_text(encoding='utf8'))
replace_all('src/gui/paint.rs',[
 ('p.rect(Rect::new(x+28.,y+78.,1224.,2.),LINE,0.);','p.rect(Rect::new(x+28.,y+78.,1224.,1.),LINE,0.);'),
 ('let badge = Rect::new(x + 28., y + 16., 47., 47.);','let badge = Rect::new(x + 28., y + 16., 47., 47.);'),
 ('label(p, "E D I T I O N", x+88., y+61., 14., PINK);','label(p, "EDITION", x+88., y+61., 14., PINK);'),
 ('"In Steam · Add again"','"Steam’e yeniden ekle"'),
 ('"All good".to_string()','"Sorun yok".to_string()'),
 ('"1 issue".to_string()','"1 uyarı".to_string()'),
 ('format!("{n} issues")','format!("{n} uyarı")'),
 ('"No settings match \\"{}\\""','"Ayar bulunamadı: \\"{}\\""'),
 ('"LARP MORE BETTER · SETUP"','"ATFC EDITION · KURULUM"'),
])
# Turkish details and setting choices: translation is just display, not tokens.
p=d/'src/gui/rows.rs';s=p.read_text(encoding='utf8')
s=s.replace('    pub(crate) fn label(self, raw: &str) -> String {','''    pub(crate) fn label(self, raw: &str) -> String {
        let text=self.english_label(raw);
        super::tr::translate(&text).to_string()
    }
    fn english_label(self, raw: &str) -> String {''')
p.write_text(s,encoding='utf8')
# Let setup apply the new artwork files in additive personal bundles.
p=d/'src/updater/atfc_personal.rs'
if p.exists():
 s=p.read_text(encoding='utf8')
 s=s.replace('|"artwork/launcher_hero.png"', '|"artwork/launcher_hero.png"|"artwork/atfc_tab_graphics.jpg"|"artwork/atfc_tab_display.jpg"|"artwork/atfc_tab_controls.jpg"|"artwork/atfc_tab_overlay.jpg"|"artwork/atfc_tab_experimental.jpg"|"artwork/atfc_tab_prelaunch.jpg"|"artwork/atfc_tab_mods.jpg"|"artwork/atfc_tab_tools.jpg"')
 p.write_text(s,encoding='utf8')
# Extend preview and coverage.
edit('src/gui/tests.rs','(Page::Home,"home"),(Page::Graphics,"graphics"),(Page::Mods,"mods"),(Page::Tools,"tools")','(Page::Home,"home"),(Page::Graphics,"graphics"),(Page::Display,"display"),(Page::Controls,"controls"),(Page::Overlay,"overlay"),(Page::Experimental,"experimental"),(Page::PreLaunch,"prelaunch"),(Page::Mods,"mods"),(Page::Tools,"tools")')
edit('src/gui/tests.rs','format!("r3-{name}.png")','format!("r5-{name}.png")')
with (d/'src/gui/tests.rs').open('a',encoding='utf8') as f:f.write((here/'r5_tests.rs').read_text(encoding='utf8'))
# Private channel. No credentials are embedded in distributions or passed to arbitrary hosts.
edit('src/updater.rs','pub struct WinHttpClient;','pub struct WinHttpClient;\n'+(here/'r5_auth.rs').read_text(encoding='utf8'))
edit('src/updater.rs','            winhttp_get(url, max_bytes, headers, on_progress)','''            if let Some(result)=private_channel_bytes(url,max_bytes) {
                match result {
                    Ok(bytes)=>{let n=bytes.len() as u64;on_progress(n,Some(n));return Ok(bytes)},
                    Err(private_error)=>{
                        // For public releases normal WinHTTP still works. Do not leak auth.
                        return winhttp_get(url,max_bytes,headers,on_progress).map_err(|_|private_error);
                    }
                }
            }
            let r=winhttp_get(url, max_bytes, headers, on_progress);
            if r.is_err() && url==atfc_channel::API {
                return Err(anyhow::anyhow!("Özel ATFC kanalı: GitHub CLI kurun ve bir kez gh auth login yapın."));
            }
            r''')
# Translate display-only choices at the renderer; keep model/automation labels stable.
# (Row::label is also checked by upstream tests and is part of UI automation contracts.)
p=d/'src/gui/rows.rs';s=p.read_text(encoding='utf8')
s=s.replace('''        let text=self.english_label(raw);
        super::tr::translate(&text).to_string()
    }
    fn english_label(self, raw: &str) -> String {''','')
p.write_text(s,encoding='utf8')
edit('src/gui/paint.rs','                    &row.label(&raw),','                    tr::translate(&row.label(&raw)),')
edit('src/gui/paint.rs','        imageops::{self, FilterType},','        imageops::FilterType,') if False else None
replace_all('src/gui/paint.rs',[('imageops::{self, FilterType}', 'imageops::FilterType')])
# Turkish explanatory text for settings with important hardware tradeoffs.
edit('src/gui/paint.rs','        let about = row.map_or("", |row| row.about);','        let about = row.map_or("", |row| tr::about(row.key,row.about));')
edit('src/gui/paint.rs','                row.help,','                tr::translate(row.help),')
replace_all('src/gui/paint.rs',[
 ('"Quality · 2× FG"','"Kalite · 2× FG"'),
 ('"Balanced · 2× FG"','"Dengeli · 2× FG"'),
 ('"Balanced RR · 2× FG"','"Dengeli RR · 2× FG"'),
])
replace_all('src/gui/achievements_view.rs',[('format!("Trophies: {} / {}", s.base_unlocked, s.base_total)','format!("Başarı: {} / {}", s.base_unlocked, s.base_total)')])
# Capture CLI errors in a normal Rust test, including under Windows CI.
with (d/'src/main.rs').open('a',encoding='utf8') as f:f.write('\n#[cfg(test)]\n#[test]\nfn atfc_cli_self_test_matrix() -> Result<()> { self_test() }\n')
