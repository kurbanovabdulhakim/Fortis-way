path = r"C:\Users\user\Desktop\Запуск_WhatsApp_Оператора.cmd"
content = """@echo off
title FortisWay WhatsApp Operator 7.0
cd /d "C:\\Users\\user\\Fortis-way"
python scripts\\whatsapp_human_operator.py
pause
"""
with open(path, "wb") as f:
    f.write(content.replace("\r\n", "\n").replace("\n", "\r\n").encode("ascii"))
print("Done writing batch file with CRLF.")
