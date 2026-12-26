"""Printing for text that comes from a package: names and paths must not start a CI logging command."""
import re


def one_line(message):
    """One line: control characters are escaped and no two «#» are left in a row, however many there were."""
    clean = "".join(c if c.isprintable() else repr(c)[1:-1] for c in str(message))
    return re.sub(r"#(?=#)", "# ", clean)


def say(message):
    print(one_line(message))
