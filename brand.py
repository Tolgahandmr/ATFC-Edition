"""ATFC visual layer, independent of engine and component installer."""
def customize(d):
 def edit(f,a,b,all=False):
  p=d/f;s=p.read_text(encoding='utf8')
  n=s.count(a)
  if not n or (n!=1 and not all):raise ValueError((f,a[:80],n))
  p.write_text(s.replace(a,b),encoding='utf8')
 paint='src/gui/paint.rs'; gui='src/gui.rs'
 for a,b in {'0x100e20':'0x0b1020','0x201c33':'0x181c30','0x4a415f':'0x383d57','0xff94b8':'0xff8fae','0xffc573':'0xffc68f','0xff9184':'0xff9a91','0xff75b6':'0xeb72ac','0x14353e':'0x352440','0x36314c':'0x302b48','[16., 14., 32.]':'[11., 16., 32.]','[16, 14, 32, 255]':'[11, 16, 32, 255]'}.items():
  edit(paint,a,b,True)
 edit(paint,'[70., 96., 130., 96., 132., 130., 112., 70., 72.]','[103., 87., 83., 93., 86., 100., 99., 87., 86.]')
 edit(gui,'''    "Home",
    "Graphics",
    "Display",
    "Controls",
    "Overlay",
    "Experimental",
    "Prelaunch",
    "Mods",
    "Tools",''','''    "Ana Sayfa",
    "Grafik",
    "Ekran",
    "Kontrol",
    "Arayüz",
    "Deneysel",
    "Başlatma",
    "Modlar",
    "Araçlar",''')
 edit(paint,'y + 18., TAB_W[i], 44.','y + 10., TAB_W[i], 60.')
 edit(paint,'''        let badge = Rect::new(x + 47., y + 25., 54., 30.);
        p.gradient(badge, GRAD, 45., 8.);
        p.text_center("ATFC", badge.x + badge.w * 0.5, y + 47., ty(14.), DARK);
        label(p, "EDITION", badge.right() + 11., y + 48., 22., WHITE);''','''        let badge = Rect::new(x + 28., y + 16., 47., 47.);
        p.gradient(badge, GRAD, 45., 11.);
        p.shape(Rect::new(badge.x+8.,badge.y+7.,31.,32.),Shape::TriangleUp, DARK);
        p.rect(Rect::new(badge.x+19.,badge.y+21.,9.,12.), PINK, 2.);
        label(p, "ATFC", x+87., y+40., 28., WHITE);
        label(p, "E D I T I O N", x+88., y+61., 14., PINK);
        p.rect(Rect::new(x+28.,y+78.,1224.,2.),LINE,0.);''')
 edit(paint,'self.button(p, NAV + i as u32, r, t, current == Some(i))','self.nav_button(p, NAV + i as u32, r, t, current == Some(i),i)')
 edit(paint,'    fn banner_strip(','''    fn nav_button(&mut self,p:&mut Painter,id:u32,r:Rect,t:&str,on:bool,i:usize) {
        let color=if on {PINK} else {SUB};
        p.rect(r,if on{Rgba::hex(0x33253d)}else{BASE},9.);
        if on {p.rect(Rect::new(r.x+8.,r.bottom()-3.,r.w-16.,2.),PINK,1.);}
        let x=r.x+r.w/2.-10.;let y=r.y+9.;
        let rr=|a,b,w,h|Rect::new(x+a,y+b,w,h);
        match i {
          0=>{p.shape(rr(0.,0.,20.,12.),Shape::TriangleUp,color);p.rect(rr(4.,11.,12.,11.),color,2.);}
          1=>{for (j,h) in [8.,14.,22.].iter().enumerate(){p.rect(rr(j as f32*7.,22.-h,5.,*h),color,1.);}}
          2=>{p.border(rr(0.,0.,20.,16.),color,2.,3.,None);p.rect(rr(9.,16.,2.,6.),color,1.);p.rect(rr(5.,21.,10.,2.),color,1.);}
          3=>{p.border(rr(0.,4.,20.,15.),color,2.,6.,None);p.rect(rr(5.,7.,2.,8.),color,1.);p.rect(rr(2.,10.,8.,2.),color,1.);p.rect(rr(14.,9.,3.,3.),color,2.);}
          4=>{p.border(rr(0.,0.,20.,21.),color,2.,3.,None);p.rect(rr(4.,5.,12.,3.),color,1.);p.rect(rr(4.,11.,7.,5.),color,1.);}
          5=>{p.shape(rr(0.,0.,20.,22.),Shape::TriangleUp,color);p.rect(rr(9.,8.,2.,7.),BASE,1.);p.rect(rr(9.,17.,2.,2.),BASE,1.);}
          6=>{p.shape(rr(1.,0.,20.,22.),Shape::TriangleRight,color);}
          7=>{for a in [0.,11.] {for b in [0.,11.] {p.rect(rr(a,b,9.,9.),color,2.);}}}
          _=>{p.border(rr(0.,0.,21.,21.),color,2.,6.,None);p.rect(rr(5.,9.,11.,3.),color,1.);p.rect(rr(9.,5.,3.,11.),color,1.);}
        }
        let token=TypeToken{size:14.,line:19.,semibold:true};
        p.text_center(t,r.x+r.w/2.,r.y+48.,token,if on{WHITE}else{SUB});
        p.hit(id,Part::Button,r);self.mark(p,id,r);
    }
    fn banner_strip(''')
 edit(paint,'let hot = id == PLAY || id == NEXT;','let hot = id == PLAY || id == NEXT || (id==ATFC_HOME_UPDATE && active);')
 edit(paint,'if active {\n                    CYAN','if active {\n                    PINK')
 edit(paint,'''        if !self.logo_art {
            label(p, "Larp More Better", x + 48., y + 210., 46., WHITE);
            label(p, "ATFC Edition", x + 48., y + 274., 57., PINK);
        }''','''        if !self.logo_art {
            p.rect(Rect::new(x+48.,y+130.,4.,135.),PINK,2.);
            label(p, "ATFC", x + 70., y + 222., 88., WHITE);
            label(p, "E D I T I O N", x + 73., y + 260., 28., PINK);
            let v=format!("LMB {}   /   ATFC R{}",updater::format_display_version(&self.version),updater::ATFC_REVISION);
            label(p,&v,x+73.,y+292.,17.,SUB);
        }''')
 edit(paint,'"PLAY",\n            false,','"OYNA",\n            false,')
 edit(paint,'let version = format!("ATFC {}", updater::format_display_version(&self.version));','let version = format!("ATFC R{}",updater::ATFC_REVISION);')
 edit(paint,'"Quality preset"','"Grafik profili"')
 edit(paint,'"System health"','"Sistem durumu"')
 edit(paint,'"RECOMMENDED"','"ÖNERİLEN"')
 edit(paint,'"Tools", x + 48.','"Araçlar", x + 48.')
 edit(paint,'"Choose game"','"Oyunu seç"',True)
 edit(paint,'"Change game"','"Oyun konumu"',True)
 edit(paint,'"Add to Steam"','"Steam’e ekle"',True)
 edit(paint,'"Clean Session ON · Mods bypassed"','"Temiz oturum · Modlar kapalı"')
 edit(paint,'"Mods · Open Mods tab"','"Modları yönet"')
 edit(paint,'"Mods: VISE + {n} active · Clean Session OFF"','"VISE + {n} etkin mod"')
 edit(paint,'"Mods: {n} active · Clean Session OFF"','"{n} etkin mod"')
 # Show real filesystem presence, not claimed in-game activation.
 edit(paint,'        let mut slot = 0.;','''        let files=[("TR",self.root.join("bin/CalypsoTR.dll").is_file() && self.root.join("bin/winmm.dll").is_file()),("MFG",self.root.join("bin/mfg/MFGUnlocker.dll").is_file()),("FM",self.root.join("bin/plugins/gta6-custom-radio.asi").is_file())];
        for (i,(name,present)) in files.into_iter().enumerate() {
          let r=Rect::new(x+475.+i as f32*50.,y+466.,44.,36.);
          p.rect(r,if present{Rgba::hex(0x263b42)}else{PANEL},9.);
          p.text_center(name,r.x+22.,r.y+23.,ty(14.),if present{GREEN}else{SUB});
        }
        let mut slot = 0.;''')
 edit(paint,'.clamp(230., 460.)','.clamp(230., 412.)')
 # Selection and tool card geometry stay identical; the brand is systemic.
 edit(paint,'p.rect(r, if on { Rgba::hex(0x352440) } else { PANEL }, 16.);','''p.rect(r, if on { Rgba::hex(0x352440) } else { PANEL }, 12.);
            for k in 0..5 { p.rect(Rect::new(r.x+16.+k as f32*9.,r.bottom()-8.,7.,3.),if k<=i {PINK}else{LINE},1.); }''')
