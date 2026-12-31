# Layered architecture documentation standard

Defines **how the documentation of each layer in `metodologia-por-capas.md` is written and where it is stored**, whether the system has all the layers or only some (for example, network only). The rules for each diagram are in `diagramas.md`.

**Sources of this standard.** The conventions (traceability footer, `unconfirmed`, `Does not exist`, `manual` blocks, no credentials) are defined here, with their own reasons; they do not depend on another skill or document.

## 1. Where it lives and how it is organized

The package goes in `docs/architecture-layers/` of the system's repository (if the system has no repository, in the documentation repository of the platform that hosts it). **Only the files for the layers that apply exist.**

```
docs/architecture-layers/
├── README.md                    index, system sheet and applicability matrix (mandatory)
├── inventory.json               single source of facts: all elements, with ID, status and evidence (mandatory)
├── L1-function.md          \
├── L2-application.md        |
├── L3-integration.md        |  one per layer that applies; layers that do not apply are not created
├── L4-data.md               |
├── L5-servers-and-network.md|
├── L6-cloud-and-iac.md     /
└── diagrams/                    source (.dsl, .drawio, .mmd) and its SVG, together
```

The sheet (L0) is not a separate file: it is the first section of `README.md`.

## 2. Rules common to all documents

1. **Fixed header** at the start of each layer file:

   ```
   # L5 · Servers and network · <system>
   System: <name and code> · Layer: L5 · Environment: <production | QA | development | all>
   Document status: draft | reviewed · Reviewed: YYYY-MM-DD by <person or agent> · Commit: <hash>
   ```
2. **Four statuses for each element and each relation,** always visible in the tables and in the diagrams (dotted border for the last two):
   - `verified`: checked against the system in this review, with its evidence;
   - `inferred`: deduced from another source (for example, from the name of a variable); it carries the source;
   - `unconfirmed`: no evidence; a person must confirm it;
   - `proposed`: target architecture, **does not exist yet**.
3. **"Does not exist" is written.** What a reader would expect and is not there (high availability, backup, monitoring, encryption in transit) is named with "Does not exist", not omitted.
4. **Table before diagram.** Attributes (ports, versions, volumes, retention) go in tables. A diagram only if there are 4 or more related elements, following the rules in `diagramas.md`.
5. **The author's judgments** (risks, recommendations) go inside `<!-- manual -->` … `<!-- /manual -->`. Whoever updates the document does not rewrite them: they warn if they are out of date.
6. **Security findings do not go here.** They are written in a separate document outside the repository, and the package only says "see findings document", without its content. Never credentials, keys, or sensitive internal addresses.
7. **Traceability footer** at the end of each file:

   ```
   ## Traceability footer
   - Written against commit `<hash>` (<date>); environment consulted: <none | read-only, date>.
   - Sources: <files, commands and queries it was derived from>.
   ```

   Another system's repository read for a shared database is named here with its commit, as text (its name, never an address with a user or a token): the evidence only cites files of this system.
8. **Text in the package language** (`language` in `inventory.json`: `en` by default for new packages; Spanish is available with `es`); identifiers, commands and technical names as they are. Each proprietary term is explained the first time.
9. **Stable identifiers.** Each element has an ID `<layer>-<short-name>` (for example `L5-vm-example-01`) that does not change even if the element is renamed. Documents and diagrams refer to the IDs; this is how the traceability chain between layers is built.
10. **Readable tables.** Tables are the body of the documentation and are written to be read without effort:
    - Up to **6 columns**; with more, the table is split or the detail becomes a paragraph.
    - A cell does not exceed **260 characters**; if it does, it is a paragraph.
    - Short columns (ID, type, status) come first; long-text columns after; evidence at the end.
    - The width must follow the content: short columns fit their text and long ones share the rest according to how much text they carry. The viewer does this on its own; in another medium (Word, wiki) it is set by hand.
    Details and reasons in `estilo-visual.md` (rules T1 to T4).

