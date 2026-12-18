#!/usr/bin/env python3
"""Dispatcher per i tool CLI di Reticulum inclusi nella bundle del Manager.

Uso:
    rns_tools <tool> [argomenti...]

Esempi:
    rns_tools rnid -i identity --print-identity
    rns_tools rnstatus
"""
import builtins
import importlib
import sys

# Windows: i tool RNS possono stampare caratteri non rappresentabili in cp1252.
if sys.platform == 'win32':
    for _stream in (sys.stdout, sys.stderr):
        try:
            _stream.reconfigure(encoding='utf-8', errors='replace')
        except Exception:
            pass


def ensure_exit_builtins():
    """Fornisce i builtin exit()/quit().

    I bundle PyInstaller non eseguono il modulo ``site``, quindi ``exit`` e
    ``quit`` non esistono. I tool RNS (rnid/rnstatus/rnpath/rnprobe) li usano
    e senza questa iniezione terminano con ``NameError: name 'exit' is not
    defined``.
    """
    if not hasattr(builtins, 'exit'):
        builtins.exit = sys.exit
    if not hasattr(builtins, 'quit'):
        builtins.quit = sys.exit


ensure_exit_builtins()

TOOLS = {
    'rnid': 'RNS.Utilities.rnid',
    'rnstatus': 'RNS.Utilities.rnstatus',
    'rnpath': 'RNS.Utilities.rnpath',
    'rnprobe': 'RNS.Utilities.rnprobe',
}


def print_usage():
    names = ', '.join(sorted(TOOLS))
    print(f'Uso: rns_tools <tool> [argomenti...]', file=sys.stderr)
    print(f'Tool disponibili: {names}', file=sys.stderr)


def main(argv=None):
    ensure_exit_builtins()
    args = list(sys.argv[1:] if argv is None else argv)

    if not args or args[0] in ('-h', '--help'):
        print_usage()
        return 0 if args else 2

    tool = args[0]
    module_name = TOOLS.get(tool)
    if not module_name:
        print(f'Tool RNS sconosciuto: {tool}', file=sys.stderr)
        print_usage()
        return 2

    # I moduli RNS.Utilities leggono sys.argv direttamente.
    sys.argv = [tool] + args[1:]

    try:
        module = importlib.import_module(module_name)
    except Exception as exc:
        print(f'Impossibile caricare {module_name}: {exc}', file=sys.stderr)
        return 1

    entrypoint = getattr(module, 'main', None)
    if not callable(entrypoint):
        print(f'{module_name} non espone una funzione main()', file=sys.stderr)
        return 1

    try:
        result = entrypoint()
    except SystemExit as exc:
        return exc.code if isinstance(exc.code, int) else (0 if exc.code is None else 1)
    except KeyboardInterrupt:
        return 130

    return result if isinstance(result, int) else 0


if __name__ == '__main__':
    sys.exit(main())
