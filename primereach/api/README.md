# Prime Reach API

```text
api/
  manage.py
  seed.py
  db.sqlite3
  requirements.txt
  api/
    settings.py
    urls.py
    asgi.py
    wsgi.py
  inventory/
    models.py
    views.py
    serializers.py
    urls.py
    admin.py
    services.py
    permissions.py
    migrations/
    static/inventory/no-image.svg
```

The existing database and superuser were preserved during the move. The inventory app retains its original internal `products` label so existing migrations, tables, admin links, and permissions continue to work.

## Local setup

Run from `primereach/api` in PowerShell:

```powershell
python -m pip install -r requirements.txt
python manage.py migrate
python seed.py --configure-ui
python manage.py runserver 127.0.0.1:8000
```

`seed.py` defines 20 dummy SKUs with categories, brands, principals, PHP prices, piece and carton units, NEW/PROMO flags, and varied opening stock. Repeated runs preserve existing products and stock movements. Opening balances are recorded in the stock audit trail. All missing images use the bundled No Image Available SVG. Data and pack conversions are for development only.

`--configure-ui` creates the Nuxt service account. Its token and the backend origin are written to the sibling `ui/.env` as private Nuxt runtime configuration. Without a user identity, this token can only read products, principals, categories, and brands. For signed-in users, Nuxt forwards the verified session email; Django resolves the current workspace role on each request. Browser identity headers are never forwarded. Existing Google sign-in settings are preserved. Run without this option to seed data only. `python manage.py seed_catalog` also delegates to `seed.py`.

Start/restart the frontend from `primereach/ui` using `pnpm.cmd dev`. Sign in with Google and open **Inventory**. The Nuxt server checks the signed-in session before requesting Django data at `http://127.0.0.1:8000`. The read-only token stays on the server. Search, principal/category/brand/status filters, sorting, unit prices, stock states, and pagination are supported.

Admin: <http://127.0.0.1:8000/admin/>. Use the existing `admin` account. On a fresh database run `python manage.py createsuperuser`; change a password with `python manage.py changepassword admin`.

## API and stock

The **Roles** tab lists Name, Email, and Role. Migrations and `seed.py` add `Jo Renlee S. Luna / jorenlee.luna@lsu.edu.ph / Super Admin` without overwriting an existing assignment. Sign in with that Google email to manage access.

| Role | Access |
| --- | --- |
| Super Admin | Add/edit all role assignments and delete role entries |
| Admin | Manage workspace data and Admin/Staff assignments; cannot delete roles or grant/edit Super Admin access |
| Staff | View only |

Unassigned Google users default to Staff. Deleting a role assignment returns that user to Staff. The last Super Admin cannot be deleted or demoted. Existing Django superusers retain maintenance access. Role checks happen on every API request, so changes do not depend on signing in again. `/api/roles/` supports GET/POST, `/api/roles/{id}/` supports GET/PUT/PATCH/DELETE subject to these permissions, and `/api/roles/me/` returns the caller's role and available actions. Nuxt exposes matching routes under `/api/roles/` and requires same-origin requests for writes.

| Endpoint | Purpose |
| --- | --- |
| `/api/products/` | SKU catalog, prices, stock, placeholder image URLs |
| `/api/principals/` | Manufacturer/distributor filters |
| `/api/categories/` | Category filters |
| `/api/brands/` | Brand filters |
| `/api/product-units/` | Selling units and PHP prices |
| `/api/products/{id}/adjust-stock/` | POST signed piece quantity, reference, and notes |
| `/api/stock-movements/` | Read-only audit history |

Workspace Admin and Super Admin can create and update catalog records. Workspace Staff can only view data. Anonymous visitors cannot access inventory. Django admin uses session authentication; service calls use `Authorization: Token <token>`. HTTP Basic authentication is available for local development.

Stock and reorder levels are in base pieces. Receive two cartons of 50 pieces with `{"quantity":100,"reference":"DELIVERY-001"}`; issue one carton with `{"quantity":-50}`. Add Stock Movements in admin to change balances. Negative resulting stock is rejected. History cannot be edited or deleted; correct mistakes with a compensating movement. Archive products with `is_active=false`.

Results contain `count`, `next`, `previous`, and `results`, with 50 rows per page. Relationship filters use numeric IDs. Product filters: `search`, `principal`, `category`, `brand`, `is_new`, `is_promo`, `is_active`, `low_stock`, `ordering`, and `page`.

## Checks

```powershell
python manage.py check
python manage.py test
python manage.py makemigrations --check --dry-run
```

Frontend checks from `ui`: `pnpm.cmd test:auth`, `pnpm.cmd test:inventory`, `pnpm.cmd test:roles`, and `pnpm.cmd build`. With Django running, set `TEST_INVENTORY_LIVE=1` to include the live connection checks.

Local defaults are SQLite, Philippine time, loopback allowed hosts, and debug mode. Environment variables: `DJANGO_DEBUG`, `DJANGO_SECRET_KEY`, and comma-separated `DJANGO_ALLOWED_HOSTS`. Disabling debug requires an explicit secret. Configure HTTPS, static file hosting, production database, and deployment settings before hosting publicly.
