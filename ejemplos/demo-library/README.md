# Library (fictitious system) · Architecture documentation

Package status: **iteration 1 (L0 to L2)**. **Invented** example to show the format: the system does not exist and its evidence points to imaginary files. Reviewed: 2026-12-19 · System commit: `a1b2c3d` (branch `main`).

## L0 · System sheet

| Field | Value | Status |
|---|---|---|
| Name | Library | verified |
| What it is | Web application with which a library lends books and sends return reminders | verified |
| Technical owner | Platform team (fictitious) | unconfirmed |
| Criticality | Medium: without it, loans are written down by hand | unconfirmed |
| SLA and availability | None | unconfirmed |
| Backup and recovery | None | unconfirmed |
| Repository | `example/library` (fictitious) | unconfirmed |

## Applicability matrix

System type: **own code**.

| Layer | Applies | Reason or file | Status |
|---|---|---|---|
| L1 Function | yes | `L1-function.md` | done |
| L2 Application | yes | `L2-application.md` | done |
| L3 Integration | yes | Mail and sign-in | pending |
| L4 Data | yes | A relational database | pending |
| L5 Servers and network | no | Operated by another team | — |
| L6 Cloud and IaC | no | No resources of its own | — |

## Files
- `inventory.json`: source of facts (8 elements, 10 relations).
- `L1-function.md`: function and relations.
- `L2-application.md`: containers.
- `workspace.dsl`, `workspace.json`, `context.svg` and `containers.svg`: Structurizr model with the standard style, its export and the diagrams (to test `lint_diagramas.py`).
