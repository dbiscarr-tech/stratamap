# L2 · Application · Library
System: Library · Layer: L2 · Environment: all
Document status: draft · Reviewed: 2026-12-22 by agent, no owner review · Commit: `a1b2c3d`

## 1. Purpose and scope
Which software pieces make up the library.

## 2. Summary
- A web application, an API and a database.

## 3. Inventory
| ID | Name | Runs on | Technology | Status | Evidence |
|---|---|---|---|---|---|
| L2-web | Web application | Not in the repository | TypeScript | verified | `web/app.tsx:6 «function searchBooks»` |
| L2-api | API | Not in the repository | Python, Flask | verified | `api/app.py:6 «Flask("library")»` |
| L2-database | Database | Not in the repository | PostgreSQL | verified | `db/schema.sql:12 «CREATE TABLE loan»` |

## 4. Relations and flows
| From | To | What it does | Protocol | Status | Evidence |
|---|---|---|---|---|---|
| L1-reader | L2-web | Requests loans | HTTP | verified | `web/app.tsx:11 «function requestLoan»` |
| L1-librarian | L2-web | Records returns | HTTP | inferred | `web/app.tsx:20 «function recordReturn»` |
| L2-web | L2-api | Sends the operations | JSON, HTTP | verified | `web/app.tsx:13 «`${API_URL}/loans`»` |
| L2-api | L2-database | Reads and writes loans | SQL | verified | `api/data.py:10 «psycopg.connect»` |
| L2-api | L1-mail | Sends return reminders | SMTP | verified | `api/reminders.py:18 «server.send_message»` |
| L2-web | L1-identity | Validates access | OIDC | unconfirmed | `web/login.ts:5 «`${OIDC_URL}/token`»` |

## 5. Diagrams
Containers ([source](workspace.dsl), [image](containers.svg)).

![Library containers](containers.svg)

Legend: green, person; blue, own; grey, external; cylinder, database; dashed line or border, unconfirmed.

## 6. Gaps and unconfirmed
- **Deployment:** where the two services run is not in the repository; the operations team can confirm it.

## 7. Risks
<!-- manual -->
The API takes the user from a request header and this repository does not validate any token. Confirm what sits in front of it.
<!-- /manual -->

## Traceability footer
- Written against commit `a1b2c3d` (2026-12-22); environment consulted: none.
- Sources: the fictitious code in `demo-library-source/`, next to this package.
