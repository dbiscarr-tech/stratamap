# stratamap

stratamap is a method and a tool for documenting a system that has no documentation. An AI agent reads the code and writes the documentation in layers (L0 to L6), with evidence for every claim. Diagrams are generated from a model, so they can be checked against the code.

It is for teams that receive a system without documentation and need to understand it, and for the people who must keep that documentation true when the code changes.

The method is in `SKILL.md` and in `references/`. The tools are in `scripts/`.

To present it to a team: [guide](docs/presentation.md), [slides](docs/slides.html) and the complete example in [ejemplos/demo-library](ejemplos/demo-library/README.md). En español: [guía](docs/presentation.es.md), [láminas](docs/slides.es.html) y [ejemplo](ejemplos/demo-biblioteca/README.md).

## How it works

- **Evidence.** Every statement points to its source: the code (`file:line «anchor»`) or a command and its date (`command, YYYY-MM-DD`). Each statement has one of four states: *verified* (checked in the code, or against a command that the check does not run), *inferred*, *unconfirmed* (a person must confirm it), or *proposed* (a change, not a fact).
- **Layers.** The documentation is split into layers, from the business function (L1) to the implementation (L2 onward), with an inventory (`inventory.json`) that lists the evidence.
- **Diagrams.** C4 diagrams are written as Structurizr DSL and PlantUML, and draw.io is supported. The exporters render them to SVG, and a linter checks the model.
- **Checks.** Scripts verify that the package is well formed, that the evidence points to real lines, and that the rendered outputs are self-contained and legible.

![Context diagram of the example in ejemplos/demo-library](ejemplos/demo-library/context.svg)

## Quick start

### Requirements

- Python 3.10 or later. The scripts use only the standard library.
- Docker (or a compatible container runtime), to export and render diagrams. The images are `structurizr/structurizr`, `plantuml/plantuml` and, for draw.io, `rlespinasse/drawio-desktop-headless`.
- Node 20.19 or later in 20.x, or 22.12 or later, only for the Mermaid checker. Run `npm ci --ignore-scripts` in `scripts/mermaid-check/`, and again after updating.

Run `python3 -I scripts/doctor.py` to see what is installed and which versions were tested (structurizr 2026.10.26, plantuml 1.2026.10, mermaid 11.17.2 at the time of this release).

### Install

Clone the repository and install it as a Claude skill:

```
git clone https://github.com/dbiscarr-tech/stratamap
cd stratamap
./install.sh --dry-run     # shows what would be written, copies nothing
./install.sh               # installs into ~/.claude/skills/stratamap
```

Install into a repository that will hold the documentation, with the adapters of your agents:

```
./install.sh --repo /path/to/your/repo --agent all
```

With `--repo` the tools go to `tools/stratamap/` inside the repository. `--agent` takes one agent (`claude`, `codex`, `cursor`, `copilot`, `gemini` or `agents`) or `all`.

The installer checks the manifest first and refuses to overwrite another version unless you pass `--force`. It refuses symbolic links and a committed `node_modules`.

The old Spanish names (`instalar.sh`, `--destino`, `--agente`, `--forzar`) still work until version 2.0.

### First use with an AI agent

1. Open the repository of the system in your agent (for example Claude Code).
2. Ask it to use the stratamap skill and to document a layer, for example: "Document L1 for the billing module, with evidence for every statement."
3. The agent writes the package under `docs/architecture-layers/` (or `docs/arquitectura-por-capas/` if the package is in Spanish).
4. Run the checks described below until they pass.

A person reviews the result. The statements marked *unconfirmed* are decisions for the owner of the system.

### Export and verify

```
python3 -I scripts/verify_package.py docs/architecture-layers --source .     # structure, IDs, states, evidence against the code (the deployed one: see SKILL.md)
python3 -I scripts/export_structurizr.py docs/architecture-layers/diagrams/<diagram>   # export and render the diagram
python3 -I scripts/verify_outputs.py docs/architecture-layers                # check the rendered outputs
python3 -I scripts/lint_diagrams.py structurizr docs/architecture-layers/diagrams/<diagram>/json/workspace.json
```

`export_structurizr.py` takes the folder that contains `workspace.dsl`. It runs in a temporary copy of the model, and its outputs are copied back.

`verify_package.py --repair` fixes the line references in the inventory and the documents when the code has moved and the anchor is still unique. Review the diff afterwards: a document may cite that line for something the inventory does not list, and it is rewritten too. A path written with `./` counts as the same citation; other forms of the same path (`a/../app.py`) do not. When a citation has other uses, the documents are left as they are and the warning names the file and line: it appears in that run only.

draw.io files are exported with `python3 -I scripts/export_drawio.py <file.drawio>`.

To deliver a package into the repository of the system it documents, `python3 -I scripts/deliver_to_repo.py <package> <repository>` creates a local branch and a commit. It never pushes and never opens a pull request.

### Self-test

```
python3 -I scripts/test_package.py
```

It runs offline and without Docker.

## Without copying it into the repository

Install the skill once, for your user:

