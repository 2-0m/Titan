# P03 relational model

Alembic revision 0001. The same SQLAlchemy metadata creates SQLite and PostgreSQL tables. All relationships use integer foreign keys. Labels are stored in the database.

## Academic catalog

```mermaid
erDiagram
    units o|--o{ units : parent
    units o|--o{ users : membership
    years ||--o{ terms : contains
    terms ||--o{ subjects : offers
    units ||--o{ subjects : serves
    units {
        int id PK
        int parent FK
        string kind
        string name
        string identity UK
    }
    users {
        int id PK
        string login UK
        string name
        int unit FK
        string password
        boolean active
        int created
    }
    years {
        int id PK
        string name UK
    }
    terms {
        int id PK
        int year FK
        string name
    }
    subjects {
        int id PK
        int term FK
        int unit FK
        string name
    }
```

A membership points to one current unit. Its ancestors give stage, shift, section and group where configured. The bootstrap owner has no student unit. Transfer audit events record old and new IDs. There are no hardcoded enrollment rows.

## Administration

```mermaid
erDiagram
    users ||--o{ grants : receives
    roles ||--o{ grants : defines
    units o|--o{ grants : scope
    users ||--o{ appointments : represents
    units ||--o{ appointments : scope
    users o|--o{ events : actor
    users o|--o{ events : target
    units o|--o{ events : scope
    roles {
        int id PK
        string name UK
        int rank
        string permissions
        boolean builtin
    }
    grants {
        int id PK
        int user_id FK
        int role FK
        int scope FK
        string identity UK
    }
    appointments {
        int id PK
        int user_id FK
        int scope FK
        int appointed
        int ended
    }
    events {
        int id PK
        int actor FK
        int target FK
        int scope FK
        string action
        int created
    }
```

## Authentication and admission

```mermaid
erDiagram
    users ||--o{ sessions : owns
    sessions ||--o{ refreshes : rotates
    users ||--o{ codes : redeems
    users ||--o{ previews : reviews
    sessions {
        int id PK
        int user_id FK
        string access UK
        int expires
        int deadline
        boolean revoked
        int created
    }
    refreshes {
        int id PK
        int session_id FK
        string digest UK
        boolean used
    }
    codes {
        int id PK
        int user_id FK
        string digest UK
        string purpose
        int expires
    }
    previews {
        int id PK
        int actor FK
        string digest UK
        string file_hash
        int expires
    }
    limits {
        int id PK
        string bucket UK
        int count
        int expires
    }
```

The independent limits table counts hashed IP/category buckets. Password and token fields store hashes. Integer timestamps are Unix seconds. No institutional database table stores lecture files, local tasks, PDFs or model conversations.
