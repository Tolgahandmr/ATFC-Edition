        label(p, "ATFC", x+48., y+200., 88., WHITE);
        label(p, "EDITION", x+54., y+246., 36., PINK);
        let v=format!("LMB {}  ·  ATFC R{}",updater::format_display_version(&self.version),updater::ATFC_REVISION);
        label(p,&v,x+51.,y+278.,17.,SUB);
        self.button(p,PLAY,Rect::new(x+48.,y+300.,280.,68.),"OYNA",false);
        let ready = self.update.as_ref().is_some_and(|u| u.has_download());
        let connected = updater::atfc_api(&self.root).is_some();
        let (update_id, update_label) = if self.busy() || self.update_job.is_some() {
            (0, "Bekleyin…")
        } else if !connected {
            (ATFC_HOME_UPDATE, "Kanalı bağla")
        } else if ready && !self.game_running {
            (ATFC_HOME_UPDATE, "LMB + ATFC Güncelle")
        } else {
            (ATFC_HOME_UPDATE, "Güncellemeleri kontrol et")
        };
        self.button(p,update_id,Rect::new(x+340.,y+300.,284.,68.),update_label,ready&&!self.game_running);
        let can=self.writable()&&!self.busy()&&!self.game_running;
        let active=self.active_preset().starts_with("ATFC 8/16 (");
        let profile=Rect::new(x+48.,y+382.,576.,74.);
        p.rect(profile,Rgba::hex(0x1e283c).with_alpha(244),12.);
        p.border(profile,if active{CYAN}else{PINK.alpha(0.85)},1.5,12.,None);
        label(p,"8 GB VRAM / 16 GB RAM",profile.x+17.,profile.y+28.,21.,WHITE);
        label(p,"1080p için dengeli bellek profili",profile.x+17.,profile.y+55.,16.,SUB);
        self.button(p,if can{ATFC_816}else{0},Rect::new(profile.right()-158.,profile.y+14.,144.,45.),if active{"Etkin ✓"}else{"Uygula"},active);
        let tr=updater::calypso::installed(&self.root);
        let mfg=mfg_unlocker::installed_mfg_unlockers(&self.root).next().is_some();
        let fm=self.root.join("bin/plugins/gta6-custom-radio.asi").is_file();
        self.button(p,HOME_MODS_PILL,Rect::new(x+48.,y+466.,134.,36.),"Modlar",self.cfg.mods.clean_launch);
        self.button(p,if can{ATFC_TR}else{0},Rect::new(x+190.,y+466.,143.,36.),if tr{"TR Kaldır"}else{"TR Kur"},tr);
        self.button(p,if can&&self.mfg_controls_visible(){ATFC_HOME_MFG}else{0},Rect::new(x+341.,y+466.,156.,36.),if !self.mfg_controls_visible(){"MFG —"}else if mfg{"MFG Kaldır"}else{"MFG Kur"},mfg);
        let r=Rect::new(x+505.,y+466.,119.,36.);
        p.rect(r,if fm{Rgba::hex(0x263b42)}else{PANEL},9.);
        p.text_center(if fm{"Aleyna FM"}else{"FM —"},r.x+r.w/2.,r.y+23.,ty(15.),if fm{GREEN}else{SUB});
        if self.cfg.achievements.enabled {
            self.paint_home_trophy_pill(p,Rect::new(x+378.,y+212.,246.,65.));
        }
