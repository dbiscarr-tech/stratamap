# Library (fictitious system) · Architecture documentation

Package status: **complete for the layers that apply (L0 to L4)**. **Invented** example: the system does not exist; its code is in `../demo-library-source/` only so that the evidence can be checked. Reviewed: 2026-12-22 · System commit: `a1b2c3d` (branch `main`).

## L0 · System sheet

| Field | Value | Status |
|---|---|---|
| Name | Library | verified |
| What it is | Web application with which a library lends books and sends return reminders | verified |
| Technical owner | Platform team (fictitious) | unconfirmed |
| Business owner | — | unconfirmed |
| Criticality | Medium: without it, loans are written down by hand | unconfirmed |
| Information classification | Internal, with personal data | unconfirmed |
| SLA and availability | None | unconfirmed |
| Backup and recovery | None | unconfirmed |
| Provider and contract | — | unconfirmed |
| Environments | production | unconfirmed |
| Repository | `example/library` (fictitious) | unconfirmed |
| System documents | None | unconfirmed |

## Applicability matrix

System type: **own code**.

| Layer | Applies | Reason or file | Status |
|---|---|---|---|
| L1 Function | yes | `L1-function.md` | done |
| L2 Application | yes | `L2-application.md` | done |
| L3 Integration | yes | `L3-integration.md` | done |
| L4 Data | yes | `L4-data.md` | done |
| L5 Servers and network | no | Assumed for the example: another team runs it (unconfirmed) | — |
| L6 Cloud and IaC | no | Assumed for the example: no resources of its own (unconfirmed) | — |

## Files

- `inventory.json`: source of facts (15 elements, 19 relations).
- `L1-function.md`
- `L2-application.md`
- `L3-integration.md`
- `L4-data.md`
- `workspace.dsl`, `workspace.json`, `context.svg` and `containers.svg`: Structurizr model, its export and the diagrams.

## Check it

From the root of the repository:

```
python3 -I scripts/verify_package.py ejemplos/demo-library --source ejemplos/demo-library-source
```
