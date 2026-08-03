# PyInstaller spec file for Telegram Backup
# Build: pyinstaller build.spec

import sys
from PyInstaller.utils.hooks import collect_all, collect_submodules

# Application name
APP_NAME = 'TelegramBackup'

# Collect all PyQt6 and Telethon dependencies
datas, binaries, hiddenimports = collect_all('PyQt6')
hiddenimports += collect_submodules('telethon')
hiddenimports += collect_submodules('sqlalchemy')

a = Analysis(
    ['src/main.py'],
    pathex=[],
    binaries=binaries,
    datas=datas + [
        ('src/assets', 'assets'),
    ],
    hiddenimports=hiddenimports + [
        'PyQt6.sip',
        'telethon.tl.types',
        'telethon.tl.functions',
        'sqlalchemy.dialects.sqlite',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'matplotlib',
        'numpy',
        'scipy',
        'pandas',
        'tkinter',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=None,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=None)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name=APP_NAME,
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # Set to True for debugging
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='src/assets/icons/app.ico',  # Add your icon here
)
