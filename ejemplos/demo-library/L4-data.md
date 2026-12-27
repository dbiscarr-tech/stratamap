# L4 · Data · Library
System: Library · Layer: L4 · Environment: all
Document status: draft · Reviewed: 2026-12-22 by agent, no owner review · Commit: `a1b2c3d`

## 1. Purpose and scope
Where the data lives and who reads or writes it. Only metadata, never values.

## 2. Summary
- One PostgreSQL database with three tables; version, size and owner are not in the repository.
- `reader` and `loan` hold personal data.
- Retention and backup: Does not exist in the repository.

## 3. Inventory
| ID | Name | Type | Data class | Status | Evidence |
|---|---|---|---|---|---|
| L4-reader | reader | table | personal | verified | `db/schema.sql:1 «CREATE TABLE reader»` |
| L4-book | book | table | public | verified | `db/schema.sql:7 «CREATE TABLE book»` |
| L4-loan | loan | table | personal | verified | `db/schema.sql:12 «CREATE TABLE loan»` |

## 4. Relations and flows
| From | To | What it does | Protocol | Status | Evidence |
|---|---|---|---|---|---|
| L3-search | L4-book | Reads the titles | SQL | verified | `api/data.py:16 «SELECT id, title FROM book»` |
| L3-loans | L4-loan | Creates the loan | SQL | verified | `api/data.py:20 «INSERT INTO loan»` |
| L3-returns | L4-loan | Closes the loan | SQL | verified | `api/data.py:24 «UPDATE loan»` |
| L3-reminders | L4-loan | Reads loans about to fall due | SQL | verified | `api/data.py:28 «SELECT reader.email»` |
| L3-reminders | L4-reader | Reads the email | SQL | verified | `api/data.py:28 «SELECT reader.email»` |
| L3-reminders | L4-book | Reads the title | SQL | verified | `api/data.py:28 «SELECT reader.email»` |

**Who reads and writes**

| Table | Writes | Reads | Retention | Backup |
|---|---|---|---|---|
| `reader` | Does not exist | Reminder job | Does not exist | Does not exist |
| `book` | Does not exist | API, Reminder job | Does not exist | Does not exist |
| `loan` | API | Reminder job | Does not exist | Does not exist |

## 5. Diagrams
No diagram: with fewer than 8 related tables, the table is enough.

## 6. Gaps and unconfirmed
- **Who creates readers and books:** nothing in this repository writes them; another system or a manual load may do it.

## 7. Risks
<!-- manual -->
Personal data with no retention rule: confirm how long loans are kept.
<!-- /manual -->

## Traceability footer
- Written against commit `a1b2c3d` (2026-12-22); environment consulted: none.
- Sources: the fictitious code in `demo-library-source/`, next to this package.