## 3. Structure of a layer document

Always the same order, so the reader knows where to look:

| # | Section | Content |
|---|---|---|
| 1 | Purpose and scope | 1 to 3 lines: what the layer covers in this system and what it leaves out |
| 2 | Summary | Up to 5 bullet points with what a reader in a hurry must know |
| 3 | Inventory | Table: ID, name, type, technology and version, status, evidence |
| 4 | Relations and flows | Table: source, destination, what it does, protocol or port, status, evidence |
| 5 | Diagrams | **The image, shown** (`![…](…)`), with links to the source and to the file, one line on what it shows and its legend in text (not as an image). If the format cannot be shown (anything but SVG, PNG, JPG, GIF, WebP) or the view has several versions of the image, a link is enough. A Mermaid block in the document is already shown. If there is no diagram, one line with the reason |
| 6 | Gaps and unconfirmed | What is missing, who can confirm it and what happens if it is assumed wrongly |
| 7 | Risks | Only with `manual`, and with the reference to the findings document |
| 8 | Traceability footer | As in rule 7 |

`inventory.json` (JSON, so that any script can read it without installing anything) stores the same elements and relations as data; the tables in the documents and the diagrams are generated from it, not written by hand twice:

```json
{
 "system": "my-system",
 "elements": [
  {"id": "L5-vm-example-01", "layer": "L5", "type": "virtual-machine", "name": "vm-example-01",
   "technology": "Ubuntu 24.04, 4 vCPU", "status": "verified",
   "evidence": ["infra/azure/main.tf:112", "az vm show, YYYY-MM-DD"]}
 ],
 "relations": [
  {"from": "L5-vm-example-01", "to": "L5-subnet-example", "what": "Network interface in the example subnet",
   "protocol": "—", "status": "verified", "evidence": ["infra/azure/main.tf:140"]}
 ]
}
```

## 4. Minimum content of each layer

| Layer | Own sections (in addition to the common structure) | Extra inventory columns |
|---|---|---|
| **L0 Sheet** (in `README.md`) | Business contact, technical contact, criticality, information classification, SLA, supplier and contract, environments, repository, related documents. What is not known goes as `unconfirmed` with the name of the person who can provide it | — |
| **L1 Function** | Users and roles; main functions (short list); external systems it interacts with; system boundaries | actor, function |
| **L2 Application** | Containers (and components only for own code); customization map for installed products: vendor core, plugins, configuration and the organization's own themes | role, language or product, version, code owner |
| **L3 Integration** | Integration matrix (who calls whom, with which contract, synchronous or asynchronous); 2 or 3 sequences of the critical flows; master-data owner per entity | contract (WSDL, OpenAPI), authentication, what happens if it fails |
| **L4 Data** | Databases and stores; matrix of who reads and who writes each table or store (columns «Writes» and «Reads»; if there is none, a line `No reader/writer matrix: <reason>`); retention and backup; ER only if there are 8 or more related tables; classification of personal data (metadata only, never values) | engine and version, size, retention, backup, owner |
| **L5 Servers and network** | See the detail below | operating system, role, environment, location |
| **L6 Cloud and IaC** | Cloud resources per subscription and resource group; **declared versus real** table; monthly cost per resource; Advisor findings (reference to the private document) | SKU, region, owner tag, declared (yes/no), real (yes/no) |

### L5 detail (servers and network): few diagrams

L5 is mostly tables. They are written in this order:
1. **Hosts**: ID, name, role, operating system and version, environment, location, responsible person, status.
2. **Network segments**: ID, name, range, purpose, which hosts it contains, whether it has Internet egress.
3. **Allowed flows**: source, destination, port and protocol, what it is for, **where the rule comes from** (firewall, NSG, service configuration), status. Each firewall rule is not copied: the flow is documented and the rule is linked.
4. **Services on each host**: port, process, version; taken from the read-only snapshot (`ss`, `docker ps`), with a date.
5. **Entry points** from outside the organization's network and how they are protected (or "Does not exist").

