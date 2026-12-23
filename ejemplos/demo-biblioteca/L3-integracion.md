# L3 · Integración · Biblioteca
Sistema: Biblioteca · Capa: L3 · Ambiente: todos
Estado del documento: borrador · Revisado: 2026-12-22 por agente, sin revisión del dueño · Commit: `a1b2c3d`

## 1. Propósito y alcance
Cómo se comunican las piezas entre sí y hacia fuera, y los flujos críticos.

## 2. Resumen
- Búsquedas, préstamos y devoluciones son llamadas síncronas de la aplicación web a la API.
- Los recordatorios son una tarea aparte; el repositorio no dice quién la ejecuta.
- No hay reintento si falla el servidor de correo.

## 3. Inventario
| ID | Nombre | Tipo | Modo | Estado | Evidencia |
|---|---|---|---|---|---|
| L3-search | GET /books | operación HTTP | síncrona | verificado | `api/routes.py:9 «@bp.get("/books")»` |
| L3-loans | POST /loans | operación HTTP | síncrona | verificado | `api/routes.py:14 «@bp.post("/loans")»` |
| L3-returns | POST /admin/returns/{id} | operación HTTP | síncrona | verificado | `api/routes.py:20 «"/admin/returns/»` |
| L3-reminders | Tarea de recordatorios | tarea | asíncrona | verificado | `api/reminders.py:11 «def send_reminders»` |

## 4. Relaciones y flujos
| Desde | Hacia | Qué hace | Protocolo | Estado | Evidencia |
|---|---|---|---|---|---|
| L2-web | L3-search | Busca libros | HTTP | verificado | `web/app.tsx:7 «`${API_URL}/books?q=»` |
| L3-search | L4-book | Lee los títulos | SQL | verificado | `api/data.py:16 «SELECT id, title FROM book»` |
| L2-web | L3-loans | Pide un préstamo | HTTP | verificado | `web/app.tsx:13 «`${API_URL}/loans`»` |
| L2-web | L3-returns | Registra una devolución | HTTP | verificado | `web/app.tsx:22 «`${API_URL}/admin/returns/»` |
| L3-loans | L4-loan | Crea el préstamo | SQL | verificado | `api/data.py:20 «INSERT INTO loan»` |
| L3-returns | L4-loan | Cierra el préstamo | SQL | verificado | `api/data.py:24 «UPDATE loan»` |
| L3-reminders | L4-loan | Lee préstamos por vencer | SQL | verificado | `api/data.py:28 «SELECT reader.email»` |
| L3-reminders | L4-reader | Lee el correo | SQL | verificado | `api/data.py:28 «SELECT reader.email»` |
| L3-reminders | L4-book | Lee el título | SQL | verificado | `api/data.py:28 «SELECT reader.email»` |

**Contrato, autenticación y fallo**

| Integración | Contrato | Autenticación | Si falla |
|---|---|---|---|
| Web hacia API | No existe | Envía token; aquí no se valida | No existe |
| Tarea hacia correo | SMTP | No existe | La tarea se detiene; sin reintento |

**Datos maestros:** la base es la única fuente de lectores, libros y préstamos.

## 5. Diagramas
Flujo crítico: pedir un préstamo.

```mermaid
sequenceDiagram
    participant W as Aplicación web
    participant A as API
    participant D as Base de datos
    W->>A: POST /loans
    A->>D: INSERT INTO loan
    D-->>A: id del préstamo
    A-->>W: id del préstamo
```

Flujo crítico: enviar recordatorios.

```mermaid
sequenceDiagram
    participant J as Tarea de recordatorios
    participant D as Base de datos
    participant M as Servidor de correo
    J->>D: préstamos que vencen en dos días
    D-->>J: correo y título
    J->>M: un mensaje por préstamo
```

Leyenda: flecha continua, petición; punteada, respuesta.

## 6. Brechas y por confirmar
- **Programación:** quién ejecuta la tarea de recordatorios y cada cuánto. Sin eso no se sabe si los recordatorios salen.
- **Validación del token:** qué componente revisa el token antes de la API.

## 7. Riesgos
<!-- manual -->
Un fallo a mitad de la tarea deja parte de los lectores sin recordatorio y nada lo registra.
<!-- /manual -->

## Pie de trazabilidad
- Escrito contra el commit `a1b2c3d` (2026-12-22); ambiente consultado: ninguno.
- Fuentes: el código ficticio en [`source/`](../demo-library/source/README.md).
