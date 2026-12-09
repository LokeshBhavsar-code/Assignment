# System Design

## 1. Purpose and scope

The project lets a registered user save vehicles and expiry dates for PUC,
insurance, and licence documents. It generates an in-app reminder as a document
enters the five-day expiry window. The backend also exposes a dashboard summary
API.

The current browser UI is a simple registration/sign-in flow followed by a
vehicle and expiry-date form. The dashboard is currently an API response, not a
separate dashboard page.

## 2. High-Level Design (HLD)

HLD describes the system's main components and how requests and data move
between them.

```mermaid
flowchart LR
    Browser["Browser<br/>HTML, CSS, JavaScript"]
    DjangoPage["Django template view<br/>serves / and static files"]
    API["Django REST Framework<br/>URLs, permissions, views"]
    Serializers["Serializers<br/>validate and shape JSON"]
    Services["Services<br/>dashboard aggregation<br/>expiry reminder generation"]
    Command["Daily management command"]
    Database[("PostgreSQL in Docker<br/>SQLite for local development")]

    Browser -->|"GET /"| DjangoPage
    Browser -->|"JSON + JWT"| API
    API --> Serializers
    API --> Services
    Serializers --> Database
    Services --> Database
    Command --> Services
```

### Main components

| Component | Responsibility |
| --- | --- |
| Browser frontend | Collects registration, vehicle, and document-expiry data; calls same-origin APIs |
| Django template/static serving | Serves the form at `/` and its CSS/JavaScript |
| Users app | Registers users, authenticates credentials, and returns JWT tokens |
| Vehicles app | Stores vehicles and their PUC, insurance, and licence expiry dates |
| Notifications app | Creates, lists, and marks in-app notifications as read |
| Dashboard app | Aggregates vehicle and notification counts for one user |
| Reminder command | Finds documents expiring within five days and creates notifications |
| Database | Persists users, vehicles, documents, and notifications |

Docker Compose starts the Django backend and PostgreSQL. Django uses PostgreSQL
when `DATABASE_URL` or `POSTGRES_DB` is configured; without either, local
development uses SQLite. `DATABASE_URL` takes precedence and is suitable for
hosted PostgreSQL providers. The `POSTGRES_*` settings are used by Docker
Compose, where `POSTGRES_HOST=db` is the Compose service name; hosted services
must set `DATABASE_URL` to their provider's PostgreSQL connection URL. The
application refuses to fall back to the Compose-only `db` hostname on Render.

## 3. Database schema

The database schema describes persisted entities, their columns, relationships,
and constraints. Django migrations create and evolve these tables.

### Entity-Relationship (ER) diagram

```mermaid
erDiagram
    USER ||--o{ VEHICLE : owns
    VEHICLE ||--o{ VEHICLE_DOCUMENT : tracks
    USER ||--o{ NOTIFICATION : receives
    VEHICLE_DOCUMENT ||--o{ NOTIFICATION : causes

    USER {
        uuid id PK
        string username UK
        string email UK
        string first_name
        string last_name
        string phone_number
        string city
        boolean is_active
        boolean is_staff
        datetime created_at
        datetime updated_at
    }

    VEHICLE {
        bigint id PK
        uuid owner_id FK
        string make
        string model
        smallint year
        string registration_number UK
        string color
        datetime created_at
        datetime updated_at
    }

    VEHICLE_DOCUMENT {
        bigint id PK
        bigint vehicle_id FK
        string document_type
        date expiry_date
        datetime created_at
        datetime updated_at
    }

    NOTIFICATION {
        bigint id PK
        uuid user_id FK
        bigint document_id FK
        date expiry_date
        string title
        text message
        boolean is_read
        datetime created_at
    }
```

### Tables and constraints

| Table | Important columns | Rules and purpose |
| --- | --- | --- |
| `users` | UUID `id`, unique `username` and `email`, profile fields, Django authentication fields | Custom Django user account. Passwords are stored as Django password hashes. |
| `vehicles_vehicle` | `owner_id`, make, model, year, `registration_number`, color, timestamps | A vehicle belongs to one user. Registration number is globally unique. Deleting its owner cascades to their vehicles. |
| `vehicles_vehicledocument` | `vehicle_id`, `document_type`, `expiry_date`, timestamps | One expiry record per vehicle and document type. Types are `puc`, `insurance`, or `licence`. |
| `notifications_notification` | `user_id`, `document_id`, expiry-date snapshot, title, message, `is_read`, creation time | An in-app reminder delivered to a user. A document/expiry-date pair can generate only one notification. |

`VehicleDocument.vehicle_id` and `Notification.document_id` use cascading deletes.
The notification also has a direct `user_id` foreign key for efficient
user-scoped listing. The reminder service sets this to the vehicle owner.

The dashboard does not have a database table; its values are calculated from
vehicle and notification records.

## 4. Low-Level Design (LLD)

LLD explains how the implementation responsibilities are divided within the
apps and how an individual request is processed.

### App responsibilities

- **`users`**: user model, registration/login/profile serializers, authentication
  services, and endpoints.
- **`vehicles`**: `Vehicle` and `VehicleDocument` models, validation, and
  owner-scoped CRUD viewsets.
- **`notifications`**: notification model and serializer, user-scoped API views,
  reminder generation service, and management command.
- **`dashboard`**: summary service, response serializer, and authenticated
  summary endpoint.
