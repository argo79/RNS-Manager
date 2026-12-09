# -*- mode: python ; coding: utf-8 -*-
import os
import sys

from PyInstaller.utils.hooks import collect_all

datas = [('templates', 'templates'), ('static', 'static'), ('modules', 'modules'), ('version.py', '.')]
binaries = []
hiddenimports = ['RNS.Interfaces.LocalInterface', 'RNS.Interfaces.TCPInterface']

# Include il dispatcher dei CLI RNS (rnid, rnstatus, rnpath, rnprobe)
# prodotto da rns_tools.spec. Su Linux viene incorporato nella onefile;
# su Windows viene distribuito accanto a rns_manager.exe, perché una
# onefile annidata non riesce a caricare python311.dll.
tools_name = 'rns_tools.exe' if sys.platform == 'win32' else 'rns_tools'
tools_binary = os.environ.get('RNS_TOOLS_BINARY') or os.path.abspath(
    os.path.join(os.path.dirname(SPEC), '..', 'dist', tools_name)
)
if sys.platform != 'win32':
    if os.path.isfile(tools_binary):
        binaries.append((tools_binary, 'tools'))
    else:
        print(f'[WARN] Dispatcher RNS non trovato: {tools_binary}')
else:
    print(f'[INFO] Windows: rns_tools.exe sarà distribuito accanto al Manager ({tools_binary})')


# La libreria RNS viene inclusa nel binario, ma i comandi CLI
# (rnid, rnstatus, rnpath, rnprobe) restano quelli installati sul
# sistema dell'utente, insieme alla configurazione ~/.reticulum.
tmp_ret = collect_all('RNS')
datas += tmp_ret[0]
binaries += tmp_ret[1]
hiddenimports += tmp_ret[2]

# Evita che l'ambiente di build trascini dipendenze non usate.
# numpy/astroid/pylint erano la causa del .run da 107 MB.
EXCLUDES = [
    'numpy', 'scipy', 'pandas', 'matplotlib', 'PIL', 'tkinter',
    'astroid', 'pylint', 'IPython', 'jupyter', 'pytest', 'sphinx',
    'cv2', 'PyQt5', 'PySide6', 'gi',
    'test', 'unittest', 'pydoc', 'pydoc_data', 'distutils',
    'setuptools', 'pip', 'wheel',
]


a = Analysis(
    ['rns_manager.py'],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=EXCLUDES,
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
    name='rns_manager',
    debug=False,
    bootloader_ignore_signals=False,
    strip=(sys.platform != 'win32'),
    upx=(sys.platform != 'win32'),
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