```
./install.sh            # to ~/.claude/skills/stratamap; --force replaces an earlier version
```

This works for Claude Code. Other agents still need `--repo`. With this install, the `scripts/…` commands of this README are run with the skill's full path (`~/.claude/skills/stratamap/scripts/…`), never as a relative path from the system being documented.

In each documented repository keep only the package and a short workflow that runs the action, pinned by commit: copy `ci/github-uses-action.yml` or `ci/forgejo-uses-action.yml`. The action runs its own scripts over the repository, so a pull request cannot change the checker. It can still edit or remove the workflow, so review those changes.

The runner must reach github.com. The action has two inputs: `checks` (`verify outputs lint` by default; add `export` with Docker or Podman) and `mermaid` (`false` by default).

### Moving from a copy in the repository

1. Replace your workflow with one of the two templates. Each runs the checks of the copy-based template for the same host. The action's own defaults are fewer: they neither re-export the diagrams nor parse Mermaid. Azure Pipelines and the pre-commit hook have no action: if you use either, keep the copy.
2. Delete the copy: `git rm -r tools/stratamap`, and remove by hand what git does not track there (such as `node_modules`).
3. Remove the pre-commit hook if you installed it, and the adapters: the files marked `stratamap:generado` and the blocks between `<!-- stratamap:inicio -->` and `<!-- stratamap:fin -->`.
4. The documentation package stays where it is.

## What each check guarantees

| Check | Guarantees | Does not guarantee |
|---|---|---|
| `verify_package.py` | The package is well formed: the inventory and the documents agree, IDs are unique, states are valid, each evidence reference points to a line of the code that contains its anchor, section 5 links the source and the image of each diagram, and L4 has its reader/writer matrix or says why not. | That the documentation is right, complete (code that nobody documented is not detected), reviewed by the system owner, or that the business rules are correct. |
| `verify_outputs.py` | The SVG files are self-contained (no scripts, no external references), the Mermaid blocks are closed and valid (unless `--no-mermaid`), and the shape of the outputs is as expected. A line that looks like the opening of a Mermaid block and is not parsed as one fails, also in an example inside another code block or a comment. So does a line that opens a diagram as `::: mermaid` or as a `<pre>` or `<div>` tag with class `mermaid` (only a tag that starts the line and has its class on it; `CHANGELOG.md` 1.3.10 lists what is not seen). A `.md` or `.mmd` file that is not UTF-8 fails. An `.html`, `.htm` or `.xhtml` file fails, since its content is not checked. So does any file that is not `.md`, `.json`, `.svg`, `.png`, `.jpg`, `.jpeg`, `.gif`, `.webp`, `.pdf`, `.vsdx`, `.dsl`, `.drawio`, `.mmd` or `.puml` (`.DS_Store`, `Thumbs.db`, `desktop.ini`, `.order`, `.gitkeep`, `.gitignore` and `.gitattributes`, in any capitalization, are accepted by their name, without reading them; what is inside `.git` is not looked at by type). A `.puml`, `.dsl` or `.mmd` file that starts with markup (`<`), a `.drawio` that does not start as a draw.io file, and any file with `.svg.`, `.svgz.`, `.html.`, `.htm.`, `.xhtml.`, `.xht.`, `.shtml.` or `.xml.` before its last extension fail. `deliver_to_repo.py` rejects the same files before copying, and does not copy `.DS_Store`, `Thumbs.db` or `desktop.ini`. Only SVG and Mermaid content is read, and of the diagram sources only how they start (a script inside a valid draw.io file, or hidden behind unusual first characters, is not detected): active content inside another allowed type (raw HTML in Markdown, a script in a PDF) is not detected. The Mermaid check fails after `STRATAMAP_LIMITE_SEGUNDOS` (600 by default). | That the SVG matches the model. Use the re-export step for that. |
| `export_structurizr.py` | The model is validated, and the JSON, Mermaid and PlantUML outputs and the SVG are produced from it in a container with no network. | Anything about the content of the model beyond its syntax. |
| `lint_diagrams.py` | The model meets the linter's rules, including the age of the review date (`--max-dias`, 180 days by default). | The accuracy of each element. |
| `doctor.py --manifest` | The installed files match `MANIFEST.json`, and `scripts/` holds no unlisted Python code. | That the manifest itself was produced by a trusted author, or that there is no unlisted code in the subfolders of `scripts/`, in `node_modules` or in `__pycache__`. |
| `test_package.py` | The scripts, the installer and the adapters behave as described in their tests. | Behaviour that the tests do not cover, and draw.io with a real container (the CI of this repository exports the example with real Structurizr and PlantUML containers). |

## Security

stratamap is designed to read code that you do not trust.

