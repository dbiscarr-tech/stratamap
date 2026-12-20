// Base de un modelo de Structurizr con el estilo visual estándar. Reemplazar los <...>.
workspace "Biblioteca" "Préstamo de libros y avisos de devolución (sistema ficticio)." {

    !identifiers hierarchical

    properties {
        "revisado" "2026-12-19"
        "commit" "a1b2c3d"
        "rama" "main"
    }

    model {
        lector = person "Lector" "Busca libros y pide préstamos."
        bibliotecario = person "Bibliotecario" "Registra devoluciones."
        biblioteca = softwareSystem "Biblioteca" "Préstamos y avisos de devolución."
        correo = softwareSystem "Servidor de correo" "Envía los avisos." "Externo"
        identidad = softwareSystem "Proveedor de identidad" "Valida el inicio de sesión." "Externo,Por confirmar"

        lector -> biblioteca "Pide préstamos" "HTTPS"
        bibliotecario -> biblioteca "Registra devoluciones" "HTTPS"
        biblioteca -> correo "Avisa de devoluciones" "SMTP"
        biblioteca -> identidad "Valida el acceso" "OIDC"
    }

    views {
        systemContext biblioteca "Contexto" "Quién usa la biblioteca y con qué se relaciona." {
            title "Contexto · Biblioteca"
            include *
            autolayout lr 220 180
        }

// Standard visual style for Structurizr C4 models (see propuesta-estandar/estilo-visual.md).
// Paste inside `views { ... }`. Reference example: ejemplos/demo-biblioteca/workspace.dsl
// Rules baked in: white boxes with a thick colored outline, text in the outline color, solid lines by default,
// dashed only for the states «por confirmar» and «propuesto», one color per kind of element.
        styles {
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
                stroke #9ca3af
                color #6b7280
                strokeWidth 2
                border solid
            }
            relationship "Relationship" {
                dashed false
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
