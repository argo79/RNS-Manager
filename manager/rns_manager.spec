# -*- mode: python ; coding: utf-8 -*-
import os
import sys

from PyInstaller.utils.hooks import collect_all

datas = [('templates', 'templates'), ('static', 'static'), ('modules', 'modules'), ('version.py', '.')]
binaries = []
hiddenimports = ['RNS.Interfaces.LocalInterface', 'RNS.Interfaces.TCPInterface']

ICON_FILE = os.path.abspath(os.path.join(os.path.dirname(SPEC), '..', 'assets', 'rns_icon.ico'))
if not os.path.isfile(ICON_FILE):
    ICON_FILE = None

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

# Finestra nativa (pywebview): su Linux usa GTK/WebKit2 via PyGObject.
try:
    tmp_ret = collect_all('webview')
    datas += tmp_ret[0]
    binaries += tmp_ret[1]
    hiddenimports += tmp_ret[2]
except Exception as exc:
    print(f'[WARN] pywebview non raccolto: {exc}')

if sys.platform != 'win32':
    # PyGObject e' raccolto in modo mirato: evitare collect_all('gi') che
    # trascinerebbe intere GTK/GStreamer/icone di sistema (bundle 3x piu' grande).
    hiddenimports += [
        'webview', 'webview.platforms.gtk',
        'gi', 'gi._gi', 'gi._gi_cairo', 'gi.repository',
        'gi.overrides.Gtk', 'gi.overrides.Gdk', 'gi.overrides.GdkPixbuf',
        'gi.overrides.GLib', 'gi.overrides.Gio', 'gi.overrides.GObject',
        'gi.overrides.Pango',
    ]
    for _base in (
        '/usr/lib/x86_64-linux-gnu/girepository-1.0',
        '/usr/lib/aarch64-linux-gnu/girepository-1.0',
        '/usr/lib/girepository-1.0',
    ):
        for _typelib in ('WebKit2-4.1.typelib', 'JavaScriptCore-4.1.typelib'):
            _path = os.path.join(_base, _typelib)
            if os.path.isfile(_path):
                datas.append((_path, 'girepository-1.0'))
    # pycairo: gi (Gtk/WebKit2) lo importa in modo lazy tramite
    # gi.require_foreign('cairo'); senza collect_all l'analisi statica di
    # PyInstaller non lo include e la finestra nativa fallisce con errore cairo.
    try:
        tmp_ret = collect_all('cairo')
        datas += tmp_ret[0]
        binaries += tmp_ret[1]
        hiddenimports += tmp_ret[2]
    except Exception as exc:
        print(f'[WARN] pycairo non raccolto: {exc}')

# Evita che l'ambiente di build trascini dipendenze non usate.
# numpy/astroid/pylint erano la causa del .run da 107 MB.
EXCLUDES = [
    'numpy', 'scipy', 'pandas', 'matplotlib', 'PIL', 'tkinter',
    'astroid', 'pylint', 'IPython', 'jupyter', 'pytest', 'sphinx',
    'cv2', 'PyQt5', 'PySide6',
    'test', 'unittest', 'pydoc', 'pydoc_data',
    'setuptools', 'pip', 'wheel',
]
# Nota: su Python >= 3.12 NON escludere 'distutils'. L'hook
# pre_safe_import_module/hook-distutils di PyInstaller crea l'alias
# distutils -> setuptools._distutils e va in conflitto (ValueError) se
# 'distutils' e' tra gli excludes. Lasciandolo fuori dagli excludes
# l'alias viene risolto senza errori; il modulo resta comunque non
# raccolto perche' 'setuptools' e' escluso.
if sys.platform == 'win32':
    EXCLUDES.append('gi')
else:
    # Le typelib gi.repository.* vengono caricate dinamicamente da PyGObject
    # a runtime: escluderle evita che gli hook trascinino GTK/GStreamer/icone.
    EXCLUDES += [
        'gi.repository.Gtk', 'gi.repository.Gdk', 'gi.repository.GdkPixbuf',
        'gi.repository.WebKit2', 'gi.repository.GLib', 'gi.repository.Gio',
        'gi.repository.GObject', 'gi.repository.Pango',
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
    console=(sys.platform != 'win32'),
    icon=ICON_FILE if sys.platform == 'win32' else None,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
