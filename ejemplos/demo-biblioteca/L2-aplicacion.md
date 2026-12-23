# L2 · Aplicación · Biblioteca
Sistema: Biblioteca · Capa: L2 · Ambiente: todos
Estado del documento: borrador · Revisado: 2026-12-22 por agente, sin revisión del dueño · Commit: `a1b2c3d`

## 1. Propósito y alcance
Qué piezas de software forman la biblioteca.

## 2. Resumen
- Una aplicación web, una API y una base de datos.

## 3. Inventario
| ID | Nombre | Dónde corre | Tecnología | Estado | Evidencia |
|---|---|---|---|---|---|
| L2-web | Aplicación web | No está en el repositorio | TypeScript | verificado | `web/app.tsx:6 «function searchBooks»` |
| L2-api | API | No está en el repositorio | Python, Flask | verificado | `api/app.py:6 «Flask("library")»` |
| L2-database | Base de datos | No está en el repositorio | PostgreSQL | verificado | `db/schema.sql:12 «CREATE TABLE loan»` |

## 4. Relaciones y flujos
| Desde | Hacia | Qué hace | Protocolo | Estado | Evidencia |
|---|---|---|---|---|---|
| L1-reader | L2-web | Pide préstamos | HTTP | verificado | `web/app.tsx:11 «function requestLoan»` |
| L1-librarian | L2-web | Registra devoluciones | HTTP | inferido | `web/app.tsx:20 «function recordReturn»` |
| L2-web | L2-api | Envía las operaciones | JSON, HTTP | verificado | `web/app.tsx:13 «`${API_URL}/loans`»` |
| L2-api | L2-database | Lee y escribe préstamos | SQL | verificado | `api/data.py:10 «psycopg.connect»` |
| L2-api | L1-mail | Envía recordatorios de devolución | SMTP | verificado | `api/reminders.py:18 «server.send_message»` |
| L2-web | L1-identity | Valida el acceso | OIDC | por confirmar | `web/login.ts:5 «`${OIDC_URL}/token`»` |

## 5. Diagramas
Contenedores ([fuente](workspace.dsl), [imagen](containers.svg)).

![Contenedores de la biblioteca](containers.svg)

Leyenda: verde, persona; azul, propio; gris, externo; cilindro, base de datos; línea o borde punteado, por confirmar.

## 6. Brechas y por confirmar
- **Despliegue:** dónde corren los dos servicios no está en el repositorio; lo puede confirmar el equipo de operación.

## 7. Riesgos
<!-- manual -->
La API toma el usuario de un encabezado de la petición y este repositorio no valida ningún token. Falta confirmar qué hay delante de ella.
<!-- /manual -->

## Pie de trazabilidad
- Escrito contra el commit `a1b2c3d` (2026-12-22); ambiente consultado: ninguno.
- Fuentes: el código ficticio en [`source/`](../demo-library/source/README.md).
