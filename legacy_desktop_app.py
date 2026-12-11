"""CAMERA CLUB — pastel card-based desktop prototype.
Run: python app.py
Optional: python -m pip install Pillow
"""
from pathlib import Path
from datetime import datetime
import json
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog

ROOT = Path(__file__).resolve().parent
ART = ROOT / "콘셉트 게임시트.png"
DATA_FILE = ROOT / "camera_club_data.json"

BG = "#F7F5EF"
WHITE = "#FFFFFF"
INK = "#30343B"
MUTED = "#85838B"
LAV = "#9694F5"
LAV_SOFT = "#F0EFFF"
PEACH = "#FFC98B"
MINT = "#D5E8E6"
LINE = "#E9E5E0"
PALE = "#F8F2EE"

ZONES = [
    ("CAMERA PLAZA", "메인 광장 · 친구와 인사하고 이야기해요", "🏠", "world"),
    ("CAMERA STREET", "브랜드 거리 · 카메라 컬렉션을 구경해요", "📷", "camera"),
    ("PHOTO STUDIO", "포토 스튜디오 · 포즈와 배경을 골라요", "⭐", "studio"),
    ("PHOTO GALLERY", "사진 갤러리 · 오늘의 순간을 모아요", "🖼", "gallery"),
    ("PHOTO PARK", "포토 파크 · 숨겨진 촬영 장소를 찾아요", "🌳", "park"),
]
CAMERAS = ["CANON EOS R", "NIKON Z", "SONY α", "FUJIFILM X", "LEICA M", "OM SYSTEM"]
MISSIONS_DEFAULT = {"첫 촬영": False, "카메라 거리 둘러보기": False, "포토 파크 발견": False}

# Image files are optional. Put these beside app.py to enrich the cards.
ASSET_NAMES = {
    "character": ["character.png", "캐릭터.png"],
    "world": ["world.png", "월드.png"],
    "camera": ["camera.png", "카메라.png"],
    "studio": ["studio.png", "스튜디오.png"],
    "gallery": ["gallery.png", "갤러리.png"],
    "park": ["park.png", "파크.png"],
}


