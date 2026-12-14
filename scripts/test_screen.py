import os
import time
import ctypes
from PIL import ImageGrab, Image
import win32gui
import win32process

user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32

hdesk = user32.OpenDesktopW('Default', 0, False, 0x01FF)
user32.SetThreadDesktop(hdesk)

# Find whatsapp windows
def find_whatsapp():
    results = []
    def cb(hwnd, _):
        title = win32gui.GetWindowText(hwnd)
        if 'whatsapp' in title.lower():
            tid, pid = win32process.GetWindowThreadProcessId(hwnd)
            rect = win32gui.GetWindowRect(hwnd)
            results.append((hwnd, pid, title, rect))
        return True
    win32gui.EnumWindows(cb, None)
    return results

wins = find_whatsapp()
print("WhatsApp windows found:", wins)

# Bring WhatsApp to front
for hwnd, pid, title, rect in wins:
    if pid == 4292: # WhatsApp.Root.exe
        user32.ShowWindow(hwnd, 9) # SW_RESTORE
        user32.ShowWindow(hwnd, 3) # SW_MAXIMIZE
        user32.SetForegroundWindow(hwnd)
        user32.BringWindowToTop(hwnd)

time.sleep(1.0)

# Grab screen
im = ImageGrab.grab(bbox=(0, 0, 1920, 1080))
save_path = os.path.join(os.getcwd(), "screen_wa_live.png")
im.save(save_path)
print("Saved live screenshot to:", save_path)
