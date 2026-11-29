cd "D:/3ds/EX트루퍼스/_work"
ROM="${1:-D:\3ds\EX트루퍼스\E.X. Troopers (Korean).3ds}"
powershell -NoProfile -Command "Start-Process -WindowStyle Minimized -FilePath 'tools\azahar\azahar-windows-msvc-2127.0.1\azahar.exe' -ArgumentList '\"$ROM\"'"
sleep 8
python -c "import ctypes,sys;sys.path.insert(0,'scripts');import emu;ctypes.windll.user32.ShowWindow(emu.find_main(),4)"
