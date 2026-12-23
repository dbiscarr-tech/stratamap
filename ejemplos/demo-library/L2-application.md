# L2 · Application · Library
System: Library · Layer: L2 · Environment: all
Document status: draft · Reviewed: 2026-12-19 by agent, no owner review · Commit: `a1b2c3d`

## 1. Purpose and scope
Which software pieces make up the library.

## 2. Summary
- A web application, an API and a database.

## 3. Inventory

| ID | Name | Type | Runs on | Status | Evidence |
|---|---|---|---|---|---|
| L2-web | Web application | container | Web service | verified | `web/app.tsx:1` |
| L2-api | API | container | Web service | verified | `src/app.py:1` |
| L2-database | Database | database | Managed database | verified | `db/esquema.sql:1` |

## 4. Relations and flows

| From | To | What it does | Protocol | Status | Evidence |
|---|---|---|---|---|---|
| L2-web | L2-api | Sends the operations | JSON, HTTPS | verified | `web/app.tsx:20` |
| L2-api | L2-database | Reads and writes loans | SQL | verified | `src/datos.py:4` |
| L1-reader | L2-web | Requests loans | HTTPS | verified | `src/rutas.py:12` |
| L1-librarian | L2-web | Records returns | HTTPS | inferred | `src/rutas.py:40` |
| L2-api | L1-mail | Sends return reminders | SMTP | verified | `src/avisos.py:8` |
| L2-web | L1-identity | Validates access | OIDC | unconfirmed | `src/login.py:5` |

## 5. Diagrams
Containers ([source](workspace.dsl), [image](containers.svg)).

![Library containers](containers.svg)

Legend: green, person; blue, own; grey, external; cylinder, database; dashed line or border, unconfirmed.

## 6. Gaps and unconfirmed
- **Deployment:** operated by another team.

## 7. Risks
<!-- manual -->
The database has no documented backup.
<!-- /manual -->

## Traceability footer
- Written against commit `a1b2c3d` (2026-12-19); environment consulted: none.
- Sources: fictitious; this example exists only to show the format.
