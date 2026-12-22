// Base de un modelo de Structurizr con el estilo visual estándar. Reemplazar los <...>.
workspace "Biblioteca" "Préstamo de libros y avisos de devolución (sistema ficticio)." {

    !identifiers hierarchical

    properties {
        "revisado" "2026-12-19"
        "commit" "a1b2c3d"
        "rama" "main"
    }

    model {
        group "Quién la usa" {
            lector = person "Lector" "Busca libros y pide préstamos."
            bibliotecario = person "Bibliotecario" "Registra devoluciones."
        }
        biblioteca = softwareSystem "Biblioteca" "Préstamos y avisos de devolución." {
            group "Aplicación" {
                web = container "Aplicación web" "Pantallas de búsqueda y préstamo." "Next.js"
                api = container "API" "Reglas de préstamo y avisos." "Node.js"
            }
            group "Datos" {
                base = container "Base de datos" "Libros y préstamos." "PostgreSQL" "Database"
            }
        }
        group "Se integra con" {
            correo = softwareSystem "Servidor de correo" "Envía los avisos." "Externo"
            identidad = softwareSystem "Proveedor de identidad" "Valida el inicio de sesión." "Externo,Por confirmar"
        }

        lector -> biblioteca.web "Pide préstamos" "HTTPS"
        bibliotecario -> biblioteca.web "Registra devoluciones" "HTTPS"
        biblioteca.web -> biblioteca.api "Envía las operaciones" "JSON, HTTPS"
        biblioteca.api -> biblioteca.base "Lee y escribe préstamos" "SQL"
        biblioteca.api -> correo "Avisa de devoluciones" "SMTP"
        biblioteca.web -> identidad "Valida el acceso" "OIDC" "Por confirmar"
    }

    views {
        systemContext biblioteca "Contexto" "Quién usa la biblioteca y con qué se relaciona." {
            title "Contexto · Biblioteca"
            include *
            autolayout tb 160 120
        }

        container biblioteca "Contenedores" "Qué piezas forman la biblioteca." {
            title "Contenedores · Biblioteca"
            include *
            autolayout tb 120 100
        }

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
    }
}
