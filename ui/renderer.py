"""Giao diện chuột; sơ đồ thu nhỏ không thay đổi tọa độ vật lý."""
from pathlib import Path
import warnings
from collections import OrderedDict
import pygame
from analytics.traffic_analyzer import summarize

COLORS = {"GREEN": (21, 128, 61), "YELLOW": (180, 110, 5), "RED": (220, 38, 38)}
BG, PANEL, TEXT, MUTED = (255, 255, 255), (248, 250, 252), (17, 24, 39), (71, 85, 105)
BORDER = (203, 213, 225)
CAR_PRESETS = ((26, 13), (20, 10), (14, 8), (11, 6))

class Renderer:
    def __init__(self):
        # Bật DPI awareness trước khi SDL tạo cửa sổ để tránh Windows phóng ảnh bitmap.
        try:
            import ctypes
            user32=ctypes.windll.user32
            if not user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4)):
                ctypes.windll.shcore.SetProcessDpiAwareness(2)
        except (AttributeError,OSError):
            pass
        pygame.init()
        width,height=pygame.display.get_desktop_sizes()[0]
        try:
            import ctypes
            from ctypes import wintypes
            area=wintypes.RECT()
            if ctypes.windll.user32.SystemParametersInfoW(48,0,ctypes.byref(area),0):
                width,height=area.right-area.left,area.bottom-area.top
        except (AttributeError,OSError):
            pass
        scale=min(.90,max(.1,(width-48)/1200),max(.1,(height-90)/860))
        self.window=pygame.display.set_mode((int(1200*scale),int(860*scale)),pygame.RESIZABLE)
        self.screen=pygame.Surface((1200,860))
        self.assets={}
        self.asset_errors=[]
        self.load_assets()
        self.drawn_vehicle_ids=[]
        self.exiting_vehicle_ids=[]
        self.vehicle_rects={}
        self.native_fonts={}
        self.overlays=[]
        self.sprite_cache={}
        self.text_cache=OrderedDict()
        self.background_key=None
        self.background_native=None
        self.static_overlays=[]
        self.intersection_centers=[]
        pygame.display.set_caption("Green Wave | Dashboard ban ngày")
        self.font = pygame.font.SysFont("Arial", 18)
        self.small = pygame.font.SysFont("Arial", 15)
        # Một nguồn tọa độ cho cả vẽ và hit-test chuột.
        specs = [
            ("start", "Chạy / Tiếp tục", 24, 70, 170),
            ("pause", "Tạm dừng", 204, 70, 130),
            ("reset", "Đặt lại", 344, 70, 110),
            ("slower", "−", 474, 70, 40), ("faster", "+", 584, 70, 40),
            ("export", "Xuất CSV", 644, 70, 140),
            ("save", "Lưu JSON", 794, 70, 120), ("load", "Tải JSON", 924, 70, 120),
            ("quit", "Thoát", 1054, 70, 122),
            ("single", "Một xe", 24, 142, 92), ("multi", "Nhiều xe", 122, 142, 102),
            ("baseline", "Baseline", 244, 142, 100), ("green", "Green Wave", 350, 142, 126),
            ("compare", "So sánh 2 tuyến", 482, 142, 158),
            ("low", "LOW", 662, 142, 74), ("medium", "MEDIUM", 742, 142, 96),
            ("high", "HIGH", 844, 142, 74),
        ]
        self.buttons = {name: pygame.Rect(x,y,w,40) for name,_,x,y,w in specs}
        self.labels = {name: label for name,label,_,_,_ in specs}

    def text(self, text, x, y, color=TEXT, small=False):
        self.queue_text(text,x,y,color,"small" if small else "font")

    def queue_text(self,text,x,y,color,kind="font",center=False,right=False):
        self.overlays.append(("text",str(text),(x,y),color,kind,(center,right),self.screen.get_clip().copy()))

    def draw_native_overlays(self,area):
        sx,sy=area.w/1200,area.h/860
        def rect_at(rect):
            if isinstance(rect,tuple):
                rx,ry,rw,rh=rect
                return pygame.Rect(round(area.x+rx*sx),round(area.y+ry*sy),
                                   max(1,round(rw*sx)),max(1,round(rh*sy)))
            return pygame.Rect(round(area.x+rect.x*sx),round(area.y+rect.y*sy),
                               max(1,round(rect.w*sx)),max(1,round(rect.h*sy)))
        for item in self.overlays:
            clip=rect_at(item[-1]).clip(area)
            self.window.set_clip(clip)
            if item[0]=="text":
                _,text,(x,y),color,kind,align,_=item
                center,right=align if isinstance(align,tuple) else (align,False)
                base={"small":15,"font":18,"title":27,"number":26}[kind]
                size=max(1,round(base*sy))
                key=(kind,size)
                if key not in self.native_fonts:
                    self.native_fonts[key]=pygame.font.SysFont("Arial",size,bold=kind in ("title","number"))
                text_key=(kind,size,text,color)
                glyph=self.text_cache.get(text_key)
                if glyph is None:
                    glyph=self.native_fonts[key].render(text,True,color)
                    self.text_cache[text_key]=glyph
                    if len(self.text_cache)>512:self.text_cache.popitem(last=False)
                else:self.text_cache.move_to_end(text_key)
                pos=(round(area.x+x*sx),round(area.y+y*sy))
                dest=glyph.get_rect(center=pos) if center else (glyph.get_rect(topright=pos) if right else pos)
                self.window.blit(glyph,dest)
            elif item[0]=="rect":
                _,color,rect,width,radius,_=item
                pygame.draw.rect(self.window,color,rect_at(rect),width,border_radius=round(radius*sy))
            else:
                _,glyph,rect,_=item
                destination=rect_at(rect)
                image_key=(id(glyph),destination.size)
                image=self.sprite_cache.get(image_key)
                if image is None:
                    image=pygame.transform.smoothscale(glyph,destination.size).convert_alpha()
                    self.sprite_cache[image_key]=image
                self.window.blit(image,destination)
        self.window.set_clip(None)

    def fit_text(self, text, x, y, width, color=MUTED):
        text = str(text)
        while text and self.small.size(text)[0] > width:
            text = text[:-2]
        self.text(text, x, y, color, True)

    def display_area(self):
        w,h=self.window.get_size()
        scale=min(w/1200,h/860)
        aw,ah=max(1,int(1200*scale)),max(1,int(860*scale))
        return pygame.Rect(max(0,(w-aw)//2),max(0,(h-ah)//2),aw,ah)

    def to_canvas(self,pos):
        area=self.display_area()
        return ((pos[0]-area.x)*1200/area.w,(pos[1]-area.y)*860/area.h)

    def to_window(self,pos):
        area=self.display_area()
        return (round(area.x+pos[0]*area.w/1200),round(area.y+pos[1]*area.h/860))

    @staticmethod
    def road_x(meters,total):
        """Phép đổi mét/pixel cố định trên toàn tuyến; không có camera zoom/pan."""
        return 96+1000*meters/total

    @staticmethod
    def vehicle_style(vehicle_id):
        """Chỉ chọn hình theo ID, không thêm thuộc tính/loại phương tiện vào engine."""
        return ("sedan","suv")[(vehicle_id-1)%2]

    @staticmethod
    def car_metrics(e):
        """Chọn kích thước và bước dồn hàng để hiển thị đủ 100% xe không ẩn bớt."""
        if e.mode=="SINGLE":
            return 26,13,28.
        if e.flow=="LOW":
            return 20,10,22.
        if e.flow=="MEDIUM":
            return 14,8,15.
        return 11,6,5.5

    def load_assets(self):
        root=Path(__file__).resolve().parents[1]/"assets"
        names=[kind+suffix for kind in ("sedan","suv","mini_bus","motorcycle") for suffix in ("","_brake")]
        names += ["signal_"+phase for phase in ("red","yellow","green")]
        for name in names:
            path=root/(name+".png")
            try:
                self.assets[name]=pygame.image.load(str(path)).convert_alpha()
            except (OSError,pygame.error) as err:
                problem=f"Asset không tải được: {path.name}: {err}"
                self.asset_errors.append(problem)
                warnings.warn(problem+"; dùng hình thay thế.",RuntimeWarning)
                image=pygame.Surface((64,32),pygame.SRCALPHA)
                pygame.draw.rect(image,(225,65,80),(4,6,56,20),border_radius=3)
                pygame.draw.rect(image,(30,41,59),(30,9,16,14))
                pygame.draw.line(image,(255,255,255),(8,10),(20,22),3)
                pygame.draw.line(image,(255,255,255),(8,22),(20,10),3)
                self.assets[name]=image

        # Cắt lề trong suốt một lần; cả phần ảnh nhìn thấy nằm trong chiều dài vật lý.
        self.vehicle_sprites={name:image.subsurface(image.get_bounding_rect()).copy()
            for name,image in self.assets.items() if not name.startswith("signal_")}

    def car(self,front,center_y,color,braking=False,width=20,height=10,vehicle_id=1,record=True):
        kind=self.vehicle_style(vehicle_id)
        glyph=self.vehicle_sprites[kind+("_brake" if braking else "")]
        box=(front-width,center_y-height/2,width,height)
        self.overlays.append(("image",glyph,box,self.screen.get_clip().copy()))
        if record:
            self.vehicle_rects[vehicle_id]=pygame.Rect(round(box[0]),round(box[1]),width,height)

    def draw_vehicles(self,e,center_y=454,record=True):
        if record:
            self.drawn_vehicle_ids=[]
            self.exiting_vehicle_ids=[]
            self.vehicle_rects={}
        s=e.settings
        total=s.positions[-1]
        car_w,car_h,min_step=self.car_metrics(e)
        sub_dt=0. if (e.paused or e.done) else max(0.,min(e.accumulator,s.dt))
        vis_time=e.time+sub_dt
        min_gap_m=s.vehicle_length+s.safe_gap
        # 1. Xe vừa qua vạch D tiếp tục chạy thoát mượt qua ngã tư D ra khỏi mép phải (chỉ hiển thị).
        exiting=[]
        for v in reversed(e.completed):
            dt_since=vis_time-v.finished
            if dt_since<0:
                continue
            exit_front=self.road_x(total+dt_since*s.design_speed,total)
            if exit_front-car_w>1178:
                break
            exiting.append((exit_front,v.id))
        exiting.reverse()
        # 2. Dồn hàng nối đuôi liên tục từ đầu đoàn về cuối: 100% xe luôn được vẽ, không biến mất khi dừng đèn đỏ.
        placed=[]
        prev_vis_front=None
        prev_braking=False
        for exit_front,vid in exiting:
            vis_front=exit_front if prev_vis_front is None else min(exit_front,prev_vis_front-min_step)
            prev_vis_front=vis_front
            prev_braking=False
            placed.append((vis_front,vid,False,True))
        prev_vis_m=None
        for v in e.active:
            if v.stopped:
                vis_m=v.x
            else:
                vis_m=v.x+v.speed*sub_dt
                if v.next_signal<4:
                    line=s.positions[v.next_signal]
                    if e.signals[v.next_signal].state(vis_time)!="GREEN":
                        vis_m=min(vis_m,line)
                if prev_vis_m is not None:
                    vis_m=min(vis_m,prev_vis_m-min_gap_m)
                vis_m=max(v.x,vis_m)
            prev_vis_m=vis_m
            raw_front=self.road_x(vis_m,total)
            vis_front=raw_front if prev_vis_front is None else min(raw_front,prev_vis_front-min_step)
            vis_braking=v.stopped or (prev_braking and raw_front-vis_front>0.5)
            prev_vis_front=vis_front
            prev_braking=vis_braking
            placed.append((vis_front,v.id,vis_braking,False))
        # Vẽ từ đuôi lên đầu đoàn để đèn phanh đỏ phía sau mọi xe đều hiện rõ kể cả khi kẹt dày mức HIGH.
        for front,v_id,braking,is_exiting in reversed(placed):
            self.car(front,center_y,None,braking,car_w,car_h,v_id,record=record)
            if record:
                self.drawn_vehicle_ids.append(v_id)
                if is_exiting:
                    self.exiting_vehicle_ids.append(v_id)

    def dynamic_rect(self,color,rect,width=0,border_radius=0):
        self.overlays.append(("rect",color,pygame.Rect(rect),width,border_radius,self.screen.get_clip().copy()))

    def _draw_corridor_bg(self,s,positions,top,height,road_top,road_h,single_mode):
        px=lambda m:self.road_x(m,positions[-1])
        s.set_clip(pygame.Rect(24,top,1152,height))
        mid=top+height/2
        half=max(1,height/2)
        for y in range(top,top+height):
            shade=round(118-18*abs(y-mid)/half)
            pygame.draw.line(s,(shade,190,72),(24,y),(1175,y))
        for x in range(40,1160,46):
            pygame.draw.line(s,(153,211,115),(x,top+10),(x+10,top+10))
            pygame.draw.line(s,(153,211,115),(x,top+height-10),(x+10,top+height-10))
        if single_mode:
            for y in (road_top-8,road_top+road_h):
                pygame.draw.rect(s,(229,231,235),(24,y,1152,8))
                pygame.draw.line(s,(156,163,175),(24,y),(1175,y))
        else:
            for y in (road_top-4,road_top+road_h):
                pygame.draw.rect(s,(229,231,235),(24,y,1152,4))
        pygame.draw.rect(s,(116,128,145),(24,road_top,1152,road_h))
        centers=[]
        for pos in positions:
            entry=round(px(pos))
            center=entry+36
            centers.append((center,road_top+road_h//2))
            if single_mode:
                pygame.draw.rect(s,(229,231,235),(center-36,top,72,road_top-top))
                pygame.draw.rect(s,(229,231,235),(center-36,road_top+road_h,72,top+height-(road_top+road_h)))
                pygame.draw.rect(s,(116,128,145),(center-28,top,56,height))
                for y in range(top+2,road_top-14,20):pygame.draw.line(s,(245,245,245),(center,y),(center,y+10),1)
                for y in range(road_top+road_h+23,top+height,20):pygame.draw.line(s,(245,245,245),(center,y),(center,y+10),1)
                pygame.draw.line(s,(255,255,255),(center-25,road_top-12),(center-3,road_top-12),2)
                pygame.draw.line(s,(255,255,255),(center+3,road_top+road_h+13),(center+25,road_top+road_h+13),2)
                for xx in range(center-24,center+24,8):
                    pygame.draw.rect(s,(241,245,249),(xx,road_top-7,4,7))
                    pygame.draw.rect(s,(241,245,249),(xx,road_top+road_h+1,4,7))
            else:
                pygame.draw.rect(s,(116,128,145),(center-22,top,44,height))
        if single_mode:
            for xx in range(30,1160,28):
                if not any(abs(xx-center)<36 for center,_ in centers):
                    pygame.draw.line(s,(248,250,252),(xx,road_top+road_h//2),(xx+14,road_top+road_h//2),2)
        for pos in positions:
            x=round(px(pos))
            if single_mode:
                pygame.draw.rect(s,(248,250,252),(x-48,326,96,24))
                pygame.draw.rect(s,BORDER,(x-48,326,96,24),1)
                pygame.draw.line(s,(255,255,255),(x,438),(x,474),2)
                for y in range(440,472,8):pygame.draw.rect(s,(223,228,233),(x+6,y,10,5))
                pygame.draw.rect(s,(248,250,252),(x-49,498,98,32))
                pygame.draw.rect(s,BORDER,(x-49,498,98,32),1)
            else:
                pygame.draw.rect(s,(248,250,252),(x-42,top+3,84,19))
                pygame.draw.rect(s,BORDER,(x-42,top+3,84,19),1)
                pygame.draw.line(s,(255,255,255),(x,road_top+2),(x,road_top+road_h-2),2)
                for y in range(road_top+4,road_top+road_h-4,8):pygame.draw.rect(s,(223,228,233),(x+6,y,8,4))
                pygame.draw.rect(s,(248,250,252),(x-46,road_top+road_h+7,92,27))
                pygame.draw.rect(s,BORDER,(x-46,road_top+road_h+7,92,27),1)
        s.set_clip(None)
        return centers

    def ensure_background(self,e,compare_mode=False):
        area=self.display_area()
        key=(tuple(e.settings.positions),area.size,compare_mode)
        if key==self.background_key:return
        self.sprite_cache.clear()
        old_screen,old_overlays=self.screen,self.overlays
        self.screen=pygame.Surface((1200,860))
        self.overlays=[]
        s=self.screen
        s.fill(BG)
        for rect in ((12,12,1176,222),(12,246,1176,320),(12,578,1176,222)):
            pygame.draw.rect(s,PANEL if rect[1]!=246 else BG,rect)
            pygame.draw.rect(s,BORDER,rect,1)
        pygame.draw.line(s,BORDER,(24,60),(1176,60))
        pygame.draw.line(s,BORDER,(24,192),(1176,192))
        if not compare_mode:
            self.intersection_centers=self._draw_corridor_bg(s,e.settings.positions,288,266,392,84,True)
            for i in range(6):
                pygame.draw.rect(s,BG,(24+i*194,625,182,76))
                pygame.draw.rect(s,BORDER,(24+i*194,625,182,76),1)
        else:
            self.intersection_centers=self._draw_corridor_bg(s,e.settings.positions,282,132,332,40,False)
            self._draw_corridor_bg(s,e.settings.positions,422,132,472,40,False)
            # Nền bảng so sánh trực tiếp ở vùng KPI.
            pygame.draw.rect(s,BG,(24,610,1152,156))
            pygame.draw.rect(s,(241,245,249),(24,610,1152,24))
            for r in range(1,7):
                y=610+24+(r-1)*22
                pygame.draw.line(s,BORDER,(24,y),(1176,y))
            for cx in (360,640,920):
                pygame.draw.line(s,BORDER,(cx,610),(cx,766))
            pygame.draw.rect(s,BORDER,(24,610,1152,156),1)
        pygame.draw.rect(s,BORDER,(12,808,1176,40),1)
        s.set_clip(None)
        self.background_native=pygame.transform.smoothscale(s,area.size).convert()
        self.static_overlays=self.overlays
        self.screen,self.overlays=old_screen,old_overlays
        self.background_key=key
        # Resize all reusable assets once when the viewport size changes.
        sx,sy=area.w/1200,area.h/860
        for glyph in self.vehicle_sprites.values():
            for cw,ch in CAR_PRESETS:
                size=(max(1,round(cw*sx)),max(1,round(ch*sy)))
                self.sprite_cache[(id(glyph),size)]=pygame.transform.smoothscale(glyph,size).convert_alpha()
        for name,glyph in self.assets.items():
            if name.startswith("signal_"):
                for sw,sh in ((66,26),(44,18)):
                    size=(max(1,round(sw*sx)),max(1,round(sh*sy)))
                    self.sprite_cache[(id(glyph),size)]=pygame.transform.smoothscale(glyph,size).convert_alpha()

    def _draw_compact_corridor(self,e,top,road_top,road_h,tag,accent,bg_tint,record=True):
        s=self.screen
        old_clip=s.get_clip()
        s.set_clip(pygame.Rect(24,top,1152,132))
        px=lambda m:self.road_x(m,e.settings.positions[-1])
        tag_w=self.small.size(tag)[0]+24
        tag_rect=pygame.Rect(round(268-tag_w/2),top+14,tag_w,22)
        self.dynamic_rect(bg_tint,tag_rect,border_radius=4)
        self.dynamic_rect(accent,tag_rect,1,border_radius=4)
        self.queue_text(tag,*tag_rect.center,accent,"small",center=True)
        for i,pos in enumerate(e.settings.positions):
            x=round(px(pos))
            light=e.signals[i]
            phase=light.state(e.time)
            self.queue_text(f"{chr(65+i)} / {pos:g}m",x,top+12,TEXT,"small",center=True)
            signal_image=self.assets["signal_"+phase.lower()]
            self.overlays.append(("signal",signal_image,pygame.Rect(x-22,top+25,44,18),s.get_clip().copy()))
            self.dynamic_rect(COLORS[phase],(x-2,road_top+2,4,road_h-4))
            remaining=light.remaining(e.time)
            self.queue_text(f"{ {'GREEN':'Xanh','YELLOW':'Vàng','RED':'Đỏ'}[phase]} • {remaining}s",x,road_top+road_h+16,COLORS[phase],"small",center=True)
            phase_length=e.settings.green if phase=="GREEN" else e.settings.yellow if phase=="YELLOW" else e.settings.red
            self.dynamic_rect((226,232,240),(x-38,road_top+road_h+27,76,3))
            self.dynamic_rect(COLORS[phase],(x-38,road_top+road_h+27,round(76*min(1,remaining/phase_length)),3))
        self.draw_vehicles(e,center_y=road_top+road_h/2,record=record)
        s.set_clip(old_clip)

    def _draw_compare_table(self,base_engine,gw_engine):
        b,g=summarize(base_engine),summarize(gw_engine)
        val=lambda x,suf="": "—" if x is None else f"{x:.2f}{suf}"
        def pct_lower(bv,gv):
            if bv is None or gv is None: return ("Chờ xe hoàn thành",MUTED)
            if bv<=0: return ("Tương đương",MUTED)
            diff=(bv-gv)/bv*100
            return (f"Giảm {diff:.1f}%",COLORS["GREEN"]) if diff>0 else (f"Tăng {-diff:.1f}%",COLORS["RED"])
        def pct_higher(bv,gv,unit=""):
            if bv is None or gv is None: return ("Chờ xe hoàn thành",MUTED)
            if bv<=0 and gv<=0: return ("—",MUTED)
            if bv<=0: return (f"+{gv:.1f}{unit}",COLORS["GREEN"])
            diff=(gv-bv)/bv*100
            return (f"Tăng {diff:.1f}%",COLORS["GREEN"]) if diff>=0 else (f"Giảm {-diff:.1f}%",COLORS["RED"])
        sms_b="—" if b["sms_ms"] is None else f"{b['sms_ms']:.2f} m/s ({b['sms_kmh']:.1f} km/h)"
        sms_g="—" if g["sms_ms"] is None else f"{g['sms_ms']:.2f} m/s ({g['sms_kmh']:.1f} km/h)"
        k_diff=b["density_veh_km"]-g["density_veh_km"]
        k_note=(f"Giảm {k_diff:.1f} xe/km",COLORS["GREEN"]) if k_diff>0.05 else ("Tương đương",MUTED) if abs(k_diff)<=0.05 else (f"Tăng {-k_diff:.1f} xe/km",COLORS["RED"])
        self.text("SO SÁNH HIỆU QUẢ THEO ĐẠI LƯỢNG ITS",24,587)
        headers=[("Đại lượng ITS (Bài 02 & 04)",36),("Baseline (Pretimed)",376),("Green Wave (TBC)",656),("Mức cải thiện",936)]
        for title,x in headers:
            self.text(title,x,614,MUTED,True)
        rows=[
            ("T_ave • Hành trình TB (s)",val(b["mean_travel_s"]," s"),val(g["mean_travel_s"]," s"),*pct_lower(b["mean_travel_s"],g["mean_travel_s"])),
            ("d • Thời gian chờ tuyến (s)",val(b["mean_wait_s"]," s"),val(g["mean_wait_s"]," s"),*pct_lower(b["mean_wait_s"],g["mean_wait_s"])),
            ("Stops • Số lần dừng TB",val(b["mean_stops"]),val(g["mean_stops"]),*pct_lower(b["mean_stops"],g["mean_stops"])),
            ("u_s • Tốc độ TB không gian (SMS)",sms_b,sms_g,*pct_higher(b["sms_kmh"],g["sms_kmh"]," km/h")),
            ("q • Thông lượng thực đo (xe/h)",f"{b['throughput_veh_h']:.1f} xe/h",f"{g['throughput_veh_h']:.1f} xe/h",*pct_higher(b["throughput_veh_h"],g["throughput_veh_h"]," xe/h")),
            ("k • Mật độ (xe/km) / Đang chờ",f"{b['density_veh_km']:.1f} xe/km ({b['waiting']} dừng)",f"{g['density_veh_km']:.1f} xe/km ({g['waiting']} dừng)",*k_note),
        ]
        for idx,(label,b_str,g_str,d_str,d_col) in enumerate(rows):
            y=637+idx*22
            self.text(label,36,y,TEXT,True)
            self.text(b_str,376,y,COLORS["RED"] if idx in (1,2,5) and b["waiting"] else TEXT,True)
            self.text(g_str,656,y,COLORS["GREEN"],True)
            self.text(d_str,936,y,d_col,True)
        self.fit_text(
            f"BW/BE: Baseline {b['bandwidth_s']:g}s ({b['bandwidth_efficiency_pct']:.1f}%) vs GW {g['bandwidth_s']:g}s ({g['bandwidth_efficiency_pct']:.1f}%)  •  "
            f"N_hoàn thành: {b['completed']} vs {g['completed']}  •  "
            f"Queue A/B/C/D: {b['queue_A']}/{b['queue_B']}/{b['queue_C']}/{b['queue_D']} vs {g['queue_A']}/{g['queue_B']}/{g['queue_C']}/{g['queue_D']}",
            24,774,1152,MUTED)

    # [VD-12] VẼ KHUNG HÌNH. Input: engine/playback; Output: giao diện, không sửa engine.
    def draw(self, e, playback, message="", compare_engine=None):
        if self.window.get_width() <= 0 or self.window.get_height() <= 0:
            return
        compare_mode = compare_engine is not None
        s = self.screen
        self.ensure_background(e, compare_mode)
        self.overlays=list(self.static_overlays)
        self.queue_text("GREEN WAVE",24,22,COLORS["GREEN"],"title")
        self.text("ATMS / AATC • ĐIỀU KHIỂN ĐÈN LIÊN HOÀN (TBC) • 1 LÀN • 4 GIAO LỘ",245,31,MUTED,True)
        status = "Đã kết thúc" if e.done else "Tạm dừng" if e.paused else "Đang chạy"
        status_color = MUTED if e.done else COLORS["YELLOW"] if e.paused else COLORS["GREEN"]
        status_line = f"{status}  •  {e.time:.2f} / {e.settings.duration:g} s"
        self.queue_text(status_line,1176,19,status_color,"small",right=True)
        self.dynamic_rect((226,232,240),(956,43,220,6),border_radius=3)
        self.dynamic_rect((22,163,74),(956,43,round(220*min(1,e.time/e.settings.duration)),6),border_radius=3)
        flow_buttons = {"low", "medium", "high"}
        selected = {e.mode.lower(), "compare" if compare_mode else ("green" if e.scenario == "GREEN_WAVE" else "baseline")}
        if e.mode == "MULTI":
            selected.add(e.flow.lower())
        mouse = self.to_canvas(pygame.mouse.get_pos())
        for name, rect in self.buttons.items():
            active = name in selected
            hovered = rect.collidepoint(mouse)
            muted_flow = name in flow_buttons and e.mode == "SINGLE"
            if name == "start":
                if e.done:
                    fill, text_color = (226,232,240), MUTED
                elif not e.paused:
                    fill, text_color = (220,252,231), COLORS["GREEN"]
                else:
                    fill, text_color = ((22,101,52) if hovered else (21,128,61)), (255,255,255)
            elif name == "pause":
                if not e.paused and not e.done:
                    fill, text_color = ((254,243,199) if hovered else (255,251,235)), COLORS["YELLOW"]
                else:
                    fill, text_color = ((226,232,240) if hovered else BG), MUTED if e.paused else TEXT
            elif name == "quit":
                fill, text_color = ((254,226,226) if hovered else (254,242,242)), COLORS["RED"]
            elif muted_flow:
                stored = name == e.flow.lower()
                fill = (226,232,240) if hovered else ((241,245,249) if stored else PANEL)
                text_color = MUTED
            elif active:
                fill, text_color = ((22,101,52) if hovered else (21,128,61)), (255,255,255)
            else:
                fill, text_color = ((226,232,240) if hovered else BG), TEXT
            self.dynamic_rect(fill,rect,border_radius=4)
            self.dynamic_rect(COLORS["GREEN"] if active else BORDER,rect,1,border_radius=4)
            self.queue_text(self.labels[name],*rect.center,text_color,center=True)
        self.text(f"{playback}×",532,80,TEXT)
        for label,x in (("CHẾ ĐỘ",24),("CHIẾN LƯỢC ĐIỀU KHIỂN (AATC)",244),("LƯU LƯỢNG q_in (NHIỀU XE)",662)):
            self.text(label,x,120,MUTED,True)
        a_meta = summarize(e)
        v_kmh = e.settings.design_speed * 3.6
        param_line = (
            f"V={e.settings.design_speed:g} m/s ({v_kmh:g} km/h)  •  "
            f"L={a_meta['segment_distances_m']} m (tổng {e.settings.positions[-1]:g} m)  •  "
            f"C={e.settings.cycle:g}s (G/Y/R: {e.settings.green:g}/{e.settings.yellow:g}/{e.settings.red:g}s)"
        )
        if a_meta["input_flow_veh_h"] is not None:
            param_line += f"  •  q_in={a_meta['input_flow_veh_h']} xe/h (h={a_meta['headway_s']:g} s/xe)"
        self.fit_text(param_line,24,201,1152,MUTED)
        if not compare_mode:
            self.text("TUYẾN A → D",24,261,TEXT)
            offset_str=a_meta["offsets_s"]
            bw_str=f"BW={a_meta['bandwidth_s']:g}s (BE={a_meta['bandwidth_efficiency_pct']:.1f}%)"
            plan_tag=(f"Green Wave (TBC) • Offset {offset_str} s • {bw_str}" if e.scenario=="GREEN_WAVE"
                      else f"Baseline (Pretimed) • Offset {offset_str} s • {bw_str}")
            plan_color=COLORS["GREEN"] if e.scenario=="GREEN_WAVE" else COLORS["YELLOW"]
            plan_bg=(240,253,244) if e.scenario=="GREEN_WAVE" else (255,251,235)
            plan_w=self.small.size(plan_tag)[0]+36
            plan_rect=pygame.Rect(156,258,plan_w,23)
            self.dynamic_rect(plan_bg,plan_rect,border_radius=4)
            self.dynamic_rect(plan_color,plan_rect,1,border_radius=4)
            self.queue_text(plan_tag,*plan_rect.center,plan_color,"small",center=True)
            old_clip=s.get_clip()
            s.set_clip(pygame.Rect(24,288,1152,266))
            px = lambda m: self.road_x(m,e.settings.positions[-1])
            for i,pos in enumerate(e.settings.positions):
                x=round(px(pos))
                light=e.signals[i]
                phase=light.state(e.time)
                self.text(f"{chr(65+i)} / {pos:g} m",x-41,330,TEXT,True)
                signal_image=self.assets["signal_"+phase.lower()]
                self.overlays.append(("signal",signal_image,pygame.Rect(x-33,353,66,26),s.get_clip().copy()))
                self.dynamic_rect(COLORS[phase],(x-2,438,4,36))
                remaining=light.remaining(e.time)
                self.text(f"{ {'GREEN':'Xanh','YELLOW':'Vàng','RED':'Đỏ'}[phase]} • {remaining} s",x-40,501,COLORS[phase],True)
                phase_length = e.settings.green if phase=="GREEN" else e.settings.yellow if phase=="YELLOW" else e.settings.red
                self.dynamic_rect((226,232,240),(x-40,522,80,3))
                self.dynamic_rect(COLORS[phase],(x-40,522,round(80*min(1,remaining/phase_length)),3))
            self.draw_vehicles(e,center_y=454,record=True)
            s.set_clip(old_clip)
            a = a_meta
            val = lambda x: "—" if x is None else f"{x:.2f}"
            self.text("KẾT QUẢ MÔ PHỎNG (ĐẠI LƯỢNG ITS)",24,592)
            cards = [("T_ave • Hành trình (s)",val(a['mean_travel_s'])),
                     ("d • Chờ tuyến (s)",val(a['mean_wait_s'])),
                     ("Stops • Lần dừng TB",val(a['mean_stops'])),
                     ("u_s • SMS (km/h)",val(a['sms_kmh'])),
                     ("q • Thông lượng (xe/h)",f"{a['throughput_veh_h']:.1f}"),
                     ("k • Mật độ (xe/km)",f"{a['density_veh_km']:.1f}")]
            for i,(label,value) in enumerate(cards):
                x=24+i*194
                self.text(label,x+12,634,MUTED,True)
                self.queue_text(value,x+12,657,[(21,128,61),(180,110,5),(220,38,38),(21,128,61),(17,24,39),(17,24,39)][i],"number")
            nonstop_txt = "—" if a["nonstop_rate_pct"] is None else f"{a['nonstop_rate_pct']:.1f}%"
            bc_txt = f"  •  BC={a['bandwidth_capacity_veh_h']:.0f} xe/h" if a["bandwidth_capacity_veh_h"] is not None else ""
            self.fit_text(
                f"N_chạy/chờ: {a['moving']}/{a['waiting']}  •  N_hoàn thành: {a['completed']}/{a['generated']} (chờ vào làn: {a['source_backlog']})  •  "
                f"Không dừng: {nonstop_txt}  •  Queue A/B/C/D: {a['queue_A']}/{a['queue_B']}/{a['queue_C']}/{a['queue_D']}{bc_txt}",
                24,716,1152,MUTED)
            if e.mode=="SINGLE" and (e.active or e.completed):
                v=(e.active+e.completed)[0]
                self.text("Hành trình A → D:",24,752,TEXT,True)
                for i,name in enumerate("ABCD"):
                    pill=pygame.Rect(154+i*226,749,204,24)
                    ev=v.events.get(i)
                    if ev is None:
                        pill_text,p_bg,p_fg=f"{name}: Chưa tới",PANEL,MUTED
                    elif ev["passed"] is None:
                        st={"RED":"Đỏ","YELLOW":"Vàng"}.get(ev["arrival_state"],ev["arrival_state"])
                        pill_text,p_bg,p_fg=f"{name}: Đang dừng ({st})",(254,242,242),COLORS["RED"]
                    elif ev["arrival_state"]=="GREEN":
                        pill_text,p_bg,p_fg=f"{name}: Qua xanh • {ev['passed']:g}s",(240,253,244),COLORS["GREEN"]
                    else:
                        pill_text,p_bg,p_fg=f"{name}: Dừng → {ev['passed']:g}s",(255,251,235),COLORS["YELLOW"]
                    self.dynamic_rect(p_bg,pill,border_radius=4)
                    self.dynamic_rect(p_fg if ev is not None else BORDER,pill,1,border_radius=4)
                    self.queue_text(pill_text,*pill.center,p_fg,"small",center=True)
                    if i<3:
                        self.queue_text("→",pill.right+11,pill.centery,MUTED,"small",center=True)
                self.queue_text(f"v = {v.speed:.1f} m/s",1176,752,TEXT,"small",right=True)
        else:
            self.text("SO SÁNH: BASELINE (TRÊN) vs GREEN WAVE (DƯỚI)",24,256,TEXT)
            base_off="/".join(f"{sig.offset:g}" for sig in e.signals)
            gw_off="/".join(f"{sig.offset:g}" for sig in compare_engine.signals)
            self._draw_compact_corridor(e,282,332,40,f"BASELINE • Offset {base_off}s",COLORS["RED"],(254,242,242),record=True)
            self._draw_compact_corridor(compare_engine,422,472,40,f"GREEN WAVE • Offset {gw_off}s",COLORS["GREEN"],(240,253,244),record=False)
            self._draw_compare_table(e,compare_engine)
        if self.asset_errors:
            message=f"LỖI ASSET: {len(self.asset_errors)} ảnh thiếu/hỏng; đang dùng hình thay thế. Chi tiết ở terminal."
        elif not compare_mode and e.mode=="SINGLE" and e.completed and not e.done and message in ("","Đang chạy mô phỏng."):
            v=e.completed[0]
            message=f"Xe tham chiếu hoàn thành A → D: {v.finished-v.entered:.1f} s ({v.stops} lần dừng)."
        self.fit_text(message or "Sẵn sàng.",24,818,1152,COLORS["GREEN"])
        area=self.display_area()
        self.window.fill(BG)
        self.window.blit(self.background_native,area)
        self.draw_native_overlays(area)
        pygame.display.flip()
