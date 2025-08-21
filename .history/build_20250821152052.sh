#!/bin/bash

# OHO Auto Build Script
# สคริปต์สำหรับ build โปรแกรม OHO Auto

echo "🔨 Starting OHO Auto build process..."

# ใช้ Python จาก virtual environment
PYTHON_PATH="/Users/mac/Documents/gui/.venv/bin/python"
PYINSTALLER_PATH="/Users/mac/Documents/gui/.venv/bin/pyinstaller"

# ตรวจสอบว่ามี Python และ requirements ครบหรือไม่
echo "📋 Checking requirements..."
$PYTHON_PATH -c "import tkinter, pynput, pyautogui; print('✅ All required modules found')"

# สร้าง executable ด้วย PyInstaller
echo "🏗️  Building executable with PyInstaller..."

# Build แบบ one file สำหรับ distribution ง่าย
$PYINSTALLER_PATH \
    --onefile \
    --windowed \
    --name "OHO_Auto" \
    --add-data "requirements.txt:." \
    --add-data "README.md:." \
    --hidden-import=pynput.mouse \
    --hidden-import=pynput.keyboard \
    --hidden-import=pyautogui \
    --hidden-import=PIL \
    main.py

# ตรวจสอบผลลัพธ์
if [ -f "dist/OHO_Auto" ]; then
    echo "✅ Build successful!"
    echo "📁 Executable created at: dist/OHO_Auto"
    echo "📏 File size: $(du -h dist/OHO_Auto | cut -f1)"
    
    # สร้างโฟลเดอร์สำหรับ distribution
    echo "📦 Creating distribution package..."
    mkdir -p "OHO_Auto_Package"
    cp "dist/OHO_Auto" "OHO_Auto_Package/"
    cp "README.md" "OHO_Auto_Package/"
    cp "sample_tasks.json" "OHO_Auto_Package/"
    
    echo "✅ Distribution package created in OHO_Auto_Package/"
    echo "🚀 Ready for distribution!"
else
    echo "❌ Build failed!"
    exit 1
fi
