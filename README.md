# Amar Prerna Foundation Django Website

## Main website

The main Django site is configured by `config/` and managed through the
root `manage.py`. Its applications live in `apps/NGOapp/` and
`apps/admin_panel/`. App labels and migration history remain `NGOapp` and
`admin_panel`.

Install the main-site dependencies and run the checks with:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py check
python manage.py runserver
```

Set local credentials in `.env`; `.env.example` lists the expected
variables without containing credentials. Keep the existing `db.sqlite3`
and `media/` files when working with the populated site.

## Separate receipt backend

`snehasadan_backend/` is a separate Django project with its own
`manage.py`, settings, requirements, and receipt templates. Its
dependencies are listed in `snehasadan_backend/requirements.txt`.
