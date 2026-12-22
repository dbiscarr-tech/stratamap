# Tools: what is used, what was tested and why

This summarizes a comparison made in a lab with five systems (two of our own code, two installed products and one multi-service platform). The starting constraint: **code and server descriptions do not leave the organization's network**; only self-hosted tools or models hosted by the organization itself are valid.

## What the method uses

| Tool | What for | Why this one |
|---|---|---|
| Structurizr (Docker image) | C4 model as code (`workspace.dsl`), validation and export to JSON, Mermaid and PlantUML | One model produces several views; the source is versionable text and the standard is open. Structurizr Cloud and Lite were ruled out: the CLI image is used |
| PlantUML (Docker image) | Rendering the model's SVG | It is what the Structurizr export consumes; it runs without network |
| Mermaid | Flow, sequence and `architecture-beta` diagrams (servers and network) inside the `.md` files | It renders in any Markdown viewer; a checker (`mermaid-check`) fails if a block does not parse |
| draw.io headless (Docker image) | Cloud diagrams with official Azure icons | It is the secondary route: it gives good visual results, but it has no style template of its own |
| Python (standard library) | Lint, package and output verification, exporters | No dependencies to install or maintain |

All containers run with `--network none`. `scripts/doctor.py` records the versions each one was tested with.

## What was tested and is not part of the method

**A generator with a language model (Litho 1.6.0).** It generates documentation and diagrams for a whole repository from the code. In the pilot (6 modules, about 2,000 lines of Java):
- 37 of 49 class names existed; about 5 were invented and the roles it assigned had no evidence.
- It does not deliver verifiable figures (counts, versions, ports).
- For a whole repository, about 12 million input tokens were estimated, with the code sent to a model.
- It only analyzes application code: it does not cover installed products, Compose, Terraform or network, which are most legacy systems.
- The author considered it evolved into another project.

**Permitted use, optional:** as an exploration of a **very large repository of our own**, to obtain a map of domains. Conditions: a model hosted in the organization, everything it produces enters as `unconfirmed`, and no data goes into a document without being verified against the code. It is not part of the scripts or the tests. The evidence comes from a small pilot: with a large repository the test should be repeated.

**Comparing the same work across several models.** It helps decide the model and the cost of a task. It does not change the method, so it is not included.

## What was not evaluated
- **Excalidraw** and other whiteboard editors: useful for sketches, but they do not produce a versionable source that the lint can check.
- Other models-as-code tools (for example LikeC4 or D2) and diagram generators from Terraform: no test of our own; if they are evaluated, the same criterion above applies (self-hosted, text source, open output).

## Criteria for adopting a tool
1. It runs inside the organization's network or with a model the organization hosts.
2. Its source is versionable text and its output is open.
3. Each statement it produces can be verified against the system, or is marked `unconfirmed`.
4. It covers a case we do not cover today (it does not repeat what the agent already does with verification commands).
5. It can be checked automatically (lint, verifier or test) and its version is recorded in `doctor.py`.