- **Third-party code is read-only and never executed.** The scripts read the source; they do not run the project, its build, or its tests.
- **Export runs in Docker with no network.** The exporters run the images with `--network none` and work on a temporary copy of the model. Symbolic links are rejected, and outputs are copied back only as regular files.
- **Caveat: draw.io export.** `export_drawio.py` mounts the folder of the `.drawio` file directly (read/write), not a temporary copy. It refuses a symbolic link as the file, as an output or as a folder on the way; still, use it only on files you trust, or copy the file to a clean folder first.
- **Installer.** It refuses symbolic links in the target, committed `node_modules`, and overwriting another version without `--force`.
- **Delivery.** `deliver_to_repo.py` never pushes.

Report vulnerabilities as described in [SECURITY.md](SECURITY.md).

## CI

The templates in `ci/` run the deterministic checks on every pull request:

- `ci/github-actions.yml` (GitHub Actions): verifies the package, exports the diagrams and requires that the committed outputs are up to date. Needs Docker on the runner.
- `ci/azure-pipelines.yml` (Azure Pipelines): the same steps. Azure Repos Git ignores the `pr:` block, so add a *Build validation* branch policy on the main branch.
- `ci/forgejo-actions.yml` (Forgejo or Gitea Actions): verifies the package and the outputs without Docker and without Mermaid (`--no-mermaid`). The re-export step is commented out.
- `ci/github-uses-action.yml` and `ci/forgejo-uses-action.yml`: the checks of the template above for the same host, through the action, with nothing copied into the repository (see above).
- `ci/pre-commit.sh`: a git hook that runs the package checks when files in the package are staged. Install it with `cp tools/stratamap/ci/pre-commit.sh .git/hooks/pre-commit && chmod +x .git/hooks/pre-commit`. If the repository sets `core.hooksPath` (as husky does), git does not read `.git/hooks/`: put the hook where that setting says. It needs the tools in `tools/stratamap/` (`install.sh --repo`) and a git that has `checkout-index --ignore-skip-worktree-bits`. It checks a temporary copy of what is staged (the whole index, so the cited sources are the ones being committed; submodules are not copied, so a citation into one fails, and a package that holds one fails; so does a package file with the `working-tree-encoding` attribute), and fails the commit when a check fails. If you installed an older hook, copy it again.

The templates and the hook call `ci/check-package.sh`, which checks every package folder that exists (`docs/architecture-layers`, `docs/arquitectura-por-capas`) and fails when there is none. Its `export` and `lint` steps also fail on a `.dsl` file with no `workspace.dsl` in its folder or above (a fragment for `!include` goes under the folder of its model). This is partial: a model renamed under the folder of another `workspace.dsl` is not detected, and neither is one renamed to an extension other than `.dsl` when no file with an exported name (`workspace.json`, `structurizr-*`) is left. The git hook does not run `export` or `lint`: there only CI applies this rule. Adjust that script if your repository uses another folder.

**Not verified:** the CI templates for GitHub, Azure Pipelines, Forgejo and the pre-commit hook have not all been run end to end. Treat them as examples and check them in your system before relying on them.

Run the runner with no secrets: the job renders the model of the pull request and, with a copy in the repository, runs the scripts of the pull request too.

## Images

The exporters use these images. Override them with environment variables to pin a version or a digest:

- `STRATAMAP_IMG_STRUCTURIZR`
- `STRATAMAP_IMG_PLANTUML`
- `STRATAMAP_IMG_DRAWIO`

The older `DOCUMENTAR_IMG_*` names (version 0.3) still work. The images used by the CI of this repository are pinned by digest, for example:

```
STRATAMAP_IMG_STRUCTURIZR=structurizr/structurizr@sha256:8aebde645a7cc8d3b9e1e774cd6d75a84ce45d74ae70eb783876182fe7db31a2
STRATAMAP_IMG_PLANTUML=plantuml/plantuml@sha256:2cf2f097652701319e29b9e6a809e68d4ddb06fbeeb696705c097da8fa6d0507
```

The example digests are for reference; check that they are current before using them.

## Languages

stratamap works in English and Spanish.

- Documentation, templates and messages are in English by default. Packages in English use the folder `docs/architecture-layers`.
- Spanish is supported: a package in Spanish uses `docs/arquitectura-por-capas`, and the inventory declares its language.
- Packages made before version 1.0.0 without a declared language are read as Spanish, so they keep working.
- The Spanish aliases of the scripts and options work until 2.0. See `references/languages.md`.

## Updating

Update to a new version by cloning the new tag and running the installer with `--force`:

```
git clone --branch <tag> https://github.com/dbiscarr-tech/stratamap
cd stratamap
./install.sh --repo /path/to/your/repo --agent all --force
```

Read `CHANGELOG.md` first. Check the entry of the version you install.

The installer updates `tools/stratamap/`, not what you copied out of it:

- The pre-commit hook: copy `tools/stratamap/ci/pre-commit.sh` again. The installer warns when the hook git would run mentions stratamap (or its old name, `documentar-heredado`) and differs from the new one, or when git cannot say where the hooks are. It does not see a copy kept elsewhere, such as `.husky/pre-commit` called by husky's own hook: check those yourself.
- A workflow copied from `ci/`: compare it with the new template.
- A workflow that runs the action: change the pinned commit to that of the new release tag.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT. See [LICENSE](LICENSE).