- **`config`**: Django settings and top-level URL routing.
- **`Frontend`**: the simple HTML form and its JavaScript/CSS assets.

### Request flows

#### Register and save a vehicle

1. The browser posts registration details to `/users/register/`.
2. The users view validates the payload and creates a user with a hashed
   password.
3. The response includes an access token; the frontend uses it as a Bearer
   token for later requests.
4. The frontend posts vehicle details to `/api/vehicles/`. The backend assigns
   the authenticated user as owner; clients cannot choose another owner.
5. The frontend posts one document record for each expiry date to
   `/api/vehicle-documents/`.
6. The document endpoint verifies the selected vehicle belongs to the
   authenticated user.

#### Generate an expiry reminder

1. A scheduler runs `python manage.py generate_expiry_notifications` daily.
2. `ExpiryNotificationService` selects documents with an expiry date after
   today and no more than five days away.
3. For each match, it creates an in-app notification for the vehicle owner.
   On the day configured by `EXPIRY_REMINDER_DAYS` (2 days by default), it
   also emails the vehicle owner using `DEFAULT_FROM_EMAIL` and the configured
   Django email backend.
4. `get_or_create` and a database uniqueness constraint prevent duplicate
   in-app reminders; `email_sent_at` prevents repeat emails for the same
   document and expiry date.
5. The user can retrieve the reminder from `/api/notifications/` and mark it
   read.

The project includes the command but does not configure a scheduler. A host
scheduler, such as Windows Task Scheduler or cron, must invoke it daily.
Set `EMAIL_BACKEND`, `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`,
`EMAIL_HOST_PASSWORD`, `EMAIL_USE_TLS`, and `DEFAULT_FROM_EMAIL` in `.env` to
configure SMTP delivery. `.env.example` lists the expected variables.

### Layer responsibilities

| Layer | Responsibility |
| --- | --- |
| URL configuration | Maps a URL and HTTP method to a view |
| Permission classes and querysets | Require authentication and scope records to the current user |
| View/viewset | Coordinates the request and response |
| Serializer | Validates input and converts model data to/from JSON |
| Service | Holds reusable domain operations such as reminder generation or dashboard aggregation |
| Model | Defines persisted fields, relationships, and database constraints |

## 5. API reference

### Authentication

Registration and login are public. Other API endpoints require the JWT access
token in this header:

```http
Authorization: Bearer <access-token>
```

Registration and login return `access`, `refresh`, and a serialized `user`.
There is currently no refresh-token endpoint.

### Users

#### `POST /users/register/`

Creates an account and returns `201 Created`.

```json
{
  "username": "sam",
  "email": "sam@example.com",
  "first_name": "Sam",
  "last_name": "Patel",
  "phone_number": "9876543210",
  "city": "Pune",
  "password": "Secure@123"
}
```

#### `POST /users/login/`

Accepts `username` and `password`; returns access and refresh tokens on success.

#### `GET /users/profile/`

Returns the current user's profile.

### Vehicles

#### `GET /api/vehicles/`

Lists only the authenticated user's vehicles.

#### `POST /api/vehicles/`

Creates a vehicle. The server assigns the owner from the token.

```json
{
  "make": "Honda",
  "model": "City",
  "year": 2022,
  "registration_number": "MH12AG7256",
  "color": "White"
}
```

`GET`, `PUT`, `PATCH`, and `DELETE /api/vehicles/{id}/` operate only on a
vehicle owned by the authenticated user.

### Vehicle documents

#### `GET /api/vehicle-documents/`

Lists document-expiry records for the authenticated user's vehicles.

#### `POST /api/vehicle-documents/`

Creates a document record for an owned vehicle. Dates use ISO format
`YYYY-MM-DD`.

```json
{
  "vehicle": 1,
  "document_type": "puc",
  "expiry_date": "2026-12-25"
}
```

`document_type` accepts `puc`, `insurance`, or `licence`. Only one record of
each type is allowed per vehicle. Use `GET`, `PUT`, `PATCH`, and
`DELETE /api/vehicle-documents/{id}/` to manage an owned record.

### Notifications

#### `GET /api/notifications/`

Lists notifications belonging to the authenticated user. Each response
includes the vehicle registration number and document type.

#### `POST /api/notifications/{id}/read/`

Marks an owned notification as read. Returns `404 Not Found` when the
notification does not belong to the requester or does not exist.

### Dashboard

#### `GET /api/dashboard/`

Returns a summary for the authenticated user:

```json
{
  "vehicle_count": 1,
  "unread_notification_count": 1,
  "recent_notifications": []
}
```

`recent_notifications` contains up to five recent notification objects.

### Common responses

- `200 OK`: successful read or update.
- `201 Created`: successful registration or creation.
- `400 Bad Request`: invalid input, such as a duplicate document type.
- `401 Unauthorized`: missing or invalid JWT.
- `404 Not Found`: requested record is missing or not owned by the requester.

## 6. Operational notes

- Migrations are applied when the Docker backend starts.
- Docker builds collect static files; the browser frontend is served from the
  same origin as the API.
- Notifications are in-app records only. No email, SMS, or browser push
  transport is implemented.
- The frontend stores the JWT access token in browser `localStorage`. Keep
  client-side code and dependencies trusted; for a production deployment,
  review the authentication and token-storage strategy.
