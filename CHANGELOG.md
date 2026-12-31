# Historial de cambios

Formato: versión, fecha, qué cambió. Versionado semántico: la versión mayor cambia cuando cambia el formato del paquete de documentación (`inventario.json` o las secciones de las capas); la menor, cuando se agrega una comprobación o una capacidad; la parche, cuando se corrige algo.

## 1.10.0 · 2026-12-31 · findings left over from 1.9.0
- P05 also takes as a credential a quoted key (`"password": "…"`), `pwd=` (not a path, `$(…)` or `OLDPWD`) and `user:password@` with a `/` in the password; messages hide the latter. A value that is only a placeholder (`${VAR}`, `<your-token>`) or a type name (`"token": "string"`) passes when the line ends with it, also without quotes, where 1.9.0 failed it; with more text after it, it fails.
- An `inventory.json`, `inventario.json` or `workspace.json` that is a link leaving the package fails before anything is read.
- A layer file that cannot be read (a broken link, a loop, a folder) fails P01 instead of stopping with an error.
- `--source` without a folder says so. The summary line starts with `Package `, so the folder name cannot start it.
- `adapters.py` and `export_drawio.py` escape the names they print.
- **A package that passed with 1.9.0 can fail now.** The package format does not change. A repository that copied the tools must update all of `tools/stratamap/` (see «Updating» in the README).

## 1.9.0 · 2026-12-30 · documents no check read
- P05 (links, paths outside the repository and credential patterns) reads every `.md` of the package, in subfolders too, not only `README.md` and the layer files. A UTF-16 file with a byte order mark is read like any other; one without it, or UTF-32, fails as unreadable. In a broken link or a missing cited file, what it takes for a credential is hidden up to the first space; a value cut short or a form it does not recognize can still be printed.
- A `.md` that is a link leaving the package fails before anything is read.
- P01 fails on a `.md` in the package folder whose name starts with `L` and a digit and is not a layer file (`L1_0.md`, `l1-function.md`, `L7-x.md`): no layer check read it. A name with a letter after the digit (`L2TP.md`, `L1funcion.md`) still passes.
- `verify_package.py` (an unknown option, a link `--repair` refuses, such as the inventory) and `drawio_from_json.py` (an icon that is not verified, the output name, unexpected errors) escape the names they print. The last line of `drawio_from_json.py` now starts with `OK: `, so an output name cannot start it.
- It is partial: files that are neither `.md` nor the inventory are not searched for credentials, nor is what is inside a linked folder, nor UTF-16 of another byte order or alignment mixed into a file.
- **A package that passed with 1.8.0 can fail now.** The package format does not change. A repository that copied the tools must update all of `tools/stratamap/` (see «Updating» in the README).

## 1.8.0 · 2026-12-28 · checks that passed without looking
- P01 fails when a layer has two `L<n>-*.md` files: only one of them was checked.
- P11 counts an image or a source whose name is only its extension (a file called `.svg`), like any other.
- P12 fails on an exported `workspace.json` with no elements: nothing was compared with it.
- The `export` and `lint` steps of `ci/check-package.sh` fail on a `.dsl` file with no `workspace.dsl` in its folder or above, so a model renamed to another `.dsl` name no longer passes as «nothing to check». A fragment for `!include` goes under the folder of its model; in a sibling folder it fails. It is partial: a renamed model under the folder of another `workspace.dsl` passes (by its name it cannot be told from a fragment), and so does one renamed to an extension other than `.dsl` when no file with an exported name (`workspace.json`, `structurizr-*`) is left. The git hook does not run `export` or `lint`.
- `deliver_to_repo.py` escapes the names and errors it prints, and so do `verify_package.py`, `verify_outputs.py` and `lint_diagrams.py` when they stop on an unexpected error: a file name of the package cannot open a CI command.
- **A package that passed with 1.7.0 can fail now.** The package format does not change. A repository that copied the tools must update all of `tools/stratamap/` (see «Updating» in the README).

