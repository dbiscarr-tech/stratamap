# Languages

The tool, its guides and its messages are in English. A documentation package can be written in English (default for
new ones) or Spanish. Packages written before 1.0.0 declare no language: they are Spanish and stay valid.

The package declares it in the inventory, `"language": "en"` or `"es"` (no value means `es`); a Structurizr model
declares it in the model property `language`. Every tool accepts both vocabularies, whatever is declared; the declared
language only decides the words a tool writes.

## Folder and files

| English | Spanish |
|---|---|
| `docs/architecture-layers/` | `docs/arquitectura-por-capas/` |
| `inventory.json` | `inventario.json` |
| `L1-function.md` | `L1-funcion.md` (any `L<n>-*.md` is a layer file) |

## Inventory keys

| English | Spanish |
|---|---|
| `system` | `sistema` |
| `reviewed` | `revisado` |
| `branch` | `rama` |
| `default-branch` (model only) | `rama-por-defecto` |
| `elements` | `elementos` |
| `relations` | `relaciones` |
| `evidence` | `evidencia` |
| `status` | `estado` |
| `type` | `tipo` |
| `name` | `nombre` |
| `runs_on` | `donde` |
| `from` | `desde` |
| `to` | `hacia` |

`commit` and `id` are the same in both.

## Values and tags

| English | Spanish |
|---|---|
| `verified` | `verificado` |
| `inferred` | `inferido` |
| `unconfirmed` | `por confirmar` |
| `proposed` | `propuesto` |
| type `container` | `contenedor` |
| type `system` | `sistema` |
| tag `Unconfirmed` | `Por confirmar` |
| tag `Proposed` | `Propuesto` |
| tag `External` | `Externo` |
| tag `Files` | `Archivos` |
| tag `Queue` | `Cola` |
| tag `Database` | `Database` |

## Document words

| English | Spanish |
|---|---|
| `## L0 · System sheet` | `## L0 · Ficha del sistema` |
| `System: … · Layer: L2 · Environment: …` | `Sistema: … · Capa: L2 · Ambiente: …` |
| `Document status: … · Reviewed: DATE … · Commit: …` | `Estado del documento: … · Revisado: DATE … · Commit: …` |
| Sections: `Purpose and scope`, `Summary`, `Inventory`, `Relations and flows`, `Diagrams`, `Gaps and unconfirmed`, `Risks` | `Propósito y alcance`, `Resumen`, `Inventario`, `Relaciones y flujos`, `Diagramas`, `Brechas y por confirmar`, `Riesgos` |
| `## Traceability footer` / `- Written against commit` | `## Pie de trazabilidad` / `- Escrito contra el commit` |
| `System type: …` (`platform`) | `Tipo de sistema: …` (`plataforma`) |
| `How to integrate an external application` | `Cómo integrar una aplicación externa` |
| Matrix: `yes` / `no`, `done` / `pending` | `sí` / `no`, `hecha` / `pendiente` |
| `(N elements, M relations)` | `(N elementos, M relaciones)` |
| Ficha field `Repository` | `Repositorio` |
| Column `Runs on` | `Dónde corre` |
| `Source: deployed … · default branch … · fixes neither merged nor deployed: … · shared databases: …` | `Fuente: desplegado … · rama por defecto … · correcciones sin integrar ni desplegar: … · bases de datos compartidas: …` |
| `see findings document` | `ver el documento de hallazgos` |
| Columns `Writes`, `Reads` (L4) | `Escribe`, `Lee` |
| `No reader/writer matrix: <reason>` | `Sin matriz de lectores y escritores: <motivo>` |

## Diagram words

| English | Spanish |
|---|---|
| `Purpose:`, `Level:`, `Source:`, `Date:`, `Status:` | `Propósito:`, `Nivel:`, `Fuente:`, `Fecha:`, `Estado:` |
| `Legend` | `Leyenda` |
| `Reviewed:`, `draft` | `Revisado:`, `borrador` |
| Levels: `Landscape`, `Context`, `Containers`, `Components`, `Deployment`, `Sequence` | `Panorama`, `Contexto`, `Contenedores`, `Componentes`, `Despliegue`, `Secuencia` |

## Words that tools do not read

| English | Spanish |
|---|---|
| `layer`, `technology`, `what`, `protocol` (inventory keys) | `capa`, `tecnologia`, `que`, `protocolo` |
| `diagrams/` | `diagramas/` |
| `L2-application.md`, `L3-integration.md`, `L4-data.md`, `L5-servers-and-network.md`, `L6-cloud-and-iac.md` | `L2-aplicacion.md`, `L3-integracion.md`, `L4-datos.md`, `L5-servidores-y-red.md`, `L6-nube-e-iac.md` |

## draw.io generator input

`scripts/drawio_from_json.py` accepts English keys and values as aliases of the Spanish ones (`title`/`titulo`,
`nodes`/`nodos`, `links`/`enlaces`…); if both are given, the Spanish one wins. `"language": "en"` writes the header and
legend in English.

## Scripts and options

The English name is the real file; the Spanish one stays as a shim until 2.0, so installed pipelines keep working.

| English | Spanish (shim) |
|---|---|
| `scripts/verify_package.py` (`--source`, `--repair`) | `scripts/verificar_paquete.py` (`--fuente`, `--reparar`) |
| `scripts/verify_outputs.py` (`--no-mermaid`) | `scripts/verificar_salidas.py` (`--sin-mermaid`) |
| `scripts/export_structurizr.py` | `scripts/exportar_structurizr.py` |
| `scripts/lint_diagrams.py` | `scripts/lint_diagramas.py` |
| `scripts/export_drawio.py` | `scripts/exportar_drawio.py` |
| `scripts/drawio_from_json.py` | `scripts/drawio_desde_json.py` |
| `scripts/adapters.py` (`--agent`) | `scripts/adaptadores.py` (`--agente`) |
| `scripts/deliver_to_repo.py` (`--dest`) | `scripts/entregar_en_repo.py` (`--destino`) |
| `scripts/test_package.py` | `scripts/prueba_paquete.py` |
| `install.sh` (`--agent`, `--force`, `--dest`) | `instalar.sh` (`--agente`, `--forzar`, `--destino`) |

Rule ids (P01, V01, D03, S13…) do not change.
