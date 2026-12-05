# Grocery Management & Shopping System

Starter full-stack project:
- Frontend: React + Vite + HTML/CSS
- Backend: Django + Django REST Framework + SimpleJWT
- Database: PostgreSQL
- Roles: admin, staff, delivery, customer
- Inventory expiry/low-stock tracking, retail/wholesale pricing, cart, orders, billing print view.

## 1. Backend setup (Windows PowerShell)
```powershell
cd backend
py -m venv env
.\env\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```
Edit `.env` with your PostgreSQL database name, username and password. Generate a secret key:
```powershell
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```
Paste the generated value into `SECRET_KEY` in `.env`. Do not commit `.env`.

Create a PostgreSQL database (example: `grocery_db`) using pgAdmin or:
```sql
CREATE DATABASE grocery_db;
```
Then:
```powershell
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```
Backend: http://127.0.0.1:8000/
Django admin: http://127.0.0.1:8000/admin/

## 2. Frontend setup
Open another PowerShell:
```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```
Frontend: http://localhost:5173/

## 3. First-time workflow
1. Sign in using the Django superuser through `/api/token/`.
2. Use Django admin or the admin API to create staff/delivery/customer users.
3. Add categories and products using Django admin or `/api/products/`.
4. Customers register/login, add products to cart, and place orders.
5. Staff can view and manage orders; delivery users can update delivery status.

## 4. Main API endpoints
- `POST /api/register/` customer registration
- `POST /api/token/` JWT login
- `GET/POST /api/products/` list/create products
- `GET/POST /api/categories/`
- `GET /api/cart/`, `POST /api/cart/items/`
- `POST /api/orders/checkout/`
- `GET /api/orders/`
- `GET /api/dashboard/`
- `POST /api/users/` admin creates staff/delivery/customer
- `GET /api/inventory/alerts/`

## Notes
- For production, configure HTTPS, email SMTP, backups, payment gateway, audit logging, and stricter deployment settings.
- Email verification is represented by an `is_verified` field and endpoint-ready structure; connect an SMTP provider and signed verification links before public deployment.
- Maps require a maps provider/API key. This starter stores customer latitude/longitude and address.
- Thermal receipt uses the browser print dialog; select a supported thermal printer.
- This is a runnable starter foundation, not a production-certified POS/payment system.

## Module 1: Email OTP and password reset
See `backend/OTP_SETUP.md`. Run `python manage.py makemigrations store` and `python manage.py migrate`. Local OTPs print in the Django runserver terminal; configure SMTP in `.env` for real email.