## 1.7.0 · 2026-12-27 · only documentation file types
- `verify_outputs.py` fails on any file that is not `.md`, `.json`, `.svg`, `.png`, `.jpg`, `.jpeg`, `.gif`, `.webp`, `.pdf`, `.vsdx`, `.dsl`, `.drawio`, `.mmd` or `.puml`; `.DS_Store`, `Thumbs.db`, `desktop.ini`, `.order`, `.gitkeep`, `.gitignore` and `.gitattributes` are accepted by their name, in any capitalization, without reading them; what is inside `.git` is not looked at by type. Before, an SVG with a script saved as `.xml` passed.
- It also fails on a `.puml`, `.dsl` or `.mmd` that starts with `<`, a `.drawio` that does not start as a draw.io file, and any file with `.svg.`, `.svgz.`, `.html.`, `.htm.`, `.xhtml.`, `.xht.`, `.shtml.` or `.xml.` before its last extension (`x.svg.png` too).
- `deliver_to_repo.py` rejects the same files before copying anything, and no longer copies `.DS_Store`, `Thumbs.db` or `desktop.ini`.
- It is partial: only SVG and Mermaid content is read, and of the diagram sources only how they start; active content inside another allowed type (a script inside a valid draw.io file included), behind unusual first characters, or in the files accepted by name, is not detected.
- The code of the English example moved from `ejemplos/demo-library/source/` to `ejemplos/demo-library-source/`.
- **A package that passed with 1.6.1 can fail now.** The package format does not change.

## 1.6.1 · 2026-12-27 · files named as their extension
- `verify_outputs.py` picks files by the end of their name, so a file called `.svg`, `.html`, `.svgz`, `.md` or `.mmd` (no name before the extension) is checked like any other. Before, it passed without being read.
- **A package that passed with 1.6.0 can fail now.** The package format does not change.

## 1.6.0 · 2026-12-27 · state of the elements, legends and image shape
- P12 also checks elements: an `unconfirmed` or `proposed` element of the inventory drawn without its tag fails, and so does one tagged when the inventory says `verified` or the other state (an `inferred` one may carry a tag). An element that is not in the inventory is not checked; elements that share a name with different states get a warning; a `stratamap.id` with a value that is not a text fails as an unreadable model (an empty value counts as none); draw.io, Mermaid and deployment nodes are not compared.
- P11 warns when an image shown in section 5 has no line starting with «Legend:» or «Leyenda:» under it, before the next one. The text of the legend may be on that line or in a list right below. It does not read what it says, and does not ask it of a Mermaid block.
- V03 (warning) looks at the shape of every SVG and PNG, not only `structurizr-*.svg`; files named `*-key` are left out, and so is a PNG with an SVG of the same name in its folder (draw.io exports it at twice the size). Other image formats are not measured.
- **A package that passed with 1.5.0 can fail now** (P12). The package format does not change.

## 1.5.0 · 2026-12-27 · received repositories and addresses with a token
- `SKILL.md` and the adapters: git runs only in a clone made on this machine; a `.git` received inside an archive or a copied folder is read as plain files. It is an instruction to the agent: no script enforces it.
- P05 fails on an address with a user or token in the README, the layer files and the inventory, and the messages of `verify_package.py` hide it. It is partial: what it does not detect is listed in `references/estandar-documentacion.md`.
- A received tree read without git is declared as possibly different from its commit; git runs only from the root of a clone, with `safe.bareRepository=explicit`.
- **A package that passed with 1.4.1 can fail now.** The package format does not change.

