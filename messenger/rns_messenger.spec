# -*- mode: python ; coding: utf-8 -*-
import glob
import os
import sys

from PyInstaller.utils.hooks import collect_all

datas = [('templates', 'templates'), ('static', 'static'), ('version.py', '.')]
binaries = []

hiddenimports = [
    'flask_socketio',
    'socketio',
    'engineio',
    'engineio.async_drivers.threading',
    'simple_websocket',
    'core.reticulum_config',
    'lxst_telephony',
    'lxst_telephony.bridge',
    'lxst_telephony.core',
    'lxst_telephony.discovery',
    'lxst_telephony.errors',
    'lxst_telephony.models',
    'lxst_telephony.native',
]

ICON_FILE = os.path.abspath(os.path.join(os.path.dirname(SPEC), '..', 'assets', 'rns_icon.ico'))
if not os.path.isfile(ICON_FILE):
    ICON_FILE = None

TELEPHONY_DIR = os.path.abspath(os.path.join(os.path.dirname(SPEC), '..', 'lxst-telephony'))
telephony_license = os.path.join(TELEPHONY_DIR, 'THIRD_PARTY_LICENSES')
if os.path.isdir(telephony_license):
    datas.append((telephony_license, 'THIRD_PARTY_LICENSES'))

for package in ('RNS', 'LXMF', 'LXST', 'webview'):
    tmp_ret = collect_all(package)
    datas += tmp_ret[0]
    binaries += tmp_ret[1]
    hiddenimports += tmp_ret[2]

# Finestra nativa (pywebview): su Linux usa GTK/WebKit2 via PyGObject.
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

# pycodec2 e' opzionale: su alcune piattaforme (es. Windows) la wheel
# potrebbe non essere disponibile e il build deve comunque riuscire.
try:
    tmp_ret = collect_all('pycodec2')
    datas += tmp_ret[0]
    binaries += tmp_ret[1]
    hiddenimports += tmp_ret[2]
except Exception:
    pass

# pycodec2 carica una libreria condivisa esterna al package:
#   RPATH = $ORIGIN/../pycodec2.libs
# Va copiata mantenendo la stessa struttura anche nell'archivio onefile.
try:
    import pycodec2
    pkg_dir = os.path.dirname(pycodec2.__file__)
    libs_dir = os.path.join(os.path.dirname(pkg_dir), 'pycodec2.libs')
    for pattern in ('*.so*', '*.dll', '*.dylib'):
        for lib in glob.glob(os.path.join(libs_dir, pattern)):
            binaries.append((lib, 'pycodec2.libs'))
except Exception:
    pass

# Evita che l'ambiente di build trascini dipendenze non usate.
# numpy resta incluso: serve a LXST e alla gestione audio.
EXCLUDES = [
    'scipy', 'pandas', 'matplotlib', 'PIL', 'tkinter',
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
    ['lxmf_chat.py'],
    pathex=[TELEPHONY_DIR],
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
    name='rns_messenger',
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
