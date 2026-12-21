// ATFC presentation. User media is local and never part of the update feed.
use std::{path::Path,ptr::null_mut,time::{Duration,Instant},thread};
use windows_sys::Win32::{Graphics::Gdi::*,UI::{WindowsAndMessaging::*,Input::KeyboardAndMouse::GetAsyncKeyState},Foundation::HWND};
#[link(name="winmm")]
unsafe extern "system" { fn PlaySoundW(s:*const u16,h:*mut std::ffi::c_void,flags:u32)->i32; }
struct Screen(HWND,i32,i32);
impl Drop for Screen {
 fn drop(&mut self){unsafe{PlaySoundW(std::ptr::null(),null_mut(),0);DestroyWindow(self.0);}}
}
impl Screen {
 fn create(movie:bool)->Option<Self>{unsafe{
  let (w,h)=(GetSystemMetrics(SM_CXSCREEN),GetSystemMetrics(SM_CYSCREEN));
  let (x,y)=if movie{(w,h)}else{(w.min(1280),h.min(800))};
  let hwnd=CreateWindowExW(WS_EX_TOOLWINDOW|WS_EX_TOPMOST,windows_sys::w!("STATIC"),windows_sys::w!("ATFC"),WS_POPUP|WS_DISABLED,(w-x)/2,(h-y)/2,x,y,null_mut(),null_mut(),null_mut(),null_mut());
  if hwnd.is_null(){return None}
  ShowWindow(hwnd,SW_SHOWNOACTIVATE);
  Some(Self(hwnd,x,y))
 }}
 fn pump(&self)->bool{unsafe{
  let mut m:MSG=std::mem::zeroed();
  while PeekMessageW(&mut m,self.0,0,0,PM_REMOVE)!=0 {
   if m.message==WM_CLOSE || m.message==WM_QUIT{return false}
   DispatchMessageW(&m);
  }
  GetAsyncKeyState(27)>=0 && IsWindow(self.0)!=0
 }}
 fn draw(&self,pixels:&[u8],w:i32,h:i32){unsafe{
  if pixels.len()!=(w*h*4) as usize{return}
  let mut bi:BITMAPINFO=std::mem::zeroed();
  bi.bmiHeader.biSize=std::mem::size_of::<BITMAPINFOHEADER>() as u32;
  bi.bmiHeader.biWidth=w;bi.bmiHeader.biHeight=-h;
  bi.bmiHeader.biPlanes=1;bi.bmiHeader.biBitCount=32;
  let dc=GetDC(self.0);
  if dc.is_null(){return}
  let x=self.1.min(self.2*w/h);let y=self.2.min(self.1*h/w);
  if x!=self.1 || y!=self.2 {PatBlt(dc,0,0,self.1,self.2,BLACKNESS);}
  StretchDIBits(dc,(self.1-x)/2,(self.2-y)/2,x,y,0,0,w,h,pixels.as_ptr().cast(),&bi,DIB_RGB_COLORS,SRCCOPY);
  ReleaseDC(self.0,dc);
 }}
}
fn jpeg(b:&[u8])->Option<Vec<u8>> {
 let mut img=image::load_from_memory_with_format(b,image::ImageFormat::Jpeg).ok()?.into_rgba8();
 if img.dimensions()!=(1920,1080){return None}
 for p in img.pixels_mut(){p.0.swap(0,2)}
 Some(img.into_raw())
}
fn sound(p:&Path){
 use std::os::windows::ffi::OsStrExt;
 let s:Vec<u16>=p.as_os_str().encode_wide().chain(Some(0)).collect();
 unsafe{PlaySoundW(s.as_ptr(),null_mut(),0x20003);}
}
pub fn show(root:&Path,movie:bool)->Option<impl FnOnce()>{
 let dir=root.join("ATFC");
 if dir.join("skip.txt").exists(){return None}
 let bytes=std::fs::read(dir.join(if movie{"play.mjpg"}else{"welcome.bgra"})).ok()?;
 let mut screen=None;
 if movie {
  let offsets:Vec<usize>=bytes.get(..1504)?.chunks_exact(4).map(|v|u32::from_le_bytes(v.try_into().unwrap()) as usize).collect();
  if offsets.len()!=376 || offsets[375]!=bytes.len() || !offsets.windows(2).all(|s|s[0]<s[1]){return None}
  let (tx,rx)=std::sync::mpsc::sync_channel(4);
  let worker=thread::Builder::new().spawn(move||{
   for (i,pair) in offsets.windows(2).enumerate(){
    if let Some(p)=jpeg(&bytes[pair[0]..pair[1]]) {
     if tx.send((i,p)).is_err(){break}
    }
   }
  }).ok()?;
  let next=rx.recv_timeout(Duration::from_secs(3)).ok()?;
  let win=Screen::create(true)?;
  win.pump();win.draw(&next.1,1920,1080);sound(&dir.join("play.wav"));
  let start=Instant::now();let mut pending=None;
  while start.elapsed().as_millis()<15000 {
   if !win.pump(){break}
   let t=start.elapsed().as_millis() as usize/40;
   let mut ready=None;
   while let Some(f)=pending.take().or_else(||rx.try_recv().ok()){
    if f.0>t {pending=Some(f);break}
    ready=Some(f);
   }
   if let Some(f)=ready{win.draw(&f.1,1920,1080);}
   thread::sleep(Duration::from_millis(4));
  }
  drop(rx);let _=worker.join();
  unsafe{PlaySoundW(std::ptr::null(),null_mut(),0);}
  if let Some(p)=jpeg(&std::fs::read(dir.join("loading.jpg")).ok()?){win.draw(&p,1920,1080)}
  screen=Some(win);
 }else{
  if bytes.len()!=16384000{return None}
  let win=Screen::create(false)?;
  win.pump();sound(&dir.join("welcome.wav"));let start=Instant::now();
  let mut last=99;
  while start.elapsed().as_millis()<6300 && win.pump(){
   let t=start.elapsed().as_millis();
   let i=if t<450{0}else if t<2250{1}else if t<4150{2}else{3};
   if i!=last{win.draw(&bytes[i*4096000..(i+1)*4096000],1280,800);last=i;}
   thread::sleep(Duration::from_millis(12));
  }
 }
 Some(move||{if let Some(win)=screen{
  let s=Instant::now();while s.elapsed().as_millis()<1100 && win.pump(){thread::sleep(Duration::from_millis(10));}
 }})
}