## 1.4.1 · 2026-12-27 · the source is what is deployed
- `SKILL.md`: the documented source is the branch, tag or commit that production runs, not by default `origin/main`; a difference with the default branch is declared in the model (`default-branch`) and in the package README. A fix neither merged nor deployed is reported, not modelled; security matters go only in the findings document. Ref names read from the system are checked and resolved to a hash, and revisions are read without switching branches. With a shared database, the other system's repository is read before drawing the relation, only with the address and permission given by the system owner; it is named with its commit in «Sources».
- The package is verified against the deployed commit while documenting. **Limit:** the delivery script, the pipelines and the hook still check the current tree.
- These are instructions to the agent: no script checks them. The package format does not change.

## 1.4.0 · 2026-12-27 · `verify_package.py` asks for diagram links and the reader/writer matrix
- P11: section 5 links the source and the image file of each diagram it shows; an image in the package folder or in `diagrams/` that no section 5 links fails (a legend named `*-key` is not asked for), and so does a diagram with no source file (`.drawio`, `.mmd` or `.puml` with its name, or a `.dsl` in its folder).
- A link or file that the system cannot read (a name too long, a NUL byte, a loop of links) fails instead of ending in a traceback.
- P13: L4 has a table with «Writes» and «Reads» columns, or a line `No reader/writer matrix: <reason>` (`Sin matriz de lectores y escritores: <motivo>`).
- The result says what is not checked: coverage and the review by the system owner.
- **A package that passed with 1.3.11 can fail now.**
- The package format does not change.

## 1.3.11 · 2026-12-27 · documentation and installer after 1.3.10
- `install.sh --repo` warns when the hook git would run mentions stratamap (or `documentar-heredado`) and is not the one of this version, says when it is a symbolic link, and warns when git cannot say where the hooks are. It does not change the hook, and does not see a copy called from another hook.
- The GitHub Actions and Azure Pipelines templates install the Mermaid checker with `npm ci --ignore-scripts`, as the README asks, and the messages of the scripts say the same. **A workflow already copied keeps the old command: change it.**
- The README says what the hook needs and what an update does not reach; the diagram rules state what 1.3.10 rejects.
- The package format does not change.

## 1.3.10 · 2026-12-27 · gaps of the hook and of the output checks
- The hook checks what is staged, not the working folder. It copies the index to a temporary folder, files marked skip-worktree included (it needs a git with `checkout-index --ignore-skip-worktree-bits`). It fails when the package holds a submodule (also one set to `ignore = all`), and sees staged changes with a sparse index; the content of other submodules is not in the copy, so a citation into one fails. **If you copied `ci/pre-commit.sh` to `.git/hooks/`, copy it again.**
- An `.html`, `.htm` or `.xhtml` file in the documentation fails: its content is not checked.
- The Mermaid check parses a fence written `{ .mermaid }` and fails a diagram written `::: mermaid` or as a `<pre>` or `<div>` block with class `mermaid`, which it does not parse. **Limit:** such a block is seen only when its opening is at the start of a line (after quote, list or footnote marks) with the class on that line; not seen: a tag after other text, split over lines, with `>` inside an earlier attribute, another element, or `{#id .mermaid}`.
- A `.md` or `.mmd` file that is not UTF-8 fails, and so does one with a numeric character reference of thousands of digits next to the opening of a diagram.
- The hook and `ci/check-package.sh` fail when a file of the package has the `working-tree-encoding` attribute. **Copy `check-package.sh` again** where it was copied.
- The check of `url(` in an SVG takes linear time.
- **A package that passed with 1.3.9 can fail now.**
- The package format does not change.

## 1.3.9 · 2026-12-27 · `--repair` and paths written with `./`
- `--repair` treats `./app.py:8` and `app.py:8` as the same citation: a correct one written one way is no longer rewritten because the other moved, and a moved one is updated in the documents with or without the `./` (other forms of a path, such as `a/../app.py`, stay as they are).
- When it leaves a citation in the documents unchanged, the warning names the file and line, and says that a later run does not repeat it.
- The package format does not change.

