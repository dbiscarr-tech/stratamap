# Visual style of architecture diagrams

Complements `diagramas.md` (what a diagram must have) with **how it looks**. It comes from a review of the first drawings (images too large, no borders and too much text) and from three references that were studied and adjusted in a lab.

## References behind the style

| Reference | What is taken from it |
|---|---|
| [Container diagram from c4model.com](https://c4model.com/diagrams/container) (CC BY 4.0 license) | **White boxes with a thick colored border** and text in the same color; shape by type (person, cylinder for databases); the system as a labeled frame; descriptions of 1 to 3 lines; title and source at the bottom |
| [Basic App Service architecture, Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/web-apps/app-service/architectures/basic-web-app) | **Almost no text inside the diagram:** a name of 2 or 3 words with its icon; **groups in labeled gray frames**; the flow detail goes in a numbered list outside the image |
| [Mermaid documentation: C4 and `architecture-beta`](https://mermaid.js.org/syntax/c4.html) | Each element is declared with a short name and a single description line; boundaries (`Boundary`) to group; in `architecture-beta` each piece is just an icon and a title, with its position fixed by hand. It was discarded as a format: its C4 diagrams are experimental and do not support labels on relations |

Third-party images are not copied: they are linked.

## Measurable rules

| # | Rule | How it is checked |
|---|---|---|
| E1 | **White boxes with a 3 px colored border and text in the same color.** No dark fill | Template `estilos-structurizr.dsl` |
| E2 | **One color per type:** person, green; own system or container, blue; external, gray; proposed, amber; deployment and infrastructure nodes, blue-gray | Template |
| E3 | **Short text:** name up to 30 characters, description up to 80, relation label up to 40 plus the technology (thresholds to be calibrated with more examples: they were set by looking at the pilot). The rest goes in the document tables | Lint S12 and S14 |
| E4 | **Shape by type** (element tag): person; cylinder for databases, caches, series and traces (`Database`); folder for files, objects and image registries (`Files`); horizontal cylinder for queues (`Queue`); rounded box for everything else. The color says whose it is; the shape, what it is | Template |
| E5 | **Group in labeled gray frames** when there are 6 or more elements (`group` in Structurizr): who uses it, what it provides, what it integrates with. Person and system frames are only shown in the context view; in containers, the containers are grouped, inside the system | Review |
| E6 | **Solid lines by default;** dotted only for `unconfirmed` and `proposed` | Lint S13 |
| E7 | **Almost square proportion:** between 0.6 and 2 in width over height, and up to 2200 px wide. A wider diagram is shrunk to half on screen and the text becomes unreadable | `verify_outputs.py` (V03, warning; SVG and PNG) |
| E8 | **Short title** with the level and the system; the legend goes as a line of text under the diagram, not as an image | `verify_package.py` P11 (warning: a «Legend:» line under each image); the title, review |
| E9 | **Images are shown with a border and open at full size** with one click | Viewer |

## Inside the image

The exporter adds to each Structurizr diagram (the PlantUML and SVG output, not Mermaid or draw.io) a footer with the level, the source (branch and commit), the review date and the status (`status` in the model properties; without it, `draft`), and writes `unconfirmed` or `proposed` in the boxes and arrows that carry that tag. The purpose is the view's description, which goes in the title. The footer repeats what the model declares, without checking it, and travels with the image: before sharing it, check that the branch does not name clients or cases.

The default orientation is vertical (`autolayout tb`), which is closer to the proportion in E7.

## Font size

The font for boxes, arrows and frames is 20 (`fontSize` in the template). At 24, the Structurizr default, it looks large compared with the shapes, and long descriptions are cut into two lines.

## Spacing

The exporter leaves at least 55 px between levels and 25 between elements in left-to-right diagrams, and 40 between levels and 35 between elements in top-to-bottom diagrams (the minimums are smaller in vertical; a larger value set by the model is kept): with what Structurizr derives from `autolayout`, the boxes and labels end up cramped.

## Tables

Tables are the main part of the documentation and read badly when the width does not follow the content.

| # | Rule | How it is checked |
|---|---|---|
| T1 | **Up to 6 columns.** With more, the table is split or the detail becomes a paragraph | `verify_package.py` P07 (warning) |
| T2 | **A cell does not exceed 260 characters.** If it does, it is a paragraph | P07 |
| T3 | **Short columns first** (ID, type, status) and long text columns after; the evidence goes last | Review |
| T4 | **The width follows the content:** short columns fit their text and long ones share the rest according to how much text they carry. The viewer does this; in another medium it is set by hand | Viewer |

## Reference example

`ejemplos/demo-library/` in the package: a fictitious system with its Structurizr model and its documentation. It is the example to imitate; if the style changes, it is updated.
