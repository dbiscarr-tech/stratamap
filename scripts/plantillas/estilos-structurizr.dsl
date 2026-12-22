// Standard visual style for Structurizr C4 models (see propuesta-estandar/estilo-visual.md).
// Paste inside `views { ... }`. Reference example: ejemplos/demo-biblioteca/workspace.dsl
// Rules baked in: white boxes with a thick colored outline, text in the outline color, solid lines by default,
// dashed only for the states «por confirmar» and «propuesto», one color per kind of element.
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
            element "Cola" {
                shape Pipe
            }
            element "Externo" {
                stroke #6b7280
                color #4b5563
            }
            element "Por confirmar" {
                border dashed
            }
            element "Propuesto" {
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
            relationship "Propuesto" {
                dashed true
                color #b45309
            }
        }