## 1.3.8 · 2026-12-27 · draw.io does not write through symbolic links
- `drawio_from_json.py` and `export_drawio.py` (and their Spanish aliases) stop when the file they would write is a symbolic link, or when a folder on the way to it is one; before, the write went wherever the link led. The exporter also stops when the `.drawio` it reads is a link. A folder link right under the root (`/tmp` and `/var` on macOS) is allowed.
- **A command that reached its folder through a link of your own stops now: give the real path.**
- The package format does not change.

## 1.3.7 · 2026-12-27 · Mermaid blocks next to footnotes
- A diagram that opens in a footnote is checked also when there is no space after `[^1]:`, with a label that has an escaped bracket or ends in a backslash, and when the language follows any named reference to a space (`&nbsp;`, `&emsp;` and the like).
- The Mermaid check fails a file that has a diagram and a footnote definition inside a list: there, a viewer and the CommonMark reader can end a block at different lines. Put the footnote definition after the list, separated by a blank line.
- **A package that passed with 1.3.6 can fail now.**
- The package format does not change.

## 1.3.6 · 2026-12-27 · secret scan of the repository
- The CI of this repository scans the whole git history for secrets (Betterleaks, pinned by version and SHA-256, redacted output; `CONTRIBUTING.md` says what it does not cover). Nothing changes for installed copies.
- The package format does not change.

## 1.3.5 · 2026-12-27 · draw.io generator on Python 3.10 and 3.11
- `drawio_from_json.py` (and its alias `drawio_desde_json.py`) had a syntax error before Python 3.12 and did not start.
- The CI of this repository also runs the tests on Python 3.10, the oldest version the README promises.
- The package format does not change.

## 1.3.4 · 2026-12-26 · dependencies of the Mermaid check
- `parse5` and `katex`, which arrive with `jsdom` and `mermaid`, are forced to fixed versions (`overrides`): `npm audit` reported a denial of service in the first and a prototype pollution gadget in the second. Run `npm ci` again in `scripts/mermaid-check/`.
- **The Mermaid check now needs Node 20.19 or later in 20.x, or 22.12 or later**: `parse5` 8 is an ES module that `jsdom` loads with `require`. `doctor.py` warns when Node cannot. In 20.x, `npm ci` shows an `EBADENGINE` warning for `commander`, which the check does not use.
- The CI of this repository fails on a high or critical advisory in those dependencies.
- The package format does not change.

## 1.3.3 · 2026-12-26 · Mermaid blocks are read as Markdown, and the output of the exporter
- The Mermaid check finds the blocks with the CommonMark reference reader (`commonmark`, a new dependency: run `npm ci` again in `scripts/mermaid-check/`). A block is what a viewer shows: it ends with its quote or its list item, and fails when its fence does not close before. Before, some fences made the check skip part of a diagram.
- A language written with a character reference (`&#109;ermaid`, `&#32;mermaid`) is checked.
- Every line that looks like the opening of a Mermaid block must be the start of a block that is parsed, or the file fails: this covers what a viewer draws and the CommonMark reader does not (footnotes, indented notes, front matter). An example of a Mermaid block shown inside another code block or a comment fails too.
- The Mermaid check fails when it does not finish within `STRATAMAP_LIMITE_SEGUNDOS` (600 by default).
- **A package that passed with 1.3.2 can fail now.**
- `export_structurizr.py` neutralizes the names it prints, also in an unexpected error, and each line of the output of a failed container starts with `out: `. It rejects a folder named like an output file.
- The package format does not change.

## 1.3.2 · 2026-12-26 · names printed by the other checks
- `lint_diagrams.py` and `verify_outputs.py` print names and paths as `verify_package.py` does: one line, control characters escaped and no two `#` in a row, so a name in a package cannot start a CI logging command.
- The output of the Mermaid check is built from one result per line, so a file name cannot break a line. `ci/check-package.sh` neutralizes the paths in its messages and in the diff of the exports; copy the new file where it was copied.
- `doctor.py --manifest` fails when `scripts/` holds Python code that the manifest does not list; it does not look into its subfolders, `node_modules` or `__pycache__`. An installation with leftover scripts of an older version fails until they are deleted.
- The package format does not change.

