# Presenting stratamap

A guide for explaining stratamap to a team in about 15 minutes. It goes with [the slides](slides.html) and with [the complete example](../ejemplos/demo-library/README.md). En español: [presentation.es.md](presentation.es.md).

## What it is, in one sentence

A method and a tool with which an AI agent documents a system from its code, in layers, with evidence for every claim, so that a person can check it.

## The problem

A team receives a system with no documentation, or with documentation nobody trusts. Writing it by hand takes long and goes stale; asking an AI model to "document this" gives text that sounds right and cannot be checked.

## Three uses

| Use | Starting point | Result |
|---|---|---|
| Inherited system | Code and infrastructure that nobody explains | A package that says what is known and what is not |
| Keeping it up to date | A package and code that keeps changing | Checks that flag evidence that no longer matches |
| New project | A design being built | The same layers, with `proposed` for what does not exist yet |

## Agenda

| Minutes | Slides | Point |
|---|---|---|
| 0–3 | 1–3 | The problem and the three uses |
| 3–7 | 4–5 | Layers and evidence |
| 7–12 | 6–8 | The example: diagrams, one claim followed to its line, what is missing |
| 12–15 | 9–10 | Checks, limits and how to start |

## Demonstration

It needs only Python 3.10 or later. From the root of the repository:

```
python3 -I scripts/verify_package.py ejemplos/demo-library --source ejemplos/demo-library-source
```

Then open `ejemplos/demo-library/L1-function.md`, pick a row and go to the line it cites in `ejemplos/demo-library-source/`. To show a check failing, make a copy of the folder next to it, change the text between « » of one piece of evidence in its `inventory.json` and run the command on the copy.

## The slides

Open `docs/slides.html` in a browser from a clone of the repository (GitHub shows its source, not the slides). Scroll, or use Page Down, to move. To get a PDF, print to a file.

## Questions that come up

- **Does it replace a person?** No. A person reviews the package; what is `unconfirmed` needs someone who knows the system.
- **Does a passing check mean the documentation is right?** No. It means the package is well formed and the citations of the inventory point to their text. A `WARN P06` means a line moved. The citations written in the documents are not checked.
- **Does it run the system?** No. It only reads it.
- **Does the code leave the organization?** The method forbids sending it to external services without the system owner's authorization. The AI agent you use is such a service unless it runs inside your organization: decide that before starting.

## Getting started

See [Quick start](../README.md#quick-start).
