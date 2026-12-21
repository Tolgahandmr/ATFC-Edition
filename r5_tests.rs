
#[test]
fn atfc_r5_profile_applies_supported_memory_settings() -> Result<()> {
    let d=tempfile::tempdir()?; let mut a=app(d.path())?;
    a.hw.vendor=Some(0x10de);a.hw.gpu_arch=Some("ampere".into());
    a.save_now("fixture",|c|{
        c.edit_document(|doc|{
            doc.set("display","resolution","1920x1080");
            doc.set("graphics","mfg_unlocker","off");
            doc.set("graphics","ray_reconstruction",larp_settings_core::toml::LmbValue::Bool(true));
        });Ok(())
    })?;
    frame(&mut a)?; click(&mut a,ATFC_816)?;
    let s=saved(&a)?;let doc=s.document();
    assert_eq!(doc.get("graphics","vram_limit").and_then(|v|v.as_str()),Some("85"));
    assert_eq!(doc.get("graphics","low_memory").and_then(|v|v.as_str()),Some("on"));
    assert_eq!(doc.get("graphics","stream_budget").and_then(|v|v.scalar_text()).as_deref(),Some("3600"));
    assert_eq!(doc.get("graphics","prewarm_tier").and_then(|v|v.as_str()),Some("essential"));
    assert_eq!(doc.get("graphics","upscaler").and_then(|v|v.as_str()),Some("dlss"));
    assert_eq!(doc.get("graphics","mfg_unlocker").and_then(|v|v.as_str()),Some("off"));
    assert_eq!(doc.get("display","resolution").and_then(|v|v.as_str()),Some("1920x1080"));
    assert!(!d.path().join("bin/winmm.dll").exists());
    assert!(a.active_preset().starts_with("ATFC 8/16"));
    a.hw.vendor=Some(0x1002);a.hw.gpu_arch=Some("rdna2".into());
    click(&mut a,ATFC_816)?;
    let s=saved(&a)?;assert_eq!(s.document().get("graphics","upscaler").and_then(|v|v.as_str()),Some("fsr"));
    Ok(())
}

#[test]
fn atfc_r5_fade_ends_and_respects_reduce_motion() -> Result<()> {
    let d=tempfile::tempdir()?; let mut a=app(d.path())?;
    a.smoke=false;a.os_reduce=false;a.cfg.ui.reduce_motion=false;
    a.goto(Page::Display);frame(&mut a)?;
    assert!(a.bg_from.is_some() && a.bg_target.is_some());
    a.bg_started-=1.;
    frame(&mut a)?;
    assert!(a.bg_from.is_none() && a.bg_target.is_none());
    let previous=a.backdrop.rgba.clone();
    a.cfg.ui.reduce_motion=true;a.goto(Page::Mods);frame(&mut a)?;
    assert!(a.bg_from.is_none() && a.bg_target.is_none());
    assert_ne!(a.backdrop.rgba,previous);
    Ok(())
}