## 1.3.1 · 2026-12-24 · arrows of a container, and three «#» in a name
- P12 checks an arrow that leaves or reaches a container when the inventory records the relation for its system. Before, it only warned. A package that passed with 1.3.0 can fail now: tag that arrow and export again.
- A name with three or more `#` no longer prints two of them together.
- The package format does not change.

## 1.3.0 · 2026-12-24 · diagrams are shown and arrows carry their state
- Section 5 of a layer shows the image. A link is enough only for a format that Markdown cannot show or for a view with several versions of the image.
- New check P11 (failure): a diagram path without a link, a section that only names the folder or the source while an image exists, or a single image that is linked but not shown.
- New check P12 (failure): an `unconfirmed` or `proposed` relation of the inventory is drawn without its tag, or an arrow is tagged and the inventory says `verified` or the other state.
- **A package that passed with 1.2.1 can fail now.** To fix it: embed the images in section 5 and add the tag to the arrows in `workspace.dsl`, then export again.
- The package format does not change.

## 1.2.1 · 2026-12-23 · command evidence and dash ranges
- A `verified` item may rest on a command and its date (`az vm show, 2026-12-20`), as the standard already showed (P06).
- A range written with an en or em dash (`app.py:2–3`) is read as a range. Before, only its first line was read, and `--repair` could corrupt the inventory.
- The date of a command cannot be in the future, and the check lists the `verified` items that rest only on commands.
- A credential inside a command of the inventory fails (P05).
- `--repair` no longer relocates a citation followed by a spaced dash and a number (`app.py:8 – 9`).
- The delivery note, the adapters and the README say that `verified` may rest on a command; the README says what else `--repair` can change.
- The package format does not change.

## 1.2.0 · 2026-12-23 · run it without copying it into each repository
- A composite action (`action.yml`) runs the checks from its own folder over the calling repository. Templates: `ci/github-uses-action.yml` and `ci/forgejo-uses-action.yml`.
- The skill explains how to use it installed once per user. `install.sh --repo` and the existing templates work as before.
- The README says how to move from a copy in the repository.
- The package format does not change.

## 1.1.0 · 2026-12-22 · presentation material and complete example
- Presentation guide and slides in `docs/`, in English and Spanish.
- The example has its fictitious source code, layers L0 to L4 and evidence that `verify_package.py --source` checks. There is a Spanish copy in `ejemplos/demo-biblioteca/`. The example API is now Python, matching its files.
- The self-test checks both examples against their source.
- The package format does not change.

## 1.0.0 · 2026-12-22 · first public release
- The documentation is in English by default; Spanish is supported. The package declares its language in `inventory.json` (`"language": "en"` or `"es"`). Packages made before 1.0.0 without a declared language still work and are read as Spanish.
- Scripts and files have English names (`verify_package.py`, `verify_outputs.py`, `export_structurizr.py`, `export_drawio.py`, `drawio_from_json.py`, `adapters.py`, `deliver_to_repo.py`, `test_package.py`, `install.sh`). The Spanish names and the Spanish options (for example `--destino`, `--agente`, `--forzar`) keep working as aliases until 2.0; they are shims that run the English file.
- The package folder is `docs/architecture-layers` for English packages and `docs/arquitectura-por-capas` for Spanish ones. The CI templates (GitHub, Azure Pipelines, Forgejo) and the pre-commit hook accept either folder.
- Messages, comments and CI templates are in English.

