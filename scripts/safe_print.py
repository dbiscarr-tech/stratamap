"""Printing for text that comes from a package: names and paths must not start a CI logging command."""
import re
import sys
import traceback


def one_line(message):
    """One line: control characters are escaped and no two «#» are left in a row, however many there were."""
    clean = "".join(c if c.isprintable() else repr(c)[1:-1] for c in str(message))
    return re.sub(r"#(?=#)", "# ", clean)


def say(message):
    print(one_line(message))


def _report(tipo, error, traza):
    print(one_line(f"FAIL: {tipo.__name__}: {error}"), file=sys.stderr)
    for linea in "".join(traceback.format_exception(tipo, error, traza)).split("\n"):
        if linea:
            print(f"trace: {one_line(linea)}", file=sys.stderr)


def report_crashes():
    """Errors that nobody catches also quote names: the trace is kept, every line of it prefixed and neutralized."""
    sys.excepthook = _report
