# L4 · Datos · Biblioteca
Sistema: Biblioteca · Capa: L4 · Ambiente: todos
Estado del documento: borrador · Revisado: 2026-12-22 por agente, sin revisión del dueño · Commit: `a1b2c3d`

## 1. Propósito y alcance
Dónde viven los datos y quién los lee o escribe. Solo metadatos, nunca valores.

## 2. Resumen
- Una base PostgreSQL con tres tablas; la versión, el tamaño y el responsable no están en el repositorio.
- `reader` y `loan` tienen datos personales.
- Retención y respaldo: No existe en el repositorio.

## 3. Inventario
| ID | Nombre | Tipo | Clase de datos | Estado | Evidencia |
|---|---|---|---|---|---|
| L4-reader | reader | tabla | personales | verificado | `db/schema.sql:1 «CREATE TABLE reader»` |
| L4-book | book | tabla | públicos | verificado | `db/schema.sql:7 «CREATE TABLE book»` |
| L4-loan | loan | tabla | personales | verificado | `db/schema.sql:12 «CREATE TABLE loan»` |

## 4. Relaciones y flujos
| Desde | Hacia | Qué hace | Protocolo | Estado | Evidencia |
|---|---|---|---|---|---|
| L3-search | L4-book | Lee los títulos | SQL | verificado | `api/data.py:16 «SELECT id, title FROM book»` |
| L3-loans | L4-loan | Crea el préstamo | SQL | verificado | `api/data.py:20 «INSERT INTO loan»` |
| L3-returns | L4-loan | Cierra el préstamo | SQL | verificado | `api/data.py:24 «UPDATE loan»` |
| L3-reminders | L4-loan | Lee préstamos por vencer | SQL | verificado | `api/data.py:28 «SELECT reader.email»` |
| L3-reminders | L4-reader | Lee el correo | SQL | verificado | `api/data.py:28 «SELECT reader.email»` |
| L3-reminders | L4-book | Lee el título | SQL | verificado | `api/data.py:28 «SELECT reader.email»` |

**Quién lee y escribe**

| Tabla | Escribe | Lee | Retención | Respaldo |
|---|---|---|---|---|
| `reader` | No existe | Tarea de recordatorios | No existe | No existe |
| `book` | No existe | API, Tarea de recordatorios | No existe | No existe |
| `loan` | API | Tarea de recordatorios | No existe | No existe |

## 5. Diagramas
Sin diagrama: con menos de 8 tablas relacionadas basta la tabla.

## 6. Brechas y por confirmar
- **Quién crea lectores y libros:** nada en este repositorio los escribe; puede hacerlo otro sistema o una carga manual.

## 7. Riesgos
<!-- manual -->
Datos personales sin regla de retención: confirmar cuánto tiempo se guardan los préstamos.
<!-- /manual -->

## Pie de trazabilidad
- Escrito contra el commit `a1b2c3d` (2026-12-22); ambiente consultado: ninguno.
- Fuentes: el código ficticio en [`source/`](../demo-library/source/README.md).
