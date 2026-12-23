# L1 · Función · Biblioteca
Sistema: Biblioteca · Capa: L1 · Ambiente: todos
Estado del documento: borrador · Revisado: 2026-12-22 por agente, sin revisión del dueño · Commit: `a1b2c3d`

## 1. Propósito y alcance
Qué hace la biblioteca y con quién se relaciona. Cubre la aplicación web; deja fuera el servidor y la red.

## 2. Resumen
- Los **lectores** buscan libros y piden préstamos; los **bibliotecarios** registran devoluciones.
- Envía un recordatorio por correo dos días antes de la fecha de devolución.
- El inicio de sesión pasa por un proveedor de identidad externo (por confirmar).

## 3. Inventario
| ID | Nombre | Tipo | Estado | Evidencia |
|---|---|---|---|---|
| L1-reader | Lector | persona | verificado | `api/routes.py:14 «@bp.post("/loans")»` |
| L1-librarian | Bibliotecario | persona | inferido | `api/routes.py:20 «"/admin/returns/»` |
| L1-library | Biblioteca | sistema | verificado | `api/app.py:6 «Flask("library")»` |
| L1-mail | Servidor de correo | sistema externo | verificado | `api/reminders.py:8 «SMTP_HOST =»` |
| L1-identity | Proveedor de identidad | sistema externo | por confirmar | `web/login.ts:2 «const OIDC_URL»` |

## 4. Relaciones y flujos
| Desde | Hacia | Qué hace | Protocolo | Estado | Evidencia |
|---|---|---|---|---|---|
| L1-reader | L1-library | Busca libros y pide préstamos | HTTP | verificado | `api/routes.py:9 «@bp.get("/books")»`, `api/routes.py:14 «@bp.post("/loans")»` |
| L1-librarian | L1-library | Registra devoluciones | HTTP | inferido | `api/routes.py:20 «"/admin/returns/»` |
| L1-library | L1-mail | Envía recordatorios de devolución | SMTP | verificado | `api/reminders.py:18 «server.send_message»` |
| L1-library | L1-identity | Valida el inicio de sesión | OIDC | por confirmar | `web/login.ts:5 «`${OIDC_URL}/token`»` |

## 5. Diagramas
Contexto ([fuente](workspace.dsl), [imagen](context.svg)).

![Contexto de la biblioteca](context.svg)

Leyenda: verde, persona; azul, el sistema; gris, externo; línea o borde punteado, por confirmar.

## 6. Brechas y por confirmar
- **Proveedor de identidad:** cuál es y quién lo administra. Lo puede confirmar el dueño del sistema; si se supone mal, el acceso queda documentado contra otro servicio.

## 7. Riesgos
<!-- manual -->
Nada en el repositorio describe un respaldo: perder la base dejaría los préstamos sin registro.
<!-- /manual -->

## Pie de trazabilidad
- Escrito contra el commit `a1b2c3d` (2026-12-22); ambiente consultado: ninguno.
- Fuentes: el código ficticio en [`source/`](../demo-library/source/README.md).
