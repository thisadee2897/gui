# Building OHO Auto Program

มีหลายวิธีในการ build โปรแกรม Python GUI ให้เป็น executable file ที่สามารถรันได้โดยไม่ต้องติดตั้ง Python

## วิธีที่ 1: PyInstaller (แนะนำ)

PyInstaller เป็นเครื่องมือที่ได้รับความนิยมมากที่สุดสำหรับ build Python applications

### ติดตั้ง PyInstaller
```bash
pip install pyinstaller
```

### Build แบบ One File (executable เดียว)
```bash
pyinstaller --onefile --windowed main.py
```

### Build แบบ Directory (โฟลเดอร์พร้อม dependencies)
```bash
pyinstaller --windowed main.py
```

### Build พร้อม icon และ custom name
```bash
pyinstaller --onefile --windowed --name "OHO_Auto" --icon=icon.ico main.py
```

## วิธีที่ 2: cx_Freeze

### ติดตั้ง cx_Freeze
```bash
pip install cx_freeze
```

### สร้างไฟล์ setup.py
```python
from cx_Freeze import setup, Executable

setup(
    name="OHO Auto",
    version="1.0",
    description="RPA Automation Tool",
    executables=[Executable("main.py", base="Win32GUI")]
)
```

### Build
```bash
python setup.py build
```

## วิธีที่ 3: Auto-py-to-exe (GUI สำหรับ PyInstaller)

### ติดตั้ง
```bash
pip install auto-py-to-exe
```

### เปิด GUI
```bash
auto-py-to-exe
```

## สำหรับ macOS เฉพาะ

### สร้าง .app bundle
```bash
pyinstaller --onedir --windowed --name "OHO Auto" main.py
```

### สร้าง .dmg file (ต้องติดตั้ง create-dmg)
```bash
brew install create-dmg
create-dmg --volname "OHO Auto Installer" --window-size 600 400 OHO_Auto.dmg dist/
```

## ข้อแนะนำ

1. **ทดสอบก่อน build**: ให้แน่ใจว่าโปรแกรมทำงานได้ปกติ
2. **ใช้ virtual environment**: build ใน environment ที่สะอาด
3. **ตรวจสอบ dependencies**: ให้แน่ใจว่า libraries ทั้งหมดถูก include
4. **ทดสอบหลัง build**: ทดสอบ executable ในเครื่องที่ไม่มี Python

## การแก้ไขปัญหาที่พบบ่อย

### หาก missing modules
```bash
pyinstaller --onefile --windowed --hidden-import=pynput --hidden-import=pyautogui main.py
```

### หาก GUI ไม่แสดง
ใช้ `--windowed` flag เพื่อซ่อน console

### หาก file ใหญ่เกินไป
ใช้ `--exclude-module` เพื่อตัด modules ที่ไม่จำเป็น

## Output Location

- PyInstaller: `dist/` folder
- cx_Freeze: `build/` folder
