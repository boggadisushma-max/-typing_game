#!/usr/bin/env python3
"""
Beautiful Typing Speed Game with Images (Tkinter)
Save as typing_game.py and run: python typing_game.py
"""

import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import random
import time
import os

# --- Word Configuration ---
WORD_LIST = """
apple banana orange kiwi grape lemon lime mango peach pear plum cherry
strawberry blueberry raspberry blackberry pineapple coconut apricot
melon cantaloupe papaya guava fig date persimmon nectarine tangerine
avocado tomato onion garlic carrot potato cucumber pepper spinach kale
lettuce broccoli cauliflower zucchini eggplant mushroom basil oregano
thyme rosemary parsley cilantro cinnamon vanilla honey sugar salt pepper
river mountain ocean valley canyon desert island forest jungle prairie
summer winter spring autumn sunrise sunset lightning thunder breeze storm
planet galaxy star comet asteroid rocket satellite astronaut gravity orbit
code python java ruby javascript html css react angular node server client
window keyboard monitor mouse laptop tablet phone charger battery cable
music movie song album concert stage guitar piano violin drums trumpet sax
happy sad angry excited bored tired hungry thirsty busy calm brave clever
quick slow steady gentle fierce tiny huge massive narrow shallow deep hollow
""".split()

def generate_words(count=200):
    words = []
    while len(words) < count:
        words.extend(random.sample(WORD_LIST, k=min(len(WORD_LIST), count - len(words))))
    return words[:count]

