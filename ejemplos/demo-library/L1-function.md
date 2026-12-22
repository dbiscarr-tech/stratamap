# L1 · Function · Library
System: Library · Layer: L1 · Environment: all
Document status: draft · Reviewed: 2026-12-19 by agent, no owner review · Commit: `a1b2c3d`

## 1. Purpose and scope
What the library does and who it deals with. Covers the web application; leaves out the server and the network.

## 2. Summary
- **Readers** search for books and request loans; **librarians** record returns.
- It sends an email reminder when a return date is near.
- Sign-in is validated by an external identity provider (unconfirmed).

## 3. Inventory

| ID | Name | Type | Status | Evidence |
|---|---|---|---|---|
| L1-reader | Reader | person | verified | `src/rutas.py:12` |
| L1-librarian | Librarian | person | inferred | `src/rutas.py:40` |
| L1-library | Library | system | verified | `src/app.py:1` |
| L1-mail | Mail server | external | verified | `src/avisos.py:8` |
| L1-identity | Identity provider | external | unconfirmed | `src/login.py:5` |

## 4. Relations and flows

| From | To | What it does | Protocol | Status | Evidence |
|---|---|---|---|---|---|
| L1-reader | L1-library | Searches for books and requests loans | HTTPS | verified | `src/rutas.py:12` |
| L1-librarian | L1-library | Records returns | HTTPS | inferred | `src/rutas.py:40` |
| L1-library | L1-mail | Sends return reminders | SMTP | verified | `src/avisos.py:8` |
| L1-library | L1-identity | Validates sign-in | OIDC | unconfirmed | `src/login.py:5` |

## 5. Diagrams
Context ([source](workspace.dsl), [image](context.svg)).

![Library context](context.svg)

Legend: green, person; blue, the system; grey, external; dashed line or border, unconfirmed.

## 6. Gaps and unconfirmed
- **Identity provider:** it is still to be confirmed which one it is and who runs it.

## 7. Risks
<!-- manual -->
No documented backup: a loss of the database would leave loans without a record.
<!-- /manual -->

## Traceability footer
- Written against commit `a1b2c3d` (2026-12-19); environment consulted: none.
- Sources: fictitious; this example exists only to show the format.
