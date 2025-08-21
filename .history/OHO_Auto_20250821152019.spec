# -*- mode: python ; coding: utf-8 -*-

# OHO Auto PyInstaller Spec File
# ไฟล์ configuration สำหรับ PyInstaller

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('requirements.txt', '.'),
        ('README.md', '.'),
        ('sample_tasks.json', '.'),
    ],
    hiddenimports=[
        'pynput.mouse',
        'pynput.keyboard', 
        'pyautogui',
        'PIL',
        'tkinter',
        'json',
        'threading',
        'datetime',
        'subprocess'
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'matplotlib',
        'numpy',
        'scipy',
        'pandas'
    ],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='OHO_Auto',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

# สำหรับ macOS: สร้าง .app bundle
app = BUNDLE(
    exe,
    name='OHO Auto.app',
    icon=None,
    bundle_identifier='com.oho.auto',
    info_plist={
        'CFBundleName': 'OHO Auto',
        'CFBundleDisplayName': 'OHO Auto - RPA Automation Tool',
        'CFBundleVersion': '1.0.0',
        'CFBundleShortVersionString': '1.0.0',
        'NSHighResolutionCapable': 'True',
        'LSApplicationCategoryType': 'public.app-category.productivity'
    }
)
