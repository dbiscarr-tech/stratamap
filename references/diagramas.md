# Architecture diagrams

Origin: a test in a documentation lab (review against the Azure Well-Architected diagram guide, the C4 model and C4 review checklists).

An architecture diagram is versioned documentation: it lives in the system's repository, is reviewed by pull request, and can be regenerated or edited. An image without its source does not count as documentation.

## Rules

1. **The source lives in the repository, the drawing is derived.** Allowed formats: Structurizr model (`.dsl`) for C4, `.drawio` for deployment and network in Azure, Mermaid for sequences and entity relations. It is exported to SVG or PNG to read; the image alone is never edited.
2. **One diagram, one level and one purpose.** Levels: context, containers, components, deployment (one per environment), sequence. Do not mix levels. Maximum 15 elements per diagram; if it has more, split it.
3. **Metadata inside the diagram:** title, purpose, level, source (repository and commit or query), review date and status (draft, reviewed). A review date more than 180 days old (this and the 15-element limit are starting guidance: adjust them to your context) is treated as outdated.
4. **Every arrow says what it does and with which technology.** Vague labels ("uses", "calls", "connects") are prohibited. Valid example: "Queries academic data · SOAP/HTTPS".
5. **Every element shows the service and its instance** (resource type and real name).
6. **Azure:** official Azure icons (the `azure2` catalog of draw.io), not cropped or rotated, with the service name nearby. The subscription, the resource group and the virtual network are drawn as boundaries. If a service is publicly accessible, it is drawn outside the virtual network.
7. **Fact, unconfirmed or judgement.** What was not checked against the code or against the environment is drawn with a dotted border and the word "unconfirmed". A relation that was not checked is not drawn as if it were.
8. **Legend always, in a line of text under the diagram** (colors, shapes, borders and dotted line). The legend image that Structurizr generates is not used: it is as large as the diagram and is removed when exporting. The line starts with «Legend:» (`verify_package.py` warns when an image of section 5 has none under it).
9. **Choose the views by the type of system, not by habit.** In own code (Spring Boot, Next.js) the context, container and component views are useful. In an **installed product** (GLPI, a Git platform) the code component level describes nothing: the architecture is in the customization map (the vendor core versus plugins, and the organization's own configuration and themes), the integrations (identity, email, agents, API), the key data flows, the scheduled tasks and the deployment. A view with fewer than 4 elements is not published: it is merged into another or discarded.
10. **The outputs are verified before delivery:** the SVG carries its icons embedded (no `file://`, `http` or `img/` paths), and every Mermaid block parses without error. A Mermaid diagram goes in a code fence (not `:::` nor a `<pre>` or `<div>` tag), and its Markdown is UTF-8. The documentation holds only `.md`, `.json`, `.svg`, `.png`, `.jpg`, `.jpeg`, `.gif`, `.webp`, `.pdf`, `.vsdx`, `.dsl`, `.drawio`, `.mmd` and `.puml` files (and `.DS_Store`, `Thumbs.db`, `desktop.ini`, `.order`, `.gitkeep`, `.gitignore`, `.gitattributes`): no HTML pages and no other type. An SVG is exported with `export_drawio.py` (draw.io) or `export_structurizr.py` (C4), never edited by hand; if the output is wrong, the script is fixed. In Mermaid, do not write `;` inside a text (it separates instructions), and labels with parentheses, commas or signs go in quotes.
11. **No secrets or findings in the repository.** A diagram carries no credentials, keys or sensitive internal addresses. Security findings go in a separate document, outside the documentation repository, with the secrets reported without their value.

## How it is checked

`lint_diagrams.py` automatically applies rules 2 to 5, 8 and 9 (views with fewer than 4 elements) to `.drawio` files and to the JSON exported by Structurizr (the Structurizr checks include: every person and system appears in the context view, S15, every model element appears in some view, names up to 30 and descriptions up to 80 characters (S12 and S14), solid arrows by default, and border color on every person, system, container and component, S16, which includes the deployment nodes; a theme does not count, because it is loaded from outside and the check reads only the styles of the model). `verify_outputs.py` applies rule 10: self-contained SVG, Mermaid that parses and image proportion. The appearance is in `estilo-visual.md`. It fails on incomplete metadata, icons outside the verified catalog, unlabeled arrows or views without a description; it warns about vague labels, outdated diagrams or diagrams with too many elements.

It does not check that the content is true: that is done by the pull request review, which checks each claim against the code or the environment (in the test, 6 of 17 claims in the first draft were wrong).

## What is left out

- Online drawing tools that do not keep the source in the repository.
- Diagrams made only with an AI and not verified against the system.
- AI-generated documentation without review: it serves as a draft, not as a deliverable.
