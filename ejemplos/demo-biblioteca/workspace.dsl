// Ejemplo de referencia (español). Sistema ficticio. Metadata: inventory.json. Language: model property "language" "es".
workspace "Biblioteca" "Préstamo de libros y recordatorios de devolución (sistema ficticio)." {

    !identifiers hierarchical

    properties {
        "language" "es"
        "reviewed" "2026-12-22"
        "commit" "a1b2c3d"
        "branch" "main"
    }

    model {
        group "Quién la usa" {
            reader = person "Lector" "Busca libros y pide préstamos."
            librarian = person "Bibliotecario" "Registra devoluciones."
        }
        library = softwareSystem "Biblioteca" "Préstamos y recordatorios." {
            group "Aplicación" {
                web = container "Aplicación web" "Búsqueda y préstamos." "TypeScript"
                api = container "API" "Préstamos y recordatorios." "Python"
            }
            group "Datos" {
                database = container "Base de datos" "Libros y préstamos." "PostgreSQL" "Database"
            }
        }
        group "Se integra con" {
            mail = softwareSystem "Servidor de correo" "Envía los recordatorios." "External"
            identity = softwareSystem "Proveedor de identidad" "Valida el inicio de sesión." "External,Unconfirmed"
        }

        reader -> library.web "Pide préstamos" "HTTP"
        librarian -> library.web "Registra devoluciones" "HTTP"
        library.web -> library.api "Envía las operaciones" "JSON, HTTP"
        library.api -> library.database "Lee y escribe préstamos" "SQL"
        library.api -> mail "Envía recordatorios" "SMTP"
        library.web -> identity "Valida el acceso" "OIDC" "Unconfirmed"
    }

    views {
        systemContext library "Context" "Quién usa la biblioteca y con qué se conecta." {
            title "Contexto · Biblioteca"
            include *
            autolayout tb 160 120
        }

        container library "Containers" "Qué partes forman la biblioteca." {
            title "Contenedores · Biblioteca"
            include *
            autolayout tb 120 100
        }

// Standard visual style for Structurizr C4 models (see references/estilo-visual.md).
// Paste inside `views { ... }`. Reference example: ejemplos/demo-library/workspace.dsl
// Rules baked in: white boxes with a thick colored outline, text in the outline color, solid lines by default,
// dashed only for the states "Unconfirmed" and "Proposed", one color per kind of element.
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
            element "Files" {
                shape Folder
            }
            element "Queue" {
                shape Pipe
            }
            element "External" {
                stroke #6b7280
                color #4b5563
            }
            element "Unconfirmed" {
                border dashed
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
            relationship "Unconfirmed" {
                dashed true
            }
            relationship "Proposed" {
                dashed true
                color #b45309
            }
        }
    }
}
