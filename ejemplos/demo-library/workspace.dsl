// Reference example (English). Fictitious system. Metadata: inventory.json. Language: model property "language" "en".
workspace "Library" "Book loans and return reminders (fictitious system)." {

    !identifiers hierarchical

    properties {
        "language" "en"
        "reviewed" "2026-12-19"
        "commit" "a1b2c3d"
        "branch" "main"
    }

    model {
        group "Who uses it" {
            reader = person "Reader" "Searches for books and requests loans."
            librarian = person "Librarian" "Records returns."
        }
        library = softwareSystem "Library" "Loans and return reminders." {
            group "Application" {
                web = container "Web application" "Search and loan screens." "Next.js"
                api = container "API" "Loan rules and reminders." "Node.js"
            }
            group "Data" {
                database = container "Database" "Books and loans." "PostgreSQL" "Database"
            }
        }
        group "Integrates with" {
            mail = softwareSystem "Mail server" "Sends the reminders." "External"
            identity = softwareSystem "Identity provider" "Validates sign-in." "External,Unconfirmed"
        }

        reader -> library.web "Requests loans" "HTTPS"
        librarian -> library.web "Records returns" "HTTPS"
        library.web -> library.api "Sends the operations" "JSON, HTTPS"
        library.api -> library.database "Reads and writes loans" "SQL"
        library.api -> mail "Sends return reminders" "SMTP"
        library.web -> identity "Validates access" "OIDC" "Unconfirmed"
    }

    views {
        systemContext library "Context" "Who uses the library and what it connects to." {
            title "Context · Library"
            include *
            autolayout tb 160 120
        }

        container library "Containers" "Which parts make up the library." {
            title "Containers · Library"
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
