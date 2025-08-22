import pyautogui
import datetime
import os
import tkinter as tk
from tkinter import messagebox, filedialog
from PIL import ImageGrab

# ===== Global Settings =====
SAVE_DIR = os.getcwd()  # default: current directory


# ===== Full-Screen Capture =====
def take_full_screenshot():
    root.withdraw()  # hide window
    root.after(200, do_full_screenshot)  # delay so window hides first


def do_full_screenshot():
    filename = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S") + ".png"
    filepath = os.path.join(SAVE_DIR, filename)

    screenshot = pyautogui.screenshot()
    screenshot.save(filepath)
    messagebox.showinfo("Full-Screen Screenshot", f"Screenshot saved at:\n{filepath}")

    root.deiconify()  # show window again


# ===== Drag-to-Select Capture =====
def capture_region():
    root.withdraw()  # hide main window

    overlay = tk.Toplevel(root)
    overlay.attributes("-fullscreen", True)
    overlay.attributes("-alpha", 0.3)
    overlay.config(bg="black")

    start_x = start_y = None
    rect = None

    def on_mouse_down(event):
        nonlocal start_x, start_y, rect
        start_x, start_y = event.x, event.y
        rect = canvas.create_rectangle(start_x, start_y, start_x, start_y, outline="red", width=3)

    def on_mouse_drag(event):
        canvas.coords(rect, start_x, start_y, event.x, event.y)

    def on_mouse_up(event):
        x1, y1 = min(start_x, event.x), min(start_y, event.y)
        x2, y2 = max(start_x, event.x), max(start_y, event.y)
        overlay.destroy()

        img = ImageGrab.grab(bbox=(x1, y1, x2, y2))
        filename = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S") + ".png"
        filepath = os.path.join(SAVE_DIR, filename)
        img.save(filepath)
        messagebox.showinfo("Region Screenshot", f"Screenshot saved at:\n{filepath}")

        root.deiconify()  # show main window again

    canvas = tk.Canvas(overlay, cursor="cross", bg="black")
    canvas.pack(fill="both", expand=True)
    canvas.bind("<ButtonPress-1>", on_mouse_down)
    canvas.bind("<B1-Motion>", on_mouse_drag)
    canvas.bind("<ButtonRelease-1>", on_mouse_up)


# ===== Change Save Location =====
def change_save_location():
    global SAVE_DIR
    folder = filedialog.askdirectory(title="Choose Save Location")
    if folder:
        SAVE_DIR = folder
        messagebox.showinfo("Save Location Changed", f"New save location:\n{SAVE_DIR}")


# ===== Main GUI =====
root = tk.Tk()
root.title("📸 Screenshot Tool")
root.geometry("300x250")

btn1 = tk.Button(root, text="🖥 Full Screen", command=take_full_screenshot, width=20, height=2)
btn1.pack(pady=10)

btn2 = tk.Button(root, text="📐 Capture Area", command=capture_region, width=20, height=2)
btn2.pack(pady=10)

btn4 = tk.Button(root, text="📂 Change Save Location", command=change_save_location, width=20, height=2)
btn4.pack(pady=10)

root.mainloop()
