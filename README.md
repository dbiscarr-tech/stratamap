# documentar-heredado

Método, estándar y herramientas para **documentar por capas un sistema recibido sin documentación** (o uno nuevo): función, aplicación, integración, datos, servidores y red, nube. Cada hecho lleva su evidencia y uno de cuatro estados (`verificado`, `inferido`, `por confirmar`, `propuesto`), y los diagramas siguen un estilo común.

Versión: ver `VERSION` · Cambios: `CHANGELOG.md` · Estado: **borrador**, sin aprobación institucional.

## Qué trae

| Carpeta | Contenido |
|---|---|
| `SKILL.md` | Las instrucciones del agente (`/documentar-heredado`) |
| `references/` | Metodología por capas, estándar de documentación, reglas de diagramas, estilo visual y herramientas (qué se usa, qué se probó y por qué) |
| `scripts/` | Exportar y comprobar: ver la tabla de abajo |
| `plantillas/` | Esqueleto del paquete `docs/arquitectura/`, `workspace.dsl` con el estilo, y estilos sueltos |
| `ci/` | Pipelines de ejemplo (Azure Pipelines y GitHub Actions) y un gancho de pre-commit |
| `ejemplos/` | Un sistema **ficticio** con su paquete y su modelo de Structurizr, para probar sin tocar nada propio |
| `MANIFEST.json` | Huella de cada archivo; `doctor.py` la verifica |

| Script | Qué hace |
|---|---|
| `exportar_structurizr.py <carpeta>` | Valida el `workspace.dsl`, exporta JSON, Mermaid y PlantUML, renderiza SVG y corre el lint |
| `exportar_drawio.py <archivo>` | Exporta SVG con los íconos incrustados |
| `lint_diagramas.py` | 15 controles de un modelo de Structurizr y los de un diagrama de draw.io |
| `verificar_salidas.py` | SVG autocontenidos, Mermaid que parsea, forma de la imagen |
| `verificar_paquete.py <paquete> --fuente <repo>` | Estructura, IDs, estados, evidencia `archivo:línea «ancla»` y tablas legibles |
| `doctor.py` | Revisa requisitos y la integridad de lo instalado |
| `prueba_paquete.py` | Prueba que el paquete funciona, sin red y sin Docker |

## Requisitos

- Python 3.10 o más (solo biblioteca estándar).
- Docker, para exportar y renderizar (`structurizr/structurizr`, `plantuml/plantuml` y, si se usa draw.io, `rlespinasse/drawio-desktop-headless`). Los scripts corren los contenedores **sin red**: nada sale de la máquina.
- Node 20 o más, solo para comprobar Mermaid: `npm install` una vez en `scripts/mermaid-check/`.

Las imágenes se pueden fijar con `DOCUMENTAR_IMG_STRUCTURIZR`, `DOCUMENTAR_IMG_PLANTUML` y `DOCUMENTAR_IMG_DRAWIO`. `python3 -I scripts/doctor.py` muestra con qué versiones se probó y cuáles hay en la máquina.

## Instalar

La instalación la hace el dueño, no el agente.

```bash
# como skill del agente (por defecto ~/.claude/skills/documentar-heredado)
./instalar.sh
./instalar.sh --destino ~/.codex/skills      # otra carpeta de skills
./instalar.sh --dry-run                      # muestra qué haría, sin copiar

# o dentro de un repositorio, para usar los scripts en su CI
./instalar.sh --repo ~/repos/mi-sistema  # copia a tools/documentar-heredado/
```

El instalador verifica `MANIFEST.json` antes de copiar, **no pisa** una instalación de otra versión sin `--forzar` y deja un archivo `.instalado` con la versión y la fecha.

## Otros agentes (Codex, Cursor, Copilot, Gemini)

Las instrucciones viven en un solo archivo, `SKILL.md`. Cada agente carga su propio formato, así que el instalador escribe en el repositorio un **adaptador delgado** que contiene las reglas esenciales y manda leer `tools/documentar-heredado/SKILL.md`:

```bash
./instalar.sh --repo ~/repos/mi-sistema --agente claude,codex,cursor,copilot,gemini
./instalar.sh --repo ~/repos/mi-sistema --agente todos --dry-run   # ver qué escribiría
```

| Agente | Qué se escribe | Cómo se invoca |
|---|---|---|
| Claude Code | `.claude/skills/documentar-heredado/SKILL.md` | `/documentar-heredado` |
| Codex | `.agents/skills/documentar-heredado/SKILL.md` y un bloque en `AGENTS.md` | `$documentar-heredado` o por descripción |
| Cursor | `.cursor/rules/documentar-heredado.mdc` (se activa al tocar `docs/arquitectura/**` o por descripción) | pedirlo en el chat |
| GitHub Copilot | `.github/instructions/documentar-heredado.instructions.md` y `.github/prompts/documentar-heredado.prompt.md` | `/documentar-heredado` en el chat |
| Gemini CLI | un bloque en `GEMINI.md` y `.gemini/commands/documentar-heredado.toml` | `/documentar-heredado <sistema y capa>` |
| Otro agente | `--agente agents` escribe un bloque en `AGENTS.md`, que muchos agentes leen | pedirlo en el chat |

Los archivos compartidos (`AGENTS.md`, `GEMINI.md`) reciben un bloque entre marcas y no se pierde lo que el equipo ya tenía; los demás se refrescan al reinstalar, salvo que existan sin la marca del paquete (entonces se omiten). Los formatos de cada agente se confirmaron en su documentación el 2026-12-19 y cambian con frecuencia: si uno no carga, `python3 -I scripts/adaptadores.py <repo> <agente> --dry-run` muestra qué se escribiría. Las herramientas (`scripts/`) solo necesitan Python y Docker, no dependen del agente.

## Usar en un repositorio

1. Instalar con `--repo` (y `--agente` con los agentes que use el equipo) y hacer commit de `tools/documentar-heredado/` y de los adaptadores (queda fijada la versión junto al código).
2. Copiar `plantillas/paquete/` a `docs/arquitectura/` y completar la ficha y la matriz de aplicabilidad.
3. Dejar que el agente trabaje capa por capa (`SKILL.md`). Cada capa parte con una propuesta que el dueño corrige.
4. Antes de cada commit, el gancho de `ci/pre-commit.sh` corre las comprobaciones; en el pipeline, `ci/azure-pipelines.yml` o `ci/github-actions.yml`.

## Actualizar y versionar

- La versión está en `VERSION` y se sube con cada cambio de `CHANGELOG.md`.

- Para actualizar un sistema que ya la usa: instalar la versión nueva con `--forzar` y volver a correr las comprobaciones. Un cambio de versión mayor puede pedir migrar el paquete (el `CHANGELOG.md` lo dice).

