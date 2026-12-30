# RNS-Manager

**English** | [Русский](README.ru.md)

Monorepo with two independent Reticulum (RNS) applications:

| Project | Description | Port |
|---|---|---|
| [**manager/**](manager/) | Identity Manager + Aspect Monitor: RNS identity management, encryption/signing, real-time announce monitoring with SQLite cache | `5010` |
| [**messenger/**](messenger/) | RNS Messenger: LXMF chat with attachments, Codec2/Opus audio, telemetry, map and remote commands | `5012` |

The two applications have **separate code, dependencies, builds and documentation** and share only the `~/.rns_manager/` data directory (identities, `config.json`, uploads, announce cache).

## 📁 Repository structure

```ini
RNS-Manager/
├── manager/          # Flask Identity Manager + Aspect Monitor
│   ├── rns_manager.py
│   ├── modules/rns_monitor.py
│   ├── templates/ static/ img/
│   ├── requirements.txt
│   └── README.md / README.ru.md
├── messenger/        # Flask-SocketIO LXMF Messenger
│   ├── lxmf_chat.py
│   ├── messenger.py
│   ├── core/
│   ├── templates/ static/ img/
│   ├── requirements.txt
│   └── README.md / README.ru.md
├── legacy/           # unused historical material (not included in builds)
├── tests/            # unit tests (unittest)
├── tools/            # helper scripts (inline JS validation)
├── sideband_plugins/ # Sideband rangetest command plugin
├── lxst-telephony/   # importable LXST peer-to-peer telephony endpoint
├── .github/          # CI workflow
├── LICENSE
└── .gitignore
```

## 🚀 Quick start

### Prerequisiti di sistema (Linux/Ubuntu)

Per eseguire da sorgente o ricompilare i `.run` servono alcune librerie di sistema (GTK/WebKit, gobject-introspection, cairo, audio):

```bash
./scripts/install_deps.sh
# oppure manualmente:
sudo apt install -y python3-dev python3-venv python3-pip pkg-config build-essential \
    libgirepository1.0-dev libgtk-3-dev libcairo2-dev gobject-introspection \
    gir1.2-webkit2-4.1 ffmpeg
```

Per l'esecuzione da sorgente si consiglia una virtualenv:

```bash
python3 -m venv .venv
.venv/bin/pip install -r manager/requirements.txt      # Manager
.venv/bin/pip install -r messenger/requirements.txt    # Messenger
```

> I `.run` preconfezionati (Release) includono gia' le dipendenze Python (inclusi PyGObject e pycairo) e funzionano su Ubuntu 24.04+; sul sistema serve solo `gir1.2-webkit2-4.1` per la finestra nativa.

### Manager (Identity Manager + Monitor)

```bash
cd manager
pip install -r requirements.txt
python3 rns_manager.py     # or ./start.sh
```

Open <http://127.0.0.1:5010/>.

### RNS Messenger

```bash
cd messenger
pip install -r requirements.txt
python3 lxmf_chat.py -p 5012     # or ./start.sh
```

Open <http://127.0.0.1:5012/>.

> **Desktop window**: the packaged executable opens the UI in a native window (pywebview / system WebView) by default. Use `--window`, `--browser` or `--server` to force a mode.

## 🧪 Tests

```bash
python -m unittest discover -s tests -v
python tools/check_inline_js.py
```

CI: `.github/workflows/ci.yml` (Python compile, inline JS validation, unit tests).

## 📸 Screenshots

| Identity Manager | Aspect Monitor |
|---|---|
| ![Identity Manager](manager/img/rnidGUI.jpg) | ![Aspect Monitor](manager/img/rnsMonitor2.jpg) |

| LXMF Messenger | Monitor mobile |
|---|---|
| ![RNS Messenger](messenger/img/lxmf-chat.jpg) | ![Monitor mobile](manager/img/monitor-mobile-live.jpg) |

## 🔒 Data and privacy

The repository **does not contain** personal or runtime data: caches, SQLite databases, downloads, uploads, sockets, identities and secrets are excluded by `.gitignore`.

Application data stays in the user's home directory:

```ini
~/.rns_manager/storage/          # RNS identities and peers databases
~/.rns_manager/config.json       # messenger configuration
~/.rns_manager/uploads/          # uploaded attachments
~/.rns_manager/cache/announces.db  # announce cache shared by Manager and Messenger
```

## 🧰 Common requirements

- Python 3.8+ (manager) / 3.9+ (messenger)
- Reticulum installed (`pip install rns`)
- For source runs, `rnid`, `rnstatus`, `rnpath`, `rnprobe` must be available in `PATH`; packaged builds include them. On Windows keep `rns_tools.exe` next to `rns_manager.exe`.

## 📝 License

Distributed under the MIT License. See [LICENSE](LICENSE).

Third-party notice: the optional `lxst_telephony` package and the Messenger
voice functionality use **LXST**, distributed under **CC BY-NC-ND 4.0**.
LXST is free for non-commercial use; commercial use requires a separate
license from its author. See [`lxst-telephony/THIRD_PARTY_LICENSES/LXST.txt`](lxst-telephony/THIRD_PARTY_LICENSES/LXST.txt).

## 📧 Contact

- Email: <arg0netds@gmail.com>
- GitHub: <https://github.com/argo79/RNS-Manager>
- RNS Identity: `04511923b68ae34e0fda5721d82f596f`

---

Documentation: [Manager (EN)](manager/README.md) · [Manager (RU)](manager/README.ru.md) · [Messenger (EN)](messenger/README.md) · [Messenger (RU)](messenger/README.ru.md)