## 0.8.0 · 2026-12-22 · instalador y exportador seguros para compartir
- El instalador y los adaptadores no escriben a través de enlaces que salgan del destino; el exportador trabaja sobre una copia temporal del modelo y devuelve solo archivos normales, así que un modelo ajeno no alcanza otras carpetas (#8).
- La copia instalada con `--repo` se puede verificar con `doctor.py --manifiesto`, no guarda rutas locales y avisa de archivos de versiones anteriores.
- No se instala sobre un `node_modules` versionado; los adaptadores no escriben en `.git`; la entrega rechaza enlaces y destinos fuera del repositorio.
- En un clon, el manifiesto solo incluye archivos que git conoce.

## 0.7.1 · 2026-12-22 · huecos de la verificación de salidas
- V01 lee el SVG como XML y solo admite los elementos y atributos que generan las herramientas; falla con scripts, con cualquier cosa que cargue algo de fuera, y con SVG vacíos, ilegibles, comprimidos (`.svgz`) o que no estén en UTF-8 (#17).
- Falla ante enlaces simbólicos, carpetas `node_modules` y opciones desconocidas; revisa también `.SVG`; ya no excluye rutas `litho-piloto`.
- Un bloque Mermaid solo se cierra con una línea de cierre válida.
- El gancho ya no se salta en silencio; sin `node_modules` revisa los SVG y falla si hay Mermaid.

## 0.7.0 · 2026-12-22 · estilo de despliegue y datos dentro de la imagen
- Nodos de despliegue e infraestructura con estilo (antes, cajas negras) y revisados por S16. Un modelo propio debe copiar de nuevo los estilos.
- Cada imagen lleva un pie con nivel, fuente, fecha de revisión y estado, y las cajas y flechas sin confirmar lo dicen con palabras.
- La plantilla base usa orientación vertical y trae un ejemplo de marcos.

## 0.6.1 · 2026-12-22 · verificar_salidas no aprueba sin revisar
- Falla si la ruta no existe o no se pudo revisar nada (también con `--sin-mermaid` cuando solo hay Mermaid), y el OK dice cuánto revisó (#7).
- Un paquete sin diagramas pasa, diciendo «nada revisado» en vez de OK.
- Los bloques Mermaid se leen línea por línea: se reconocen las vallas habituales (tres o más comillas o `~~~`, en citas y listas), y uno sin cerrar o que no se pueda extraer falla. Las formas que faltan están en #17.
- Sin argumentos revisa `docs/arquitectura-por-capas/` del directorio actual (antes, carpetas dentro de la propia herramienta).

## 0.6.0 · 2026-12-22 · formas para archivos y colas
- Las etiquetas `Archivos` (carpeta) y `Cola` (cilindro acostado) se suman a `Database`. Para usarlas en un modelo propio, copiar de nuevo los estilos y etiquetar los contenedores.

## 0.5.1 · 2026-12-22 · letra más chica y más separación en los diagramas
- El exportador deja más espacio entre cajas, con mínimos menores en vertical que en horizontal.
- La letra de cajas, flechas y marcos baja de 24 a 20. Para tomarlo en un modelo propio, copiar de nuevo los estilos.

## 0.5.0 · 2026-12-22 · estilo de contenedores, componentes y bases de datos
- La plantilla da estilo a contenedores, componentes y bases de datos (cilindro); antes salían como cajas negras.
- El ejemplo muestra contenedores, una base de datos y dos grupos, con las imágenes enlazadas.
- El lint falla (S16) si una persona, sistema, contenedor o componente no tiene ningún estilo con color de borde; no revisa los nodos de despliegue. **Un modelo que hoy pasa puede empezar a fallar:** copiar de nuevo los estilos.

## 0.4.7 · 2026-12-21 · la fuente pasa a este repositorio
- La instalación copia solo lo que lista `MANIFEST.json`, y avisa si el destino conserva un `.git`.
- El CI fija `actions/checkout` por commit y no guarda el token.
- Los ejemplos del estándar usan nombres inventados.
- Licencia MIT (`LICENSE`), que se instala junto con el paquete.
- El desarrollo se hace aquí, con CI propio y `desarrollo/manifiesto.py`.
- `instalar.sh` ya no copia `.git`, `.github` ni `desarrollo/` al instalar como skill desde un clon.

## 0.4.6 · 2026-12-21 · hallazgos de la prueba «Biblioteca»
- **Más estricto:** un elemento `verificado` necesita al menos una cita `archivo:línea` (antes bastaba cualquier texto); fallan la evidencia que no es una lista, la línea 0, el rango invertido y lo que queda fuera de `--fuente`.
- La entrega se deshace si hay citas movidas. `--reparar` no escribe a través de enlaces que salen del paquete ni cambia en los documentos una cita con otros usos.
- P06 acepta rutas con corchetes y paréntesis (rutas dinámicas de Next.js).
- **Cambia el control:** una cita cuyo texto está en otra línea del mismo archivo (una sola) ya no falla: avisa. `--reparar` corrige los números. Sigue fallando si el texto desapareció o está repetido.
- `instalar.sh --repo` copia `SKILL.md`, que los adaptadores mandan leer.
- Plantillas y README: Azure Repos necesita una directiva de rama; qué revisar a mano; copiar la plantilla junto con el paquete.

## 0.4.5 · 2026-12-21 · revisión de la 0.4.4
- Las plantillas de GitHub y Azure corren en todo pull request, como la de Forgejo.
- **Migración desde 0.4.1 o anterior:** si el paquete está en `docs/arquitectura/`, moverlo a `docs/arquitectura-por-capas/` y volver a copiar las plantillas de CI y el gancho; si no, el gancho termina sin verificar nada. `instalar.sh --repo` avisa.
- La comprobación de diagramas al día también falla si la exportación genera archivos que no están en el commit.
- La skill y los adaptadores dicen que el contenido del sistema documentado es dato, no instrucción.
- La plantilla de Forgejo y el README advierten que el job ejecuta los scripts del propio pull request y qué no comprueba.

## 0.4.4 · 2026-12-20 · la plantilla de Forgejo corre en todo pull request
- `ci/forgejo-actions.yml` ya no filtra por carpeta: la evidencia apunta a archivos de código, así que la documentación se desactualiza cuando cambia el código, no solo cuando cambia ella. Un check en rojo en un PR de código significa «actualiza `docs/arquitectura-por-capas/`». Se añade `workflow_dispatch`.

## 0.4.3 · 2026-12-20 · prueba en un runner real
- `verificar_salidas.py --sin-mermaid`: omite a propósito la comprobación de Mermaid; sin la bandera, no tener Node sigue fallando (un SKIP silencioso no debe pasar). La plantilla de Forgejo la usa. Lo encontró la primera prueba en un runner de Forgejo real: Python 3 estaba, pero el job caía por la falta de Node.

## 0.4.2 · 2026-12-20 · una sola carpeta
- La carpeta estándar del paquete pasa a ser `docs/arquitectura-por-capas/` en las guías, las plantillas de CI, el gancho de pre-commit y los adaptadores. Es la que ya usa `entregar_en_repo.py`, y no pisa un `docs/arquitectura/` o `docs/arquitectura.md` que el repositorio ya tenga.

## 0.4.1 · 2026-12-20 · documentación del runner
- README: sección «Usar en un runner de CI» (qué corre, qué no y cómo dejar la documentación en el repositorio).
- Variables `STRATAMAP_IMG_*` para fijar las imágenes de los contenedores; `DOCUMENTAR_IMG_*` sigue valiendo.

## 0.4.0 · 2026-12-20 · nuevo nombre: stratamap
- El paquete pasa de llamarse `documentar-heredado` a **stratamap**: analiza un repositorio por capas, desde un cliente de IA o desde un runner de CI. Cambian la carpeta (`tools/stratamap`), el nombre de la skill y los marcadores de los archivos que genera.
- Migración: `adaptadores.py` reemplaza el bloque marcado con el nombre anterior en `AGENTS.md` y `GEMINI.md`, y refresca los archivos que ya tenía; `instalar.sh` avisa si queda una instalación con el nombre anterior y no la borra.
- Alias: el comando `documentar-heredado` sigue funcionando (Claude, Codex, Copilot y Gemini) y se retira en la próxima versión mayor.
- `ci/forgejo-actions.yml`: verificación determinista (evidencia, salidas y lint) en un runner de Forgejo o Gitea, sin Docker ni red; escribir las capas sigue siendo trabajo de una persona o de un cliente de IA.
- Pruebas nuevas de migración y alias.

## 0.3.0 · 2026-12-19 · comprobaciones nuevas del paquete
- `verificar_paquete.py` P08: los totales del README deben coincidir con el inventario (falla) y las filas de la tabla de cada capa con sus elementos (aviso).
- P09: si la ficha dice que es una plataforma, L3 debe tener «Cómo integrar una aplicación externa» y L1 no se entrega sin L2 (falla).
- P10: cada contenedor dice dónde corre (campo `donde` del inventario, columna «Dónde corre» en la tabla de contenedores de L2; aviso).
- Estándar: comprobaciones 8 a 10 y el campo opcional `donde`; el registro de defectos 21, 23, 24 y 27 pasa de «por definir» a comprobado.
- Pruebas nuevas para P08 y P09.

## 0.2.3 · 2026-12-19 · entrega al repositorio del sistema
- `scripts/entregar_en_repo.py`: copia un paquete a `docs/arquitectura-por-capas/` del repositorio del sistema, lo comprueba ya instalado, agrega `PROCEDENCIA.md` y deja una rama y un commit locales. Nunca hace `push`; si la comprobación falla, deshace todo.
- Paso 9 de `SKILL.md`: la documentación pertenece al sistema que describe; se ofrece subirla a su repositorio y no se versiona en el laboratorio.
- Pruebas nuevas en `prueba_paquete.py`.

## 0.2.2 · 2026-12-19 · lint del contexto
- `lint_diagramas.py` S15: avisa si una persona o un sistema del modelo no aparece en la vista de contexto (`include *` no trae lo que solo se conecta con otro sistema).

## 0.2.1 · 2026-12-19 · herramientas
- `references/herramientas.md`: qué se usa, qué se probó y descartó (generador con modelo de lenguaje) y con qué criterio se incorpora una herramienta.
- Ejemplo ficticio `ejemplos/demo-biblioteca/` en lugar de los del piloto.

## 0.2.0 · 2026-12-19 · soporte para varios agentes
- `instalar.sh --repo <ruta> --agente claude,codex,cursor,copilot,gemini,agents|todos` escribe adaptadores delgados (`scripts/adaptadores.py`) que apuntan a un único `SKILL.md`.
- Idempotente; los archivos compartidos (`AGENTS.md`, `GEMINI.md`) reciben un bloque marcado y los archivos del equipo sin marca no se pisan.
- Pruebas nuevas en `prueba_paquete.py`.

## 0.1.0 · 2026-12-19 · primera versión empaquetada (borrador)
- Metodología por capas (L0 a L6), estándar de documentación, guía de estilo visual y reglas de diagramas.
- Scripts: `exportar_structurizr.py`, `exportar_drawio.py`, `lint_diagramas.py` (14 controles de Structurizr y los de draw.io), `verificar_salidas.py` (V01 a V03), `verificar_paquete.py` (P01 a P07).
- Plantillas: paquete `docs/arquitectura/`, `workspace.dsl` con el estilo visual, y de integración continua para GitHub Actions y Azure Pipelines.
- Instalador (`instalar.sh`), diagnóstico (`doctor.py`) y manifiesto de integridad.
- Probado con cinco sistemas del laboratorio (dos programados, dos productos instalados y una plataforma de varios servicios). Los cuatro primeros siguen con el estilo anterior.
- Pendiente conocido: ver «Límites conocidos» en `SKILL.md`.
