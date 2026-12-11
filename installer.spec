# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec file for 圆明园时光之旅 安装程序"""

block_cipher = None

a = Analysis(
    ['create_installer.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('dist/圆明园时光之旅.exe', '.'),
        ('README.md', '.'),
        ('图标.ico', '.'),
        ('LICENSE.txt', '.'),
    ],
    hiddenimports=['tkinter'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='圆明园时光之旅安装程序',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir='TEMP',
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='图标.ico',
)