Diagram: **one per environment, at most two**, and only if there are 4 or more elements; it shows segments and flows, not every port.

## 5. Complete and partial packages

The applicability matrix in `README.md` lists the six layers, with `yes` or `no` and the reason; a layer marked `no` has no file.

```
| Layer | Applies | Reason or file |
| L1 Function | no | It is shared infrastructure, with no user functions |
| L2 Application | no | There is no own software |
| L5 Servers and network | yes | L5-servers-and-network.md |
| L6 Cloud and IaC | yes | L6-cloud-and-iac.md |
```

Package examples:

| Case | Files |
|---|---|
| **Network only** (for example, a lab network or a segment) | `README.md` (with sheet), `inventory.json`, `L5-servers-and-network.md`, and `L6-cloud-and-iac.md` if there are cloud resources. Diagrams: 0 to 2 |
| **Installed product** (GLPI, Git platform) | `README.md`, `inventory.json`, L1, L2 (customization map), L3, L5; L4 and L6 if there are own databases or cloud resources |
| **Own code** | All layers; L5 and L6 if the deployment warrants it |
| **Multi-service platform** (Compose, Kubernetes) | L1, L2 (services and their role), L3 (signal and alert flows), L4 (stores), L5, L6 if there is cloud |

## 6. Checks

Automatic, before reviewing the content (`scripts/verify_package.py <package> --source <deployed source>`: the system repository if its working folder holds the deployed commit, otherwise the folder extracted from it, as `SKILL.md` says):
1. `README.md` and `inventory.json` exist; each layer marked "yes" has its file, no layer marked "no" has one and no layer has two, and each layer file can be read. A `.md` in the package folder whose name starts with `L` and a digit must be a layer file (`L1-` to `L6-`), unless a letter follows the digit (`L2TP.md`, `L1funcion.md`): no layer check reads the rest.
2. Each file has the header, the 7 sections in order and a footer with the commit.
3. Every inventory element has a unique ID, a valid status and, if `verified`, at least one piece of evidence.
4. Every ID cited in a document or diagram exists in the inventory, and every inventory element appears in some table.
5. No `.md`, inventory or `workspace.json` of the package is a link that leaves it (it fails before anything is read). Links between documents resolve; there are no paths outside the repository (except the "Repository" field of the sheet, which may give the local path of a system with no remote) and no credential patterns. An address carries no user or token. The check is partial. It fails, in every `.md` file of the package and in `inventory.json`, on: a user in `http(s)`, `user:password@` in another scheme, and `sig`, `token`, `private_token`, `access_token`, `api_key` or `apikey` in a query; a placeholder such as `${VAR}` or `{name}` passes. In the `.md` files and in commands of the evidence it also fails on `password`, `passwd`, `secret`, `token` or `pwd` followed by `:` or `=` and six or more characters, also as a quoted key, unless the value is a placeholder (`${VAR}`, `$VAR`, `{name}`, `{{name}}`, `<name>`, `%VAR%`, `***`) or a type name (`string`, `number`, `boolean`, `integer`, `object`, `array`, or `{"type": …}` with one of them) and the line ends with it, closing quotes and punctuation aside (a type may be written `string[]` or `string | null`, and `<br>` or closing HTML tags count as punctuation); so a real password of that form passes, and so does a type or placeholder whose value is assigned on a later line. Not detected either: a key wrapped in bold or code (`**Password:** …`), a value written as code or in a table cell with no `:` or `=`, and a value with fewer than six characters before its first space; `pwd` needs `=` or a quoted key, is not taken in `OLDPWD` (in capitals), and its value does not start as an absolute path, `$(…)` or a variable followed by `/` (a relative, `~` or Windows path is taken as a password). Not detected: a user alone outside `http(s)`, an address without `://`, other query parameters, a token in the fragment (`#access_token=`), a query value under 6 characters, `&amp;` written as an entity, a token as user with a placeholder as password, a password of digits followed by `#` or `?` when the user holds a dot or is `localhost` (read as a port), a password holding `/` that starts with digits or a placeholder and a `/` (read as a port), or that also holds `?` or `#` (a port or tag written as a word, as in `host:port/@x`, or a list of hosts with ports followed by a path with `@`, is taken as a password), a password with `/` whose `@` is not followed by a host name or a placeholder (`@/`, `@(`, `@...`), a password with `/` that also holds `](` or `://`, or whose user holds parentheses or brackets, a key in escaped quotes (`\"password\":`), a space, a quote, `@`, `<`, `>`, `|` or a backslash (not percent-encoded), and anything in files that are neither `.md` nor the inventory, or in a linked folder, and UTF-16 of another byte order or alignment mixed into a file. The messages of the check hide the user part and those parameters of an address, not other forms; in a broken link or a missing cited file, what the check takes for a credential is also hidden, up to the first space.
6. A `verified` element or relation has at least one evidence that is a `file:line` or a `command, YYYY-MM-DD`; the command is not run, only its form is checked (the date cannot be in the future), and the check lists the items that rest only on commands. A command carries no credentials, and no `host:port`, which is read as a file citation: write the port apart (`-p 5432`). Each evidence `file:line` exists in the system and, if it carries an anchor `«text»`, the text appears on those lines (P06); if it is on another line of the same file, and only in one, it is a warning that `--repair` fixes. The diagrams pass `lint_diagrams.py` and `verify_outputs.py`.
7. The tables meet rule 10: up to 6 columns and cells of up to 260 characters (P07, warning).
8. The counts in the text match the inventory: the README totals (P08, failure) and the rows of each layer's table against the elements of that layer in `inventory.json` (P08, warning).
9. If the sheet says it is a **platform**, L3 has the section "How to integrate an external application" (P09, failure).
10. Each element of type `container` carries the `runs_on` field in the inventory (where it runs: VM, managed service, container), and the L2 container table shows the "Runs on" column instead of the type (P10, warning).
11. Section 5 shows its diagrams (P11, failure): it links the source and the image file of each one, every image in the package folder or in `diagrams/` (except a legend named `*-key`) is linked by some section 5, each one has its source file in the package, no diagram path is written without a link, a section that names the diagram folder or source shows or links an image when there is one, and a linked image is also embedded unless its format cannot be shown or the view has several versions. An image shown with no «Legend:» line under it, before the next image, is a warning.
12. A diagram says the same as the inventory (P12, failure): an `unconfirmed` or `proposed` element or relation carries that tag, and a `verified` one carries neither (an `inferred` one may). An element that the inventory does not have is not checked. Exception: elements of the inventory that share a name and not a state, matched by name, may pass without their tag, or with one too many, and get a warning; give each diagram element its `stratamap.id`. An exported `workspace.json` with no elements fails. Only the exported `workspace.json` is compared: not draw.io, Mermaid or deployment nodes. Elements are matched by the property `stratamap.id` or by their inventory name, and a container with no relation of its own takes the one of its system (then only a missing tag fails); arrows with no relation in the inventory are listed as a warning.
13. L4 has the matrix of who reads and who writes, as a table with «Writes» and «Reads» columns, or a line `No reader/writer matrix: <reason>` (P13, failure).

The result says what is not checked: coverage and the review by the system owner.

Then, by hand or with a separate verification pass: each statement against the system, with the table of corrections.

## 7. Updating

- It is reviewed each time the commit of the footer's sources changes, or every 180 days if nothing changed (noted as "no changes").
- Only what is affected changes; the footer of everything reviewed is updated.
- An `unconfirmed` item is closed only with new evidence.
- `manual` blocks are not touched: if they are out of date, the person responsible is warned.
