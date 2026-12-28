# L3 · Integration · Library
System: Library · Layer: L3 · Environment: all
Document status: draft · Reviewed: 2026-12-22 by agent, no owner review · Commit: `a1b2c3d`

## 1. Purpose and scope
How the pieces talk to each other and to the outside, and the critical flows.

## 2. Summary
- Searches, loans and returns are synchronous calls from the web application to the API.
- Reminders are a separate job; the repository does not say who runs it.
- There is no retry if the mail server fails.

## 3. Inventory
| ID | Name | Type | Mode | Status | Evidence |
|---|---|---|---|---|---|
| L3-search | GET /books | endpoint | synchronous | verified | `api/routes.py:9 «@bp.get("/books")»` |
| L3-loans | POST /loans | endpoint | synchronous | verified | `api/routes.py:14 «@bp.post("/loans")»` |
| L3-returns | POST /admin/returns/{id} | endpoint | synchronous | verified | `api/routes.py:20 «"/admin/returns/»` |
| L3-reminders | Reminder job | job | asynchronous | verified | `api/reminders.py:11 «def send_reminders»` |

## 4. Relations and flows
| From | To | What it does | Protocol | Status | Evidence |
|---|---|---|---|---|---|
| L2-web | L3-search | Searches for books | HTTP | verified | `web/app.tsx:7 «`${API_URL}/books?q=»` |
| L3-search | L4-book | Reads the titles | SQL | verified | `api/data.py:16 «SELECT id, title FROM book»` |
| L2-web | L3-loans | Requests a loan | HTTP | verified | `web/app.tsx:13 «`${API_URL}/loans`»` |
| L2-web | L3-returns | Records a return | HTTP | verified | `web/app.tsx:22 «`${API_URL}/admin/returns/»` |
| L3-loans | L4-loan | Creates the loan | SQL | verified | `api/data.py:20 «INSERT INTO loan»` |
| L3-returns | L4-loan | Closes the loan | SQL | verified | `api/data.py:24 «UPDATE loan»` |
| L3-reminders | L4-loan | Reads loans about to fall due | SQL | verified | `api/data.py:28 «SELECT reader.email»` |
| L3-reminders | L4-reader | Reads the email | SQL | verified | `api/data.py:28 «SELECT reader.email»` |
| L3-reminders | L4-book | Reads the title | SQL | verified | `api/data.py:28 «SELECT reader.email»` |

**Contract, authentication and failure**

| Integration | Contract | Authentication | If it fails |
|---|---|---|---|
| Web to API | Does not exist | Token sent; not validated here | Does not exist |
| Job to mail server | SMTP | Does not exist | The job stops; no retry |

**Master data:** the database is the only source for readers, books and loans.

## 5. Diagrams
Critical flow: request a loan.

```mermaid
sequenceDiagram
    participant W as Web application
    participant A as API
    participant D as Database
    W->>A: POST /loans
    A->>D: INSERT INTO loan
    D-->>A: loan id
    A-->>W: loan id
```

Critical flow: send reminders.

```mermaid
sequenceDiagram
    participant J as Reminder job
    participant D as Database
    participant M as Mail server
    J->>D: loans due in two days
    D-->>J: email and title
    J->>M: one message per loan
```

Legend: solid arrow, request; dashed arrow, answer.

## 6. Gaps and unconfirmed
- **Scheduler:** who runs the reminder job and how often. Without it, nobody knows whether reminders are sent.
- **Token validation:** which component checks the token before the API.

## 7. Risks
<!-- manual -->
A failure in the middle of the job leaves part of the readers without a reminder and nothing records it.
<!-- /manual -->

## Traceability footer
- Written against commit `a1b2c3d` (2026-12-22); environment consulted: none.
- Sources: the fictitious code in `demo-library-source/`, next to this package.
