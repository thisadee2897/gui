# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[('requirements.txt', '.'), ('README.md', '.')],
    hiddenimports=[
        'pynput.mouse', 
        'pynput.keyboard', 
        'pynput._util.darwin',
        'pyautogui', 
        'PIL',
        'PIL._tkinter_finder',
        'tkinter',
        'tkinter.ttk',
        'tkinter.filedialog',
        'tkinter.messagebox',
        'tkinter.scrolledtext'
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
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
app = BUNDLE(
    exe,
    name='OHO_Auto.app',
    icon=None,
    bundle_identifier='com.oho.auto',
    info_plist={
        'NSHighResolutionCapable': 'True',
        'NSAppleEventsUsageDescription': 'This app needs to control system events for automation.',
        'NSCameraUsageDescription': 'This app may capture screen content for automation tasks.',
        'CFBundleDisplayName': 'OHO Auto',
        'CFBundleGetInfoString': 'OHO Auto - RPA Automation Tool',
        'CFBundleVersion': '1.0.0',
        'CFBundleShortVersionString': '1.0.0',
        'NSPrincipalClass': 'NSApplication',
        'LSMinimumSystemVersion': '10.15.0',
    },
)
