// Standard visual style for Structurizr C4 models (see references/estilo-visual.md).
// Paste inside `views { ... }`. Reference example: ejemplos/demo-library/workspace.dsl
// Rules baked in: white boxes with a thick colored outline, text in the outline color, solid lines by default,
// dashed only for the states Unconfirmed («por confirmar») and Proposed («propuesto»), one color per kind of element.
// Tags work in English and Spanish: a model may use either set (references/languages.md).
        styles {
            element "Element" {
                fontSize 20
            }
            element "Person" {
                shape Person
                background #ffffff
                stroke #2e7d32
                color #2e7d32
                strokeWidth 3
            }
            element "Software System" {
                shape RoundedBox
                background #ffffff
                stroke #1168bd
                color #1168bd
                strokeWidth 3
            }
            element "Container" {
                shape RoundedBox
                background #ffffff
                stroke #1168bd
                color #1168bd
                strokeWidth 3
            }
            element "Component" {
                shape RoundedBox
                background #ffffff
                stroke #1168bd
                color #1168bd
                strokeWidth 3
            }
            element "Deployment Node" {
                background #ffffff
                stroke #64748b
                color #475569
                strokeWidth 2
            }
            element "Infrastructure Node" {
                shape RoundedBox
                background #ffffff
                stroke #64748b
                color #475569
                strokeWidth 3
            }
            element "Database" {
                shape Cylinder
            }
            element "Archivos" {
                shape Folder
            }
            element "Files" {
                shape Folder
            }
            element "Cola" {
                shape Pipe
            }
            element "Queue" {
                shape Pipe
            }
            element "Externo" {
                stroke #6b7280
                color #4b5563
            }
            element "External" {
                stroke #6b7280
                color #4b5563
            }
            element "Por confirmar" {
                border dashed
            }
            element "Unconfirmed" {
                border dashed
            }
            element "Propuesto" {
                border dashed
                stroke #b45309
                color #b45309
            }
            element "Proposed" {
                border dashed
                stroke #b45309
                color #b45309
            }
            element "Group" {
                fontSize 20
                stroke #9ca3af
                color #6b7280
                strokeWidth 2
                border solid
            }
            relationship "Relationship" {
                dashed false
                fontSize 20
                thickness 3
                color #444444
            }
            relationship "Por confirmar" {
                dashed true
            }
            relationship "Unconfirmed" {
                dashed true
            }
            relationship "Propuesto" {
                dashed true
                color #b45309
            }
            relationship "Proposed" {
                dashed true
                color #b45309
            }
        }
