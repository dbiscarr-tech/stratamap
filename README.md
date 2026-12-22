# stratamap

Método, estándar y herramientas para **documentar por capas un sistema recibido sin documentación** (o uno nuevo): función, aplicación, integración, datos, servidores y red, nube. Cada hecho lleva su evidencia y uno de cuatro estados (`verificado`, `inferido`, `por confirmar`, `propuesto`), y los diagramas siguen un estilo común.

Versión: ver `VERSION` · Cambios: `CHANGELOG.md` · Estado: **borrador**, sin aprobación institucional.

## Qué trae

| Carpeta | Contenido |
|---|---|
| `SKILL.md` | Las instrucciones del agente (`/stratamap`) |
| `references/` | Metodología por capas, estándar de documentación, reglas de diagramas, estilo visual y herramientas (qué se usa, qué se probó y por qué) |
| `scripts/` | Exportar y comprobar: ver la tabla de abajo |
| `plantillas/` | Esqueleto del paquete `docs/arquitectura-por-capas/`, `workspace.dsl` con el estilo, y estilos sueltos |
| `ci/` | Pipelines de ejemplo (Azure Pipelines, GitHub Actions y Forgejo Actions) y un gancho de pre-commit |
| `ejemplos/` | Un sistema **ficticio** con su paquete y su modelo de Structurizr, para probar sin tocar nada propio |
| `MANIFEST.json` | Huella de cada archivo; `doctor.py` la verifica |

| Script | Qué hace |
|---|---|
| `exportar_structurizr.py <carpeta>` | Valida el `workspace.dsl`, exporta JSON, Mermaid y PlantUML, renderiza SVG y corre el lint |
| `exportar_drawio.py <archivo>` | Exporta SVG con los íconos incrustados |
| `lint_diagramas.py` | 16 controles de un modelo de Structurizr y los de un diagrama de draw.io |
| `verificar_salidas.py` | SVG autocontenidos, Mermaid que parsea, forma de la imagen |
| `verificar_paquete.py <paquete> --fuente <repo>` | Estructura, IDs, estados, evidencia `archivo:línea «ancla»` y tablas legibles |
| `doctor.py` | Revisa requisitos y la integridad de lo instalado |
| `prueba_paquete.py` | Prueba que el paquete funciona, sin red y sin Docker |

## Requisitos

- Python 3.10 o más (solo biblioteca estándar).
- Docker, para exportar y renderizar (`structurizr/structurizr`, `plantuml/plantuml` y, si se usa draw.io, `rlespinasse/drawio-desktop-headless`). Los scripts corren los contenedores **sin red**: nada sale de la máquina.
- La exportación trabaja en una copia del modelo dentro de la carpeta temporal. Si tu Docker no la ve (Colima, Docker instalado con snap), indica otra con `TMPDIR=<carpeta>`.
- Node 20 o más, solo para comprobar Mermaid: `npm install` una vez en `scripts/mermaid-check/`.

Las imágenes se pueden fijar con `STRATAMAP_IMG_STRUCTURIZR`, `STRATAMAP_IMG_PLANTUML` y `STRATAMAP_IMG_DRAWIO` (los nombres `DOCUMENTAR_IMG_*` de la 0.3 siguen valiendo). `python3 -I scripts/doctor.py` muestra con qué versiones se probó y cuáles hay en la máquina.

## Instalar

La instalación la hace el dueño, no el agente.

```bash
# como skill del agente (por defecto ~/.claude/skills/stratamap)
./instalar.sh
./instalar.sh --destino ~/.codex/skills      # otra carpeta de skills
./instalar.sh --dry-run                      # muestra qué haría, sin copiar

# o dentro de un repositorio, para usar los scripts en su CI
./instalar.sh --repo ~/repos/mi-sistema  # copia a tools/stratamap/
```

El instalador verifica `MANIFEST.json` antes de copiar, **no pisa** una instalación de otra versión sin `--forzar` y deja un archivo `.instalado` con la versión y la fecha.

## Otros agentes (Codex, Cursor, Copilot, Gemini)

Las instrucciones viven en un solo archivo, `SKILL.md`. Cada agente carga su propio formato, así que el instalador escribe en el repositorio un **adaptador delgado** que contiene las reglas esenciales y manda leer `tools/stratamap/SKILL.md`:

```bash
./instalar.sh --repo ~/repos/mi-sistema --agente claude,codex,cursor,copilot,gemini
./instalar.sh --repo ~/repos/mi-sistema --agente todos --dry-run   # ver qué escribiría
```

| Agente | Qué se escribe | Cómo se invoca |
|---|---|---|
| Claude Code | `.claude/skills/stratamap/SKILL.md` | `/stratamap` |
| Codex | `.agents/skills/stratamap/SKILL.md` y un bloque en `AGENTS.md` | `$stratamap` o por descripción |
| Cursor | `.cursor/rules/stratamap.mdc` (se activa al tocar `docs/arquitectura-por-capas/**` o por descripción) | pedirlo en el chat |
| GitHub Copilot | `.github/instructions/stratamap.instructions.md` y `.github/prompts/stratamap.prompt.md` | `/stratamap` en el chat |
| Gemini CLI | un bloque en `GEMINI.md` y `.gemini/commands/stratamap.toml` | `/stratamap <sistema y capa>` |
| Otro agente | `--agente agents` escribe un bloque en `AGENTS.md`, que muchos agentes leen | pedirlo en el chat |

