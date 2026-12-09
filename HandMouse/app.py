"""Hand gesture mouse controller. Starts in preview mode; enable control explicitly."""
import threading
import tkinter as tk
from tkinter import ttk
import subprocess
    from pygrabber.dshow_graph import FilterGraph

try:
    import cv2
    import mediapipe as mp
    import pyautogui
except ImportError as exc:
    raise SystemExit(f"Dependency missing: {exc}. Run: python -m pip install -r requirements.txt")

pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.02


class HandMouse:
    def __init__(self, root):
        self.root = root
        root.title("Hand Mouse · کنترل با دست")
        root.geometry("760x620")
        self.enabled = tk.BooleanVar(value=False)
        self.camera_index = tk.IntVar(value=0)
        self.running = True
        self.last_click = 0.0
        self.status = tk.StringVar(value="در حال اتصال به وبکم…")
        ttk.Label(root, text="کنترل اشاره‌گر با دست", font=("Segoe UI", 18, "bold")).pack(pady=(14, 4))
        ttk.Label(root, text="نوک انگشت اشاره را حرکت دهید؛ برای کلیک، شست و اشاره را به هم نزدیک کنید.").pack(pady=4)
        camera_row = ttk.Frame(root)
        camera_row.pack(pady=4)
        ttk.Label(camera_row, text="دوربین:").pack(side="left", padx=5)
        ttk.Label(camera_row, text="Microsoft Camera Front").pack(side="left", padx=7)
        self.video = ttk.Label(root, text="در انتظار تصویر وبکم", anchor="center")
        self.video.pack(fill="both", expand=True, padx=16, pady=10)
        ttk.Label(root, textvariable=self.status).pack(pady=4)
        ttk.Checkbutton(root, text="فعال‌کردن کنترل واقعی ماوس", variable=self.enabled).pack(pady=5)
        ttk.Label(root, text="حالت شروع فقط پیش‌نمایش است. برای توقف اضطراری، نشانگر را به گوشهٔ بالا-چپ ببرید یا پنجره را ببندید.", wraplength=700).pack(pady=(2, 12))
        self.thread = threading.Thread(target=self.capture, daemon=True)
        self.thread.start()
        root.protocol("WM_DELETE_WINDOW", self.close)

    def capture(self):
        cap = self.open_front_camera()
        if not cap.isOpened():
            self.root.after(0, lambda: self.status.set("Microsoft Camera Front پیدا نشد یا توسط برنامهٔ دیگری استفاده می‌شود."))
            return
        hands = mp.solutions.hands.Hands(max_num_hands=1, min_detection_confidence=0.65, min_tracking_confidence=0.6)
        while self.running:
            ok, frame = cap.read()
            if not ok:
                continue
            frame = cv2.flip(frame, 1)
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            result = hands.process(rgb)
            h, w = frame.shape[:2]
            if result.multi_hand_landmarks:
                hand = result.multi_hand_landmarks[0]
                mp.solutions.drawing_utils.draw_landmarks(frame, hand, mp.solutions.hands.HAND_CONNECTIONS)
                index, thumb = hand.landmark[8], hand.landmark[4]
                x, y = int(index.x * w), int(index.y * h)
                cv2.circle(frame, (x, y), 9, (0, 255, 255), -1)
                if self.enabled.get():
                    sw, sh = pyautogui.size()
                    pyautogui.moveTo(max(0, min(sw-1, int(index.x*sw))), max(0, min(sh-1, int(index.y*sh))), duration=0)
                    close = ((index.x-thumb.x)**2 + (index.y-thumb.y)**2) ** 0.5 < 0.045
                    now = __import__('time').monotonic()
                    if close and now-self.last_click > 0.7:
                        pyautogui.click()
                        self.last_click = now
                self.root.after(0, lambda: self.status.set("دست شناسایی شد · کنترل روشن" if self.enabled.get() else "دست شناسایی شد · پیش‌نمایش"))
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            image = cv2.resize(frame, (640, 360))
            from PIL import Image, ImageTk
            photo = ImageTk.PhotoImage(Image.fromarray(image))
            self.root.after(0, lambda p=photo: self.show(p))
        cap.release()
        hands.close()

    @staticmethod
    def open_front_camera():
        try:
            devices = FilterGraph().get_input_devices()
            for index, name in enumerate(devices):
                if "Microsoft Camera Front" in name:
                    return cv2.VideoCapture(index, cv2.CAP_DSHOW)
        except Exception as exc:
            print(f"Camera enumeration failed: {exc}")
        return cv2.VideoCapture(0, cv2.CAP_DSHOW)

    def show(self, photo):
        self.video.configure(image=photo, text="")
        self.video.image = photo

    def close(self):
        self.running = False
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    HandMouse(root)
    root.mainloop()
