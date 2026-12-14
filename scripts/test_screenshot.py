import os
import sys
from PIL import ImageGrab

try:
    img = ImageGrab.grab()
    path = r"C:\Users\user\Fortis-way\screenshot_test.png"
    img.save(path)
    print(f"SUCCESS: Screenshot saved to {path}, size: {img.size}")
except Exception as e:
    print(f"ERROR: {e}")
