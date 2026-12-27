// Base of a Structurizr model with the standard visual style. Replace the <...> placeholders.
workspace "<System>" "<What it is, one line.>" {

    !identifiers hierarchical

    properties {
        "language" "en"
        "reviewed" "YYYY-MM-DD"
        "commit" "<hash>"
        "branch" "<branch>"
        "default-branch" "<name: same | what differs, security matters apart | unconfirmed>"
        "status" "draft"
    }

    model {
        user = person "<User>" "<What they do.>"
        system = softwareSystem "<System>" "<What it does, up to 80 characters.>"
        external = softwareSystem "<External system>" "<What it is used for.>" "External"

        user -> system "<What they do>" "<HTTPS>"
        system -> external "<What it asks for>" "<REST API>"

        // With 6 or more elements, group them in labelled frames (rule E5). Example:
        // group "External systems" {
        //     mail = softwareSystem "<Mail>" "<Sends the reminders.>" "External"
        //     identity = softwareSystem "<Identity>" "<Signs the user in.>" "External"
        // }
    }

    views {
        systemContext system "Context" "<Who uses it and what it connects to.>" {
            title "Context · <System>"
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
