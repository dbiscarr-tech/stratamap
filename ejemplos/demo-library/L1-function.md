# L1 · Function · Library
System: Library · Layer: L1 · Environment: all
Document status: draft · Reviewed: 2026-12-22 by agent, no owner review · Commit: `a1b2c3d`

## 1. Purpose and scope
What the library does and who it deals with. Covers the web application; leaves out the server and the network.

## 2. Summary
- **Readers** search for books and request loans; **librarians** record returns.
- It emails a reminder two days before the return date.
- Sign-in goes through an external identity provider (unconfirmed).

## 3. Inventory
| ID | Name | Type | Status | Evidence |
|---|---|---|---|---|
| L1-reader | Reader | person | verified | `api/routes.py:14 «@bp.post("/loans")»` |
| L1-librarian | Librarian | person | inferred | `api/routes.py:20 «"/admin/returns/»` |
| L1-library | Library | system | verified | `api/app.py:6 «Flask("library")»` |
| L1-mail | Mail server | external system | verified | `api/reminders.py:8 «SMTP_HOST =»` |
| L1-identity | Identity provider | external system | unconfirmed | `web/login.ts:2 «const OIDC_URL»` |

## 4. Relations and flows
| From | To | What it does | Protocol | Status | Evidence |
|---|---|---|---|---|---|
| L1-reader | L1-library | Searches for books and requests loans | HTTP | verified | `api/routes.py:9 «@bp.get("/books")»`, `api/routes.py:14 «@bp.post("/loans")»` |
| L1-librarian | L1-library | Records returns | HTTP | inferred | `api/routes.py:20 «"/admin/returns/»` |
| L1-library | L1-mail | Sends return reminders | SMTP | verified | `api/reminders.py:18 «server.send_message»` |
| L1-library | L1-identity | Validates sign-in | OIDC | unconfirmed | `web/login.ts:5 «`${OIDC_URL}/token`»` |

## 5. Diagrams
Context ([source](workspace.dsl), [image](context.svg)).

![Library context](context.svg)

Legend: green, person; blue, the system; grey, external; dashed line or border, unconfirmed.

## 6. Gaps and unconfirmed
- **Identity provider:** which one it is and who runs it. The system owner can confirm it; if assumed wrongly, access is documented against the wrong service.

## 7. Risks
<!-- manual -->
Nothing in the repository describes a backup: a lost database would leave loans without a record.
<!-- /manual -->

## Traceability footer
- Written against commit `a1b2c3d` (2026-12-22); environment consulted: none.
- Sources: the fictitious code in `demo-library-source/`, next to this package.
