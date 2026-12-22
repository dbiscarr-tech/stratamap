# Layered documentation methodology

Complements `diagramas.md` (rules for each diagram) and `estandar-documentacion.md` (format and structure of each layer's documents, also when only some layers apply): this file defines **what is documented, in what order and with which quality gates**.

## Principles

1. **The goal is to improve the process, not the documents.** An observation about a result is fixed where it originates (extractor, rule, script, template) and the check that would have stopped it is added. Nothing is fixed only in the delivered file. Each observation is recorded in the process defect log (at the end).
2. **One layer at a time, with its gate.** Each layer is a short cycle that ends with a review by the system owner. The next layer is not started until the layer's gate is met or the system owner accepts the finding.
3. **Facts first, drawing after.** Each layer starts from a deterministic extractor (command, parser, read-only query). The language model drafts and proposes; it does not supply figures or names from memory.
4. **One inventory, several views.** Each element has a stable identifier, the evidence of where it comes from and a status: `verified`, `inferred`, `unconfirmed` or `proposed`. The diagrams are generated from the inventory.
5. **Not every system has every layer.** Applicability is decided at the start and recorded ("does not apply, because…"). A layer that does not apply is not filled in.
6. **Table before diagram.** If the information is attributes (ports, versions, volumes) or there are fewer than 4 elements, it goes in a table. The diagram is reserved for relations and structure.
7. **Nothing leaves the organization's network.** Code, schemas and server descriptions are not sent to external services without the system owner's authorization.

## The layers

| Layer | Question it answers | Source of facts (deterministic) | Deliverable |
|---|---|---|---|
| **L0 Sheet** | Who is responsible for this and how important is it? | Interview and CMDB; not derived from the code | Sheet: business and technical contacts, criticality, information classification, SLA, supplier |
| **L1 Function** | What does it do for its users and who does it interact with? | README, specs, visible routes, existing documentation | Context diagram + list of functions |
| **L2 Application** | What software pieces make it up? | `pom`/`package.json`/`requirements`, Compose, code structure | Container diagram; components only for our own code |
| **L3 Integration and flows** | How do the pieces talk to each other and to which external systems? | Endpoints, HTTP/SOAP clients, queues, connection configuration, contracts | Integration matrix + 1 diagram + 2 or 3 critical sequences |
| **L4 Data** | Where does the data live and who reads or writes it? | Real schema (`tbls`, read-only), JPA/ORM entities, volumes | Table of databases and stores + ER per relevant database + matrix of readers and writers |
| **L5 Servers and network** | Where does it run and how is it connected? | `docker compose config`, read-only snapshot (`ss`, `docker ps`), NSG or firewall rules | Inventory table + 1 deployment diagram per environment |
| **L6 Cloud and IaC** | Which cloud resources exist and differ from what is declared? | `tofu show -json` against Azure Resource Graph, Advisor, costs | Azure diagram (draw.io) + declared-versus-real table |

Cross-cutting views, which are not layers but **derived views** of the above: security (zones and exposure, from L3 and L5), observability and continuity (from L5 and L6). They are drawn only if the system is critical.

**Traceability chain:** function (L1) → endpoint or container (L2/L3) → table or store (L4) → server or runtime container (L5) → cloud resource (L6). Each link stores the key of the next. If an element has no next link, it is marked as a gap, not invented.

## Which layers apply by system type

`●` mandatory · `○` if there is something to say · `—` does not apply

| Layer | Own code (Spring, Next.js) | Installed product (GLPI, Forgejo) | Multi-service platform (Compose, Kubernetes) | Infrastructure only (VM, network) |
|---|---|---|---|---|
| L0 Sheet | ● | ● | ● | ● |
| L1 Function | ● | ● (what the organization does with it) | ● | ○ |
| L2 Application | ● (containers and components) | ○ (customization map: core, plugins, configuration) | ● (services and their role) | — |
| L3 Integration | ● | ● (identity, mail, agents, API) | ● (signal and alert flows) | ○ |
| L4 Data | ● | ○ (databases and backups) | ○ (stores and retention) | — |
| L5 Servers and network | ○ (deployment per environment) | ● | ● | ● |
| L6 Cloud and IaC | ○ | ○ | ○ | ● |

## Diagram budget per layer

The budget is a maximum, not a target. Servers and network carry **fewer diagrams**: most of it is a table.

| Layer | Maximum | Rule |
|---|---|---|
| L0 | 0 | Sheet only |
| L1 | 1 | Context |
| L2 | 1 + up to 3 | Containers; one component diagram per relevant container, only for our own code |
| L3 | 1 + 3 | One integration diagram and up to 3 sequences |
| L4 | 1 per database | Only if the database has 8 or more related tables; otherwise a table |
| L5 | 1 per environment (max. 2) | If there is a single server or fewer than 4 elements, only a table. Network segment and ports are shown, not every firewall rule |
| L6 | 1 per relevant subscription | Official Azure icons; the detail goes in the declared-versus-real table |

## The cycle of each layer

**Always start by proposing.** The agent does not ask "what do you want to document" nor extract blindly: it reads what already exists (code, configuration, system documents) and arrives with a concrete proposal that the system owner corrects. Correcting a proposal is faster and more precise than answering open questions, and it makes the assumptions explicit.

1. **Proposal.** On one page: whether the layer applies and why, which elements it believes exist, which documents and diagrams it will produce (within the budget), which sources it will use and which data only the system owner can provide. Only what changes the result and cannot be read is asked. The system owner approves, corrects or discards; what is decided is recorded.
2. **Facts.** The extractor is run; its output is saved as an inventory with evidence (file and line, command and date). What could not be extracted is noted.
3. **Model.** The agent completes the inventory: names, relations and statuses. Every element without evidence starts as `unconfirmed`.
4. **Verification.** Each statement is checked against the system, in a pass separate from the drafting pass. The table of corrections is kept.
5. **Render and gates.** It is generated, exported with the official scripts and the checks in the following table are run.
6. **System owner review and log.** The results of the layer are shown. Every observation is noted in the defect log with its correction in the process and its check. If the proposal from step 1 and the result differ, this is also noted: it indicates a wrong assumption.

## Quality gates per layer

| Gate | Measurable criterion | Tool |
|---|---|---|
| Coverage | Every extracted element appears in the inventory; what does not appear is listed as excluded with its reason | Comparison of inventory against extraction (to be built) |
| Evidence | 100% of elements with status and source | Inventory lint (to be built) |
| Shape | 0 FAIL and 0 WARN from the lint; no view with more than 15 or fewer than 4 elements | `lint_diagrams.py` |
| Outputs | Self-contained SVG; all Mermaid parses | `verify_outputs.py` |
| Legibility | Line crossings below a threshold and no label longer than 40 characters (threshold to be calibrated in the pilot) | To be built |
| Fidelity | Table of corrections; 0 false statements in the verification pass | Review against the system |
| System owner | Layer review with no open observations | Defect log |

## Process defect log

Format: observation → layer → where it originates → correction in the process → check that stops it.

| # | Observation | Layer | Where it originates | Correction in the process | Check |
|---|---|---|---|---|---|
