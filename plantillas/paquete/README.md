# <System> · Architecture documentation

Package status: **<iteration n of 6 (L0 to Ln)>**. Reviewed: YYYY-MM-DD · System commit: `<hash>` (branch `<branch>`).

Source: deployed `<branch>` (<file that says so | system owner | unconfirmed>) · default branch `<branch>`: <same | what differs> · fixes neither merged nor deployed: <none seen | which> · shared databases: <none seen | with which system, repository read or not>.
<!-- Security fixes and differences are not listed in the line above: write «see findings document» there. Delete this comment. -->

## L0 · System sheet

| Field | Value | Status |
|---|---|---|
| Name | <name and code> | unconfirmed |
| What it is | <one line> | unconfirmed |
| Technical owner | <team or person> | unconfirmed |
| Business owner | — | unconfirmed |
| Criticality | <high, medium or low and why> | unconfirmed |
| Information classification | <public, internal, confidential> | unconfirmed |
| SLA and availability | <value or "None"> | unconfirmed |
| Backup and recovery | <what is backed up, how often, whether it was tested, or "None"> | unconfirmed |
| Provider and contract | <if applicable> | unconfirmed |
| Environments | <production, QA, development> | unconfirmed |
| Repository | <URL or path, without user or token> | unconfirmed |
| System documents | <the ones that already exist> | unconfirmed |

## Applicability matrix

System type: **<own code | installed product | multi-service platform | infrastructure only>**.

| Layer | Applies | Reason or file | Status |
|---|---|---|---|
| L1 Function | yes | `L1-function.md` | pending |
| L2 Application | <yes or no> | <reason or file> | pending |
| L3 Integration | <yes or no> | <reason or file> | pending |
| L4 Data | <yes or no> | <reason or file> | pending |
| L5 Servers and network | <yes or no> | <reason or file> | pending |
| L6 Cloud and IaC | <yes or no> | <reason or file> | pending |

## Files

- `inventory.json`: single source of facts.
- `L<n>-<name>.md`: one file per layer that applies.
- `diagrams/`: source (`.dsl`, `.drawio`, `.mmd`) and its SVG, together.