# --- Main App ---
class TypingTestApp:
    def __init__(self, root):
        self.root = root
        root.title("Typing Speed Game 🧠")
        root.geometry("900x600")
        root.resizable(False, False)

        # Load background
        self.bg_img = None
        if os.path.exists("bg.png"):
            bg_image = Image.open("bg.png").resize((900, 600))
            self.bg_img = ImageTk.PhotoImage(bg_image)
            bg_label = tk.Label(root, image=self.bg_img)
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)

        # Load banner
        if os.path.exists("banner.png"):
            banner_image = Image.open("banner.png").resize((850, 100))
            self.banner_img = ImageTk.PhotoImage(banner_image)
            banner_label = tk.Label(root, image=self.banner_img, bg="#ffffff")
            banner_label.pack(pady=10)
        else:
            tk.Label(root, text="💨 Typing Speed Game 💨", font=("Helvetica", 26, "bold"), bg="#E8F0F2").pack(pady=10)

        self.total_time = tk.IntVar(value=60)
        self.running = False
        self.time_left = 0
        self.start_time = None

        self.words = generate_words(300)
        self.current_index = 0
        self.typed_chars = 0
        self.correct_chars = 0

        self.create_ui()

    def create_ui(self):
        # Create main frame with translucent background
        frame = tk.Frame(self.root, bg="#E8F0F2", bd=3, relief="groove")
        frame.place(relx=0.5, rely=0.55, anchor="center", width=800, height=400)

        # Controls row
        control_frame = tk.Frame(frame, bg="#E8F0F2")
        control_frame.pack(pady=10)

        ttk.Label(control_frame, text="⏱ Duration:", font=("Arial", 12, "bold")).pack(side="left", padx=5)
        ttk.Combobox(control_frame, textvariable=self.total_time, values=(15, 30, 60), width=5, state="readonly").pack(side="left", padx=5)

        ttk.Button(control_frame, text="▶ Start", command=self.start_test).pack(side="left", padx=10)
        ttk.Button(control_frame, text="🔁 Restart", command=self.reset_test).pack(side="left", padx=5)

        # Stats
        self.timer_label = tk.Label(frame, text="Time: 00:00", bg="#E8F0F2", font=("Arial", 12, "bold"))
        self.timer_label.pack()
        self.wpm_label = tk.Label(frame, text="WPM: 0", bg="#E8F0F2", font=("Arial", 12))
        self.wpm_label.pack()
        self.acc_label = tk.Label(frame, text="Accuracy: 100%", bg="#E8F0F2", font=("Arial", 12))
        self.acc_label.pack()

        # Word area
        self.text = tk.Text(frame, width=75, height=8, wrap="word", font=("Consolas", 14), padx=10, pady=10, bg="#F8FBFF")
        self.text.pack(pady=15)
        self.text.config(state="disabled")

        # Typing entry
        self.input_var = tk.StringVar()
        self.entry = ttk.Entry(frame, textvariable=self.input_var, font=("Consolas", 14), width=50)
        self.entry.pack(pady=5)
        self.entry.bind("<space>", self.on_space)
        self.entry.bind("<Return>", self.on_space)
        self.entry.bind("<Key>", self.on_keypress)

        self.hint = tk.Label(frame, text="✨ Type the yellow-highlighted word and press Space or Enter", bg="#E8F0F2", font=("Arial", 9, "italic"))
        self.hint.pack(pady=(0, 5))

        self.render_words()

    def render_words(self):
        self.text.config(state="normal")
        self.text.delete("1.0", tk.END)
        for i, w in enumerate(self.words):
            tag = f"w{i}"
            start_index = self.text.index(tk.INSERT)
            self.text.insert(tk.END, w)
            end_index = self.text.index(tk.INSERT)
            self.text.insert(tk.END, " ")
            self.text.tag_add(tag, start_index, end_index)
        self.text.tag_configure("current", background="#FFF176")  # yellow highlight
        self.text.config(state="disabled")
        self.highlight_current()

    def highlight_current(self):
        self.text.config(state="normal")
        self.text.tag_remove("current", "1.0", tk.END)
        tag = f"w{self.current_index}"
        try:
            self.text.tag_add("current", f"{tag}.first", f"{tag}.last")
            self.text.see(f"{tag}.first")
        except tk.TclError:
            pass
        self.text.config(state="disabled")

    def start_test(self):
        if self.running:
            return
        self.reset_stats()
        self.time_left = int(self.total_time.get())
        self.running = True
        self.start_time = time.time()
        self.entry.focus_set()
        self.update_timer()

    def reset_test(self):
        self.running = False
        self.current_index = 0
        self.words = generate_words(300)
        self.render_words()
        self.reset_stats()
        self.input_var.set("")
        self.timer_label.config(text="Time: 00:00")
        self.wpm_label.config(text="WPM: 0")
        self.acc_label.config(text="Accuracy: 100%")

    def reset_stats(self):
        self.typed_chars = 0
        self.correct_chars = 0

    def update_timer(self):
        if not self.running:
            return
        if self.time_left <= 0:
            self.finish_test()
            return
        mins = self.time_left // 60
        secs = self.time_left % 60
        self.timer_label.config(text=f"Time: {mins:02d}:{secs:02d}")
        self.time_left -= 1
        self.root.after(1000, self.update_timer)

    def finish_test(self):
        self.running = False
        elapsed = int(self.total_time.get())
        wpm = round((self.correct_chars / 5) / (elapsed / 60))
        acc = round((self.correct_chars / self.typed_chars) * 100, 2) if self.typed_chars > 0 else 0.0
        messagebox.showinfo("⏰ Time's Up!", f"WPM: {wpm}\nAccuracy: {acc}%")

    def on_keypress(self, event):
        if not self.running:
            return
        if len(event.char) == 1 and event.keysym not in ("BackSpace", "Tab"):
            self.typed_chars += 1

    def on_space(self, event=None):
        if not self.running:
            return "break"
        entry_text = self.input_var.get().strip()
        target = self.words[self.current_index]
        if entry_text == target:
            self.correct_chars += len(target)
        else:
            common = sum(1 for a, b in zip(entry_text, target) if a == b)
            self.correct_chars += common
        self.current_index += 1
        if self.current_index >= len(self.words):
            self.words.extend(generate_words(200))
            self.render_words()
        self.input_var.set("")
        self.highlight_current()
        return "break"

# --- Run ---
if __name__ == "__main__":
    try:
        from PIL import Image, ImageTk
    except ImportError:
        print("⚠️ You need to install Pillow first: pip install pillow")
        exit()
    root = tk.Tk()
    TypingTestApp(root)
    root.mainloop()
