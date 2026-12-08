# Vehicle Expiry Reminder

A Django app for registering vehicles, tracking PUC, insurance, and licence
expiry dates, and viewing in-app reminders. The app includes a simple web form,
JWT-authenticated APIs, and a dashboard.

## Get started

From the project folder, pull the latest changes if this is an existing clone:

```powershell
git pull
```

Create the local environment file if it does not exist:

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

Generate a signing key and put its output in `.env` as `DJANGO_SECRET_KEY`.
Also replace `POSTGRES_PASSWORD` with a strong, unique value:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

Build and start the app:

```powershell
docker compose up --build -d
docker compose ps
```

The backend applies database migrations on startup. Open the form at
**http://localhost:8000/**.

## Useful commands

Run tests in the backend container:

```powershell
docker compose exec -T backend python -m pytest
```

Or, using the container name directly:

```powershell
docker exec -it django_backend python -m pytest
```

Check Django and view backend logs:

```powershell
docker compose exec -T backend python manage.py check
docker compose logs -f backend
```

Stop the app:

```powershell
docker compose down
```

Keep `.env` private; it is ignored by Git. See
[docs/system-design.md](docs/system-design.md) for the database schema, diagrams,
architecture, and API details.
