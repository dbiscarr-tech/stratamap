"""Which files a documentation package may hold. Shared by verify_outputs.py and deliver_to_repo.py."""
import re

ADMITIDOS = (".md", ".json", ".svg", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".pdf", ".vsdx", ".dsl", ".drawio",
             ".mmd", ".puml")
# left by the system, by git or by an Azure DevOps wiki; accepted by name, their content is not read
NOMBRES_ADMITIDOS = {".DS_Store", "Thumbs.db", "desktop.ini", ".order", ".gitkeep", ".gitignore", ".gitattributes"}
DEL_SISTEMA = (".ds_store", "thumbs.db", "desktop.ini")  # they may carry data of the machine: never delivered
# a server that goes by the last extension it knows would take these names for an SVG, a page or XML
NOMBRES_DE_PAGINA = (".svg.", ".svgz.", ".html.", ".htm.", ".xhtml.", ".xht.", ".shtml.", ".xml.")
TEXTO_DE_DIAGRAMA = (".dsl", ".drawio", ".mmd", ".puml")  # nobody renders these, so markup in them goes unread
RAIZ_DRAWIO = re.compile(r"<(?:mxfile|mxGraphModel|mxlibrary)[\s/>]")


def decodificar(datos):
    return datos.decode("utf-16" if datos[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig", errors="replace")


def comienzo(texto):
    """The text from its first element on: blanks, comments and processing instructions before it are skipped."""
    i = 0
    while True:
        i = re.compile(r"\s*").match(texto, i).end()
        cierre = "-->" if texto.startswith("<!--", i) else "?>" if texto.startswith("<?", i) else None
        fin = texto.find(cierre, i + 2) if cierre else -1
        if fin < 0:
            return texto[i:i + 20]
        i = fin + len(cierre)


def motivo_no_admitido(archivo):
    """Why this file may not be in the documentation, or None. It reads only how a diagram source starts."""
    minusculas = archivo.name.lower()
    if minusculas in {n.lower() for n in NOMBRES_ADMITIDOS}:
        return None
    if not minusculas.endswith(ADMITIDOS):
        return f"is not a type of file this documentation allows ({', '.join(ADMITIDOS)})"
    sin_extension = minusculas[:minusculas.rfind(".") + 1]
    if any(n in sin_extension for n in NOMBRES_DE_PAGINA):
        return "is named as an SVG, a page or XML before its last extension"
    if not minusculas.endswith(TEXTO_DE_DIAGRAMA):
        return None
    try:
        texto = decodificar(archivo.read_bytes())
    except OSError:
        return "cannot be read"
    if minusculas.endswith(".drawio"):
        return None if RAIZ_DRAWIO.match(comienzo(texto)) else "does not start as a draw.io file"
    # a text source never starts with markup, comments included
    return "starts like SVG, HTML or other markup, not like a diagram source" if texto.lstrip().startswith("<") else None
