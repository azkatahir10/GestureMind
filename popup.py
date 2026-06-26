import tkinter as tk
import threading
import time

class QuotePopup:
    def __init__(self):
        self.window = None
        self.root = None
        self.lock = threading.Lock()
        
        threading.Thread(target=self._run_tkinter_loop, daemon=True).start()
        time.sleep(0.2)

    def _run_tkinter_loop(self):
        self.root = tk.Tk()
        self.root.withdraw()
        self.root.mainloop()

    def show(self, emotion, quote):
        if not self.root:
            return
            
        with self.lock:
            self.root.after(
                0,
                lambda: self._show_popup(emotion, quote)
            )

    def _show_popup(self, emotion, quote):
        if self.window is not None:
            try:
                self.window.destroy()
            except:
                pass

        self.window = tk.Toplevel(self.root)
        self.window.overrideredirect(True)
        self.window.attributes("-topmost", True)

        try:
            self.window.attributes("-alpha", 0.98)
        except:
            pass

        # Whimsical Pastel Theme
        BG_COLOR = "#FFF0F5"      # Soft Lavender Blush
        BORDER_COLOR = "#FFB6C1"  # Light Pink Accent Frame
        TEXT_COLOR = "#4A4A4A"    # Clean Soft Charcoal

        # Resized compact dimensions since titles were dropped
        width = 580
        height = 120

        screen_w = self.window.winfo_screenwidth()
        screen_h = self.window.winfo_screenheight()

        x = (screen_w - width) // 2
        y = 80

        self.window.geometry(f"{width}x{height}+{x}+{y}")
        self.window.configure(bg=BORDER_COLOR)

        frame = tk.Frame(
            self.window,
            bg=BG_COLOR,
            padx=20,
            pady=20
        )
        frame.pack(fill="both", expand=True, padx=4, pady=4)

        # Centered Quote Body Only
        body = tk.Label(
            frame,
            text=f"“ {quote} ”",
            bg=BG_COLOR,
            fg=TEXT_COLOR,
            font=("Segoe UI", 14, "italic"),
            wraplength=520,
            justify="center"
        )
        body.pack(expand=True, fill="both")

        self.window.after(5000, self.close_popup)

    def close_popup(self):
        if self.window is not None:
            try:
                self.window.destroy()
            except:
                pass
            self.window = None

    def run(self):
        pass

popup = QuotePopup()

def show_quote(emotion, quote):
    popup.show(emotion, quote)