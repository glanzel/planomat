# planomat
Vote Decsision Making Tool in Python

## Install Local:
requierements:
- python
- npm
- copy data/.env.template to data/.env  
- set DEBUG=True in data/.env (optional: otherwise collectstatic)

python -m pip install poetry  
poetry config virtualenvs.in-project true #optional#  
poetry install
poetry run python manage.py tailwind install  
poetry run python manage.py makemigrations  
poetry run python manage.py migrate  
poetry run python manage.py createsuperuser  

## Insert Test Data (optional)
poetry run python tests/populate_comparison_data.py

## Start local:
poetry run python manage.py tailwind start  
poetry run python manage.py collectstatic (optional if not in DEBUG mode)
// or poetry run python manage.py tailwind build  
poetry run python manage.py runserver  

## CI, Tests und Renovate
Die CI läuft über `.github/workflows/ci.yml` (Django-Checks/Tests, Tailwind-Build, Docker-Smoke-Test, Playwright-E2E).
Die Renovate-Einrichtung inklusive Branch-Protection-Schritten ist in `docs/renovate.md` beschrieben.

Lokale E2E-Tests:
```bash
cp data/.env.template data/.env
poetry run python manage.py migrate
poetry run python manage.py seed_e2e_data
poetry run python manage.py tailwind install && poetry run python manage.py tailwind build
poetry run python manage.py runserver 127.0.0.1:8000
# in einem zweiten Terminal:
cd e2e && npm ci && npx playwright install chromium && npm test
```


