#!/usr/bin/env python3
"""Writes the thin adapter files that let other coding agents use documentar-heredado inside a repository.

Usage: python3 -I adaptadores.py <repo> <agents> [--dry-run]
  agents: comma list of claude, codex, cursor, copilot, gemini, agents  (or "todos")
The instructions live in ONE place (tools/documentar-heredado/SKILL.md); each adapter only carries the essential
rules and tells the agent to read that file. Files this script owns carry a marker and are refreshed on rerun;
a file that exists without the marker is never overwritten (shared files such as AGENTS.md get a marked block).
"""
import sys
from pathlib import Path

TOOLS = "tools/documentar-heredado"
MARCA = "documentar-heredado:generado"
INI, FIN = "<!-- documentar-heredado:inicio -->", "<!-- documentar-heredado:fin -->"
DESC = ("Documentar por capas un sistema recibido sin documentación (función, aplicación, integración, datos, "
        "servidores y red, nube), con evidencia por hecho y diagramas C4 de estilo común. Úsalo al crear o actualizar docs/arquitectura/.")
REGLAS = f"""- Solo lectura sobre el sistema: no ejecutar ni compilar su código, no enviarlo a servicios externos sin autorización del dueño, no abrir `.env`, `*.tfvars` ni `*.tfstate`.
- Cada hecho lleva estado (`verificado`, `inferido`, `por confirmar`, `propuesto`) y evidencia `archivo:línea «ancla»`; no inventar.
- Una capa a la vez (L0 a L6): primero una propuesta que el dueño corrige. Los hallazgos de seguridad van en un documento aparte, fuera de la documentación.
- Antes de entregar: `python3 -I {TOOLS}/scripts/verificar_paquete.py docs/arquitectura --fuente .`"""
CUERPO = f"""# Documentar un sistema por capas (documentar-heredado)

Las instrucciones completas están en `{TOOLS}/SKILL.md`: léelo entero antes de empezar y sigue sus pasos. Las guías están en `{TOOLS}/references/`.

Reglas esenciales (el detalle manda en `SKILL.md`):
{REGLAS}
"""


def bloque(texto):
    return f"{INI}\n{texto.rstrip()}\n{FIN}\n"


def escribir_bloque(f, texto, dry):
    """Insert or refresh a marked block in a file that may belong to the team."""
    actual = f.read_text() if f.exists() else ""
    if INI in actual and FIN in actual:
        a, resto = actual.split(INI, 1)
        _, c = resto.split(FIN, 1)
        nuevo = a + bloque(texto).rstrip("\n") + c
    else:
        nuevo = (actual.rstrip("\n") + "\n\n" if actual else "") + bloque(texto)
    return guardar(f, nuevo, dry, "bloque")


def escribir_propio(f, texto, dry):
    if f.exists() and MARCA not in f.read_text():
        print(f"  OMITIDO {f}: ya existe y no lo generó este paquete")
        return
    guardar(f, texto, dry, "archivo")


def guardar(f, texto, dry, que):
    if f.exists() and f.read_text() == texto:
        print(f"  igual   {f}")
        return
    print(f"  {'(dry) ' if dry else ''}{'actualiza' if f.exists() else 'crea'} {f}  [{que}]")
    if not dry:
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(texto)


def skill_puntero():
    return (f"---\nname: documentar-heredado\ndescription: {DESC}\n---\n<!-- {MARCA} -->\n\n{CUERPO}")


def generar(repo, agentes, dry):
    r = Path(repo)
    for a in agentes:
        print(f"[{a}]")
        if a == "claude":
            escribir_propio(r / ".claude/skills/documentar-heredado/SKILL.md", skill_puntero(), dry)
        elif a == "codex":
            escribir_propio(r / ".agents/skills/documentar-heredado/SKILL.md", skill_puntero(), dry)
            escribir_bloque(r / "AGENTS.md", CUERPO, dry)
        elif a == "agents":
            escribir_bloque(r / "AGENTS.md", CUERPO, dry)
        elif a == "cursor":
            escribir_propio(r / ".cursor/rules/documentar-heredado.mdc",
                            f"---\ndescription: {DESC}\nglobs: docs/arquitectura/**\nalwaysApply: false\n---\n<!-- {MARCA} -->\n\n{CUERPO}", dry)
        elif a == "copilot":
            escribir_propio(r / ".github/instructions/documentar-heredado.instructions.md",
                            f"---\napplyTo: \"docs/arquitectura/**\"\n---\n<!-- {MARCA} -->\n\n{CUERPO}", dry)
            escribir_propio(r / ".github/prompts/documentar-heredado.prompt.md",
                            f"---\ndescription: {DESC}\n---\n<!-- {MARCA} -->\n\n{CUERPO}\nSistema y capa a documentar: ${{input:sistema y capa}}\n", dry)
        elif a == "gemini":
            escribir_bloque(r / "GEMINI.md", CUERPO, dry)
            cuerpo = CUERPO.replace('"""', "'''")
            escribir_propio(r / ".gemini/commands/documentar-heredado.toml",
                            f'# {MARCA}\ndescription = "{DESC[:110]}"\nprompt = """\n{cuerpo}\nSistema y capa a documentar: {{{{args}}}}\n"""\n', dry)
        else:
            sys.exit(f"Agente desconocido: {a}")


if __name__ == "__main__":
    args = [x for x in sys.argv[1:] if not x.startswith("--")]
    if len(args) != 2:
        sys.exit(__doc__)
    todos = ["claude", "codex", "cursor", "copilot", "gemini", "agents"]
    ag = todos if args[1] == "todos" else [x.strip() for x in args[1].split(",") if x.strip()]
    generar(args[0], ag, "--dry-run" in sys.argv)