Los archivos compartidos (`AGENTS.md`, `GEMINI.md`) reciben un bloque entre marcas y no se pierde lo que el equipo ya tenía; los demás se refrescan al reinstalar, salvo que existan sin la marca del paquete (entonces se omiten). Los formatos de cada agente se confirmaron en su documentación el 2026-12-19 y cambian con frecuencia: si uno no carga, `python3 -I scripts/adaptadores.py <repo> <agente> --dry-run` muestra qué se escribiría. Las herramientas (`scripts/`) solo necesitan Python y Docker, no dependen del agente.

## Usar en un repositorio

1. Instalar con `--repo` (y `--agente` con los agentes que use el equipo) y hacer commit de `tools/stratamap/` y de los adaptadores (queda fijada la versión junto al código).
2. Copiar `plantillas/paquete/` a `docs/arquitectura-por-capas/` y completar la ficha y la matriz de aplicabilidad.
3. Dejar que el agente trabaje capa por capa (`SKILL.md`). Cada capa parte con una propuesta que el dueño corrige.
4. Antes de cada commit, el gancho de `ci/pre-commit.sh` corre las comprobaciones; en el pipeline, `ci/azure-pipelines.yml`, `ci/github-actions.yml` o `ci/forgejo-actions.yml`.

## Usar en un runner de CI

El runner **no escribe** la documentación: comprueba que lo escrito sigue siendo verdad. Escribir las capas lo hace una persona o un cliente de IA (en una organización que no puede sacar su código, con un modelo alojado dentro de ella).

1. Instalar en el repositorio: `bash instalar.sh --repo <repo>` (crea `tools/stratamap/`).
2. Copiar la plantilla que corresponda a `.github/workflows/`, `.forgejo/workflows/` o al pipeline de Azure: `ci/github-actions.yml`, `ci/forgejo-actions.yml` o `ci/azure-pipelines.yml`.
3. Copiar la plantilla junto con el paquete de documentación: sin paquete, todos los pull request salen en rojo. En **Azure Repos** hay que crear además una directiva de rama «Build validation» sobre la rama principal, porque ignora el disparador `pr:` del YAML; sin ella el job no corre. En cada pull request, toque o no la documentación, el job corre `verificar_paquete.py <paquete> --fuente .`, `verificar_salidas.py` y el lint de los modelos. Si el texto citado ya no está en el archivo, el PR falla. Si solo cambió de línea, avisa (`WARN P06`) y `verificar_paquete.py <paquete> --fuente . --reparar` corrige los números. No detecta código nuevo sin documentar ni un cambio de comportamiento que conserve el texto citado. Tampoco comprueba las citas escritas en los documentos (solo las del inventario), las evidencias sin ancla más allá de que la línea exista, ni un ancla que sobreviva en otra línea, por ejemplo en un comentario: avisa, y después de `--reparar` pasa sin aviso. La entrega (`entregar_en_repo.py`) no se hace mientras haya citas movidas.
4. Las plantillas de GitHub y Azure vuelven a exportar los diagramas y exigen que estén al día: piden Docker en el runner. La de Forgejo verifica sin Docker y **no comprueba** los bloques Mermaid (`--sin-mermaid`) ni que los diagramas estén al día (la reexportación viene comentada).
   El job ejecuta los scripts de `tools/stratamap/` tal como vienen en el pull request: el runner debe estar aislado y sin secretos, y un cambio en esa carpeta, en el archivo del job o en `diagramas/` (no solo en los `workspace.dsl`) se revisa a mano aunque el check esté verde.
5. Para dejar la documentación en el repositorio de un sistema ya analizado: `python3 -I tools/stratamap/scripts/entregar_en_repo.py <paquete> <repositorio>` deja una rama y un commit locales; el `push` y el PR los decide el dueño.

## Licencia

MIT, ver `LICENSE`. La copia instalada lo incluye.

## Desarrollar

El repositorio de stratamap es la fuente (lo que sigue no aplica a una copia instalada). Los cambios entran por pull request: editar, subir `VERSION` con su entrada en `CHANGELOG.md`, correr `python3 -I desarrollo/manifiesto.py` y `python3 -I scripts/prueba_paquete.py`. La prueba de extremo a extremo y sus resultados están en `desarrollo/pruebas/`.

## Actualizar y versionar

- La versión está en `VERSION` y se sube con cada cambio de `CHANGELOG.md`.

- Para actualizar un sistema que ya la usa: instalar la versión nueva con `--forzar` y volver a correr las comprobaciones. Un cambio de versión mayor puede pedir migrar el paquete (el `CHANGELOG.md` lo dice).