class CameraClub:
    def __init__(self, root):
        self.root = root
        root.title("CAMERA CLUB — MY CAMERA, MY WORLD")
        root.geometry("1180x850")
        root.minsize(900, 680)
        root.configure(bg=BG)

        self.nickname = "Mina"
        self.camera = CAMERAS[0]
        self.zone = ZONES[0][0]
        self.points = 0
        self.photos = []
        self.missions = MISSIONS_DEFAULT.copy()
        self.page = "HOME"
        self.art_image = None
        self.asset_images = {}
        self._load_data()
        self._load_images()

        self.style = ttk.Style()
        self.style.theme_use("clam")
        self.style.configure("Club.TButton", font=("Segoe UI", 10, "bold"),
                             padding=(13, 9), background=LAV, foreground="white",
                             borderwidth=0)
        self.style.map("Club.TButton", background=[("active", "#7F7DE8")])
        self.style.configure("Soft.TButton", font=("Segoe UI", 10),
                             padding=(11, 8), background=WHITE, foreground=INK)
        self.style.configure("TCombobox", padding=6)

        self.shell = tk.Frame(root, bg=BG)
        self.shell.pack(fill="both", expand=True)
        self.render()

    def _load_data(self):
        if not DATA_FILE.exists():
            return
        try:
            data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
            self.nickname = str(data.get("nickname", self.nickname))[:16] or "Mina"
            self.camera = data.get("camera", self.camera)
            if self.camera not in CAMERAS:
                self.camera = CAMERAS[0]
            self.zone = data.get("zone", self.zone)
            self.points = int(data.get("points", 0))
            self.photos = data.get("photos", [])[:100]
            saved_missions = data.get("missions", {})
            self.missions = {k: bool(saved_missions.get(k, False)) for k in MISSIONS_DEFAULT}
        except (OSError, ValueError, TypeError):
            pass

    def save_data(self):
        data = {
            "nickname": self.nickname, "camera": self.camera, "zone": self.zone,
            "points": self.points, "photos": self.photos, "missions": self.missions,
        }
        try:
            DATA_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        except OSError as exc:
            messagebox.showwarning("저장 안내", f"데이터를 저장하지 못했어요.\n{exc}")

    def _load_images(self):
        try:
            from PIL import Image, ImageTk
            if ART.exists():
                im = Image.open(ART)
                im.thumbnail((1100, 470), Image.Resampling.LANCZOS)
                self.art_image = ImageTk.PhotoImage(im)
            for key, names in ASSET_NAMES.items():
                path = next((ROOT / name for name in names if (ROOT / name).exists()), None)
                if path:
                    im = Image.open(path)
                    im.thumbnail((205, 118), Image.Resampling.LANCZOS)
                    self.asset_images[key] = ImageTk.PhotoImage(im)
        except ImportError:
            if ART.exists():
                try:
                    raw = tk.PhotoImage(file=str(ART))
                    factor = max(1, (raw.width() + 1099) // 1100, (raw.height() + 469) // 470)
                    self.art_image = raw.subsample(factor, factor)
                except tk.TclError:
                    pass
        except Exception:
            # An optional decorative image should never prevent the app from opening.
            self.art_image = None

    def clear(self):
        for child in self.shell.winfo_children():
            child.destroy()

    def header(self):
        bar = tk.Frame(self.shell, bg=BG)
        bar.pack(fill="x", padx=28, pady=(18, 12))
        brand = tk.Frame(bar, bg=BG)
        brand.pack(side="left")
        tk.Label(brand, text="📷  CAMERA CLUB", bg=BG, fg=INK,
                 font=("Segoe UI", 20, "bold")).pack(anchor="w")
        tk.Label(brand, text="MY CAMERA, MY WORLD", bg=BG, fg=MUTED,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=43)
        tk.Label(bar, text=f"✦ {self.points} pts    ·    {self.nickname}  ◉",
                 bg=BG, fg=INK, font=("Segoe UI", 10, "bold")).pack(side="right", padx=8)

    def nav(self):
        nav = tk.Frame(self.shell, bg=WHITE, highlightbackground=LINE, highlightthickness=1)
        nav.pack(fill="x", padx=28)
        for label in ("HOME", "CHARACTER", "WORLD", "CAMERA", "GALLERY", "MISSIONS"):
            active = self.page == label
            tk.Button(
                nav, text=label, bg=LAV_SOFT if active else WHITE,
                fg=LAV if active else MUTED, activebackground=LAV_SOFT,
                activeforeground=LAV, relief="flat", bd=0, padx=15, pady=12,
                font=("Segoe UI", 9, "bold"),
                command=lambda p=label: self.go(p)
            ).pack(side="left", padx=3, pady=3)

    def render(self):
        self.clear()
        self.header()
        self.nav()
        # Scrollable content keeps all sections usable on smaller desktop windows.
        outer = tk.Frame(self.shell, bg=BG)
        outer.pack(fill="both", expand=True, padx=28, pady=18)
        canvas = tk.Canvas(outer, bg=BG, highlightthickness=0)
        scrollbar = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
        content = tk.Frame(canvas, bg=BG)
        content.bind("<Configure>", lambda _e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=content, anchor="nw", width=1080)
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(int(-1 * (e.delta / 120)), "units"))

        pages = {
            "HOME": self.home, "CHARACTER": self.character, "WORLD": self.world,
            "CAMERA": self.camera_page, "GALLERY": self.gallery, "MISSIONS": self.mission_page
        }
        pages.get(self.page, self.home)(content)

    def go(self, page):
        self.page = page
        self.render()

    def section_title(self, parent, title, subtitle=""):
        tk.Label(parent, text=title, bg=BG, fg=INK,
                 font=("Segoe UI", 21, "bold")).pack(anchor="w")
        if subtitle:
            tk.Label(parent, text=subtitle, bg=BG, fg=MUTED,
                     font=("Segoe UI", 10)).pack(anchor="w", pady=(3, 13))

    def card(self, parent, title, desc, action, button="자세히 보기", image=None, width=220):
        box = tk.Frame(parent, bg=WHITE, highlightbackground=LINE, highlightthickness=1)
        box.configure(width=width)
        box.pack_propagate(False)
        if image:
            tk.Label(box, image=image, bg=WHITE).pack(fill="x", padx=8, pady=(8, 3))
        else:
            visual = tk.Frame(box, bg=PALE, height=118)
            visual.pack(fill="x", padx=8, pady=(8, 3))
            visual.pack_propagate(False)
            tk.Label(visual, text=self._icon_for(title), bg=PALE, fg=LAV,
                     font=("Segoe UI Emoji", 42)).pack(expand=True)
        tk.Label(box, text=title, bg=WHITE, fg=INK,
                 font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(8, 3))
        tk.Label(box, text=desc, bg=WHITE, fg=MUTED, justify="left",
                 wraplength=width - 28, font=("Segoe UI", 9)).pack(anchor="w", padx=14, pady=(0, 9))
        ttk.Button(box, text=button, command=action, style="Club.TButton").pack(
            anchor="w", padx=14, pady=(0, 12))
        return box

    @staticmethod
    def _icon_for(title):
        title = title.upper()
        if "CHARACTER" in title: return "👧🏻"
        if "WORLD" in title or "PLAZA" in title: return "🏡"
        if "CAMERA" in title or "STREET" in title: return "📷"
        if "STUDIO" in title: return "⭐"
        if "GALLERY" in title: return "🖼"
        if "PARK" in title: return "🌳"
        return "✨"

    def home(self, parent):
        hero = tk.Frame(parent, bg="#EEE8F5", height=300,
                        highlightbackground=LINE, highlightthickness=1)
        hero.pack(fill="x", pady=(0, 18))
        hero.pack_propagate(False)
        if self.art_image:
            tk.Label(hero, image=self.art_image, bg="#EEE8F5").pack(fill="both", expand=True)
        else:
            tk.Label(hero, text="📷  CAMERA CLUB\nMY CAMERA, MY WORLD\n\nA small world connected by cameras!",
                     bg="#EEE8F5", fg=INK, font=("Segoe UI", 23, "bold"),
                     justify="center").pack(fill="both", expand=True)

        self.section_title(parent, "오늘은 어떤 순간을 담아볼까요?",
                           "캐릭터와 월드를 카드로 발견하고, 나만의 카메라로 추억을 남겨보세요.")
        row = tk.Frame(parent, bg=BG)
        row.pack(fill="x")
        cards = [
            ("CHARACTER", "나만의 치비 캐릭터를 꾸며요", "CHARACTER", "꾸미기", "character"),
            ("WORLD", "파스텔 미니어처 마을을 탐험해요", "WORLD", "월드 보기", "world"),
            ("CAMERA", f"현재 장착 · {self.camera}", "CAMERA", "컬렉션 보기", "camera"),
            ("PHOTO STUDIO", "포즈와 배경을 정하고 촬영해요", "WORLD", "촬영하기", "studio"),
            ("GALLERY", f"내 사진 {len(self.photos)}장 · 추억을 모아요", "GALLERY", "갤러리 보기", "gallery"),
        ]
        for i, (title, desc, target, btn, asset) in enumerate(cards):
            image = self.asset_images.get(asset)
            c = self.card(row, title, desc, lambda p=target: self.go(p), btn, image=image, width=205)
            c.grid(row=i // 3, column=i % 3, sticky="nsew", padx=(0, 12), pady=(0, 12))
        for j in range(3):
            row.grid_columnconfigure(j, weight=1, uniform="homecards")
        self.mini_mission(parent)

    def mini_mission(self, parent):
        done = sum(self.missions.values())
        panel = tk.Frame(parent, bg=WHITE, padx=18, pady=14, highlightbackground=LINE, highlightthickness=1)
        panel.pack(fill="x", pady=(8, 4))
        tk.Label(panel, text=f"✦ TODAY'S QUEST     {done}/{len(self.missions)} 완료",
                 bg=WHITE, fg=LAV, font=("Segoe UI", 10, "bold")).pack(anchor="w")
        tk.Label(panel, text="Little moments, big memories",
                 bg=WHITE, fg=INK, font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=4)
        ttk.Button(panel, text="미션 확인", command=lambda: self.go("MISSIONS"),
                   style="Soft.TButton").pack(anchor="w", pady=(5, 0))

    def character(self, parent):
        self.section_title(parent, "MY CHARACTER", "나만의 작은 사진가를 꾸며보세요.")
        pane = tk.Frame(parent, bg=WHITE, padx=24, pady=22,
                        highlightbackground=LINE, highlightthickness=1)
        pane.pack(fill="x", pady=8)
        image = self.asset_images.get("character")
        if image:
            tk.Label(pane, image=image, bg=WHITE).pack(side="left", padx=(0, 25))
        else:
            tk.Label(pane, text="👧🏻\n📷", bg="#F4EAF0", fg=INK,
                     font=("Segoe UI Emoji", 62), width=8, height=4).pack(side="left", padx=(0, 25))
        info = tk.Frame(pane, bg=WHITE)
        info.pack(side="left", fill="both", expand=True)
        tk.Label(info, text=self.nickname, bg=WHITE, fg=INK,
                 font=("Segoe UI", 22, "bold")).pack(anchor="w")
        tk.Label(info, text="카메라를 사랑하는 작은 탐험가\n오늘도 새로운 장면을 찾아 떠나요!",
                 bg=WHITE, fg=MUTED, justify="left", font=("Segoe UI", 11)).pack(anchor="w", pady=8)
        ttk.Button(info, text="닉네임 바꾸기", command=self.rename,
                   style="Club.TButton").pack(anchor="w", pady=7)
        tk.Label(info, text="표정 선택", bg=WHITE, fg=INK,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(12, 6))
        face_row = tk.Frame(info, bg=WHITE)
        face_row.pack(anchor="w")
        for face in ("😊 HAPPY", "😮 SURPRISED", "😉 WINK", "🥰 SELFIE"):
            ttk.Button(face_row, text=face,
                       command=lambda f=face: messagebox.showinfo("포즈 선택", f"{f} 포즈를 선택했어요!"),
                       style="Soft.TButton").pack(side="left", padx=(0, 6))

    def rename(self):
        name = simpledialog.askstring("프로필", "새 닉네임을 입력하세요",
                                      initialvalue=self.nickname, parent=self.root)
        if name and name.strip():
            self.nickname = name.strip()[:16]
            self.save_data()
            self.render()

    def world(self, parent):
        self.section_title(parent, "WORLD DISCOVERY", "다섯 개의 테마 공간을 카드로 선택해 입장하세요.")
        grid = tk.Frame(parent, bg=BG)
        grid.pack(fill="x")
        for i, (title, desc, icon, asset_key) in enumerate(ZONES):
            box = tk.Frame(grid, bg=WHITE, highlightbackground=LINE, highlightthickness=1)
            box.grid(row=i // 2, column=i % 2, sticky="nsew", padx=(0, 12), pady=8)
            visual = tk.Frame(box, bg="#E9F2ED", height=125)
            visual.pack(fill="x", padx=8, pady=8)
            visual.pack_propagate(False)
            image = self.asset_images.get(asset_key)
            if image:
                tk.Label(visual, image=image, bg="#E9F2ED").pack(fill="both", expand=True)
            else:
                tk.Label(visual, text=icon, bg="#E9F2ED", fg=LAV,
                         font=("Segoe UI Emoji", 48)).pack(expand=True)
            tk.Label(box, text=title, bg=WHITE, fg=INK,
                     font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(2, 4))
            tk.Label(box, text=desc, bg=WHITE, fg=MUTED,
                     font=("Segoe UI", 9), wraplength=400, justify="left").pack(anchor="w", padx=14)
            ttk.Button(box, text="이 구역 입장", command=lambda z=title: self.enter_zone(z),
                       style="Club.TButton").pack(anchor="w", padx=14, pady=12)
        for col in range(2):
            grid.grid_columnconfigure(col, weight=1, uniform="worldcards")
        tk.Label(parent, text=f"현재 위치  ·  {self.zone}", bg=BG, fg=LAV,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=12)

    def enter_zone(self, zone):
        self.zone = zone
        if zone == "CAMERA STREET":
            self.complete("카메라 거리 둘러보기")
        if zone == "PHOTO PARK":
            self.complete("포토 파크 발견")
        self.save_data()
        self.render()
        messagebox.showinfo(zone, f"{zone}에 도착했어요!\n\n현재 버전은 파이썬 로컬 UI 프로토타입입니다.\n실제 3D 이동과 멀티플레이는 아직 포함되어 있지 않습니다.")

    def camera_page(self, parent):
        self.section_title(parent, "CAMERA COLLECTION", f"장착 중인 카메라  ·  {self.camera}")
        grid = tk.Frame(parent, bg=BG)
        grid.pack(fill="x")
        for i, name in enumerate(CAMERAS):
            box = tk.Frame(grid, bg=WHITE, padx=14, pady=14,
                           highlightbackground=LINE, highlightthickness=1)
            box.grid(row=i // 3, column=i % 3, sticky="nsew", padx=(0, 12), pady=8)
            tk.Label(box, text="📷", bg="#F4F0EA", fg=INK,
                     font=("Segoe UI Emoji", 34), width=7, pady=10).pack(fill="x")
            tk.Label(box, text=name, bg=WHITE, fg=INK,
                     font=("Segoe UI", 11, "bold")).pack(pady=7)
            ttk.Button(box, text="장착 중" if name == self.camera else "장착",
                       command=lambda n=name: self.equip(n),
                       style="Club.TButton").pack(pady=4)
        for col in range(3):
            grid.grid_columnconfigure(col, weight=1, uniform="cameras")

    def equip(self, name):
        self.camera = name
        self.save_data()
        self.render()

    def take_photo(self):
        stamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        self.photos.insert(0, {
            "stamp": stamp, "zone": self.zone, "camera": self.camera
        })
        self.photos = self.photos[:100]
        self.complete("첫 촬영")
        self.save_data()
        messagebox.showinfo("찰칵!", f"촬영 기록을 갤러리에 저장했어요.\n{self.zone} · {self.camera}")
        self.render()

    def gallery(self, parent):
        self.section_title(parent, "PHOTO GALLERY", "내가 담은 작은 세계의 순간들")
        ttk.Button(parent, text="📷  지금 촬영 기록 남기기",
                   command=self.take_photo, style="Club.TButton").pack(anchor="w", pady=(0, 12))
        if not self.photos:
            tk.Label(parent, text="아직 사진이 없어요. 첫 촬영 기록을 남겨보세요!",
                     bg=WHITE, fg=MUTED, padx=30, pady=40,
                     font=("Segoe UI", 12)).pack(fill="x")
        for photo in self.photos:
            stamp = photo.get("stamp", "")
            zone = photo.get("zone", "")
            camera = photo.get("camera", "")
            card = tk.Frame(parent, bg=WHITE, padx=16, pady=12,
                            highlightbackground=LINE, highlightthickness=1)
            card.pack(fill="x", pady=5)
            tk.Label(card, text="📸", bg="#F2EEFF", font=("Segoe UI Emoji", 25),
                     width=4, height=2).pack(side="left", padx=(0, 14))
            tk.Label(card, text=f"{zone}\n{stamp}  ·  {camera}", bg=WHITE,
                     fg=INK, justify="left", font=("Segoe UI", 10, "bold")).pack(side="left")
            tk.Button(card, text="♡ 좋아요", command=lambda: messagebox.showinfo(
                "Gallery", "좋아요를 남겼어요!"), bg=WHITE, fg=LAV, relief="flat").pack(side="right")

    def complete(self, mission):
        if mission in self.missions and not self.missions[mission]:
            self.missions[mission] = True
            self.points += 20
            self.save_data()

    def mission_page(self, parent):
        self.section_title(parent, "DAILY MISSIONS", "경쟁 없이 탐험하고, 추억을 남기며 보상을 모아요.")
        actions = [
            ("첫 촬영", self.take_photo, "어느 구역에서든 촬영 기록을 남겨요"),
            ("카메라 거리 둘러보기", lambda: self.enter_zone("CAMERA STREET"), "브랜드 전시 거리를 방문해요"),
            ("포토 파크 발견", lambda: self.enter_zone("PHOTO PARK"), "야외 포토 파크를 찾아가요"),
        ]
        for title, action, desc in actions:
            done = self.missions[title]
            box = tk.Frame(parent, bg=WHITE, padx=18, pady=15,
                           highlightbackground=LINE, highlightthickness=1)
            box.pack(fill="x", pady=6)
            tk.Label(box, text=("✓  " if done else "○  ") + title,
                     bg=WHITE, fg=LAV if done else INK,
                     font=("Segoe UI", 12, "bold")).pack(side="left")
            tk.Label(box, text=desc + "   ·   +20 pts", bg=WHITE,
                     fg=MUTED, font=("Segoe UI", 9)).pack(side="left", padx=20)
            if not done:
                ttk.Button(box, text="시작", command=action,
                           style="Club.TButton").pack(side="right")
        tk.Label(parent, text=f"누적 포인트  ✦ {self.points}",
                 bg=BG, fg=INK, font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=16)

    def on_close(self):
        self.save_data()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = CameraClub(root)
    root.protocol("WM_DELETE_WINDOW", app.on_close)
    root.mainloop()
