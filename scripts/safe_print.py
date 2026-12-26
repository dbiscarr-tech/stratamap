"""Printing for text that comes from a package: names and paths must not start a CI logging command."""
import re


def one_line(message):
    """One line: control characters are escaped and no two «#» are left in a row, however many there were."""
    clean = "".join(c if c.isprintable() else repr(c)[1:-1] for c in str(message))
    return re.sub(r"#(?=#)", "# ", clean)


def say(message):
    print(one_line(message))


def tool_output(text, names):
    """Output of another tool that echoes file names. The names go first: one with a line break would split its line."""
    for name in sorted(names, key=len, reverse=True):
        text = text.replace(name, one_line(name))
    return "\n".join(one_line(line) for line in text.split("\n"))
