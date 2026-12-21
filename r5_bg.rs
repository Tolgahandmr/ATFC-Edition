    fn background(&mut self, w: u32, h: u32, s: f32, x: f32, y: f32) {
        let page = self.page.tab().unwrap_or(0);
        let cheap = self.live_resize;
        let same_size = (self.backdrop.width, self.backdrop.height) == (w, h);
        let now = self.now();
        let changed = self.bg_page != Some(page) || !same_size || (!self.resampled && !cheap) || self.sources.is_none();
        if changed {
            let first = self.sources.is_none();
            self.sources = Some((None, None));
            self.resampled = !cheap;
            let filter = if cheap { FilterType::Nearest } else { FilterType::Triangle };
            let stems = ["launcher_hero", "atfc_tab_graphics", "atfc_tab_display", "atfc_tab_controls",
                "atfc_tab_overlay", "atfc_tab_experimental", "atfc_tab_prelaunch", "atfc_tab_mods", "atfc_tab_tools"];
            let art = load_artwork(&self.root, self.game.as_deref(), &self.art, stems[page]);
            self.custom_art = art.is_some();
            self.logo_art = false;
            let mut img = if let Some(art) = art {
                art.resize_to_fill(w, h, filter).to_rgba8()
            } else {
                let dusk = larp_ui::backdrop::dusk(w, h);
                let mut im = image::RgbaImage::from_raw(w, h, dusk.rgba).unwrap();
                if page != 0 {
                    let tints = [[0,0,0],[17,5,25],[2,18,24],[22,3,9],[10,12,24],[24,5,13],[5,22,15],[18,9,19],[3,15,28]];
                    for px in im.pixels_mut() {
                        for c in 0..3 { px.0[c] = px.0[c].saturating_add(tints[page][c]); }
                    }
                }
                im
            };
            if page == 0 {
                shade(&mut img, s, x, y, 110., 0.42);
            } else {
                // Leave enough contrast behind the controls while showing the artwork.
                for px in img.pixels_mut() {
                    px.0[0] = (px.0[0] as f32 * 0.65) as u8;
                    px.0[1] = (px.0[1] as f32 * 0.65) as u8;
                    px.0[2] = (px.0[2] as f32 * 0.70) as u8;
                    px.0[3] = 255;
                }
            }
            let target = Image { width: w, height: h, rgba: img.into_raw() };
            self.home_bg = page == 0;
            self.bg_page = Some(page);
            if !first && same_size && !cheap && !self.reduced() {
                self.bg_from = Some(self.backdrop.clone());
                self.bg_target = Some(target);
                self.bg_started = now;
                self.bg_step = 0;
            } else {
                self.bg_from = None;
                self.bg_target = None;
                self.backdrop = target;
                self.bg_revision += 1;
            }
        }
        if self.bg_from.is_some() && self.bg_target.is_some() {
            let t = if self.reduced() {1.} else {((now - self.bg_started) / 0.36).clamp(0.,1.)};
            let step = (t * 12.).floor() as u8;
            if step == 12 {
                self.backdrop = self.bg_target.take().unwrap();
                self.bg_from = None;
                self.bg_revision += 1;
            } else {
                if step != self.bg_step {
                    self.bg_step = step;
                    let v = step as f64 / 12.;
                    let alpha = (256. * v*v*(3.-2.*v)).round() as u16;
                    let from = self.bg_from.as_ref().unwrap();
                    let to = self.bg_target.as_ref().unwrap();
                    for ((out, a), b) in self.backdrop.rgba.iter_mut().zip(&from.rgba).zip(&to.rgba) {
                        *out = (((*a as u16)*(256-alpha)+(*b as u16)*alpha+128)>>8) as u8;
                    }
                    self.bg_revision += 1;
                }
                self.animate = true;
            }
        }
    }
