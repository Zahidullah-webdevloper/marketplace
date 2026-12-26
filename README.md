# Pak Bazer

Pak Bazer is a Django marketplace starter for customers and independent Pakistani shopkeepers. It includes a Bootstrap storefront, separate customer/shopkeeper dashboards, a Django admin back office, product catalog, seller-scoped order history, order status updates, withdrawal requests, and REST endpoints.

## Included in this MVP

- Customer and shopkeeper signup with Django's password validation (minimum 12 characters plus built-in checks).
- One individual shop per shopkeeper, editable from the seller dashboard.
- Product create/edit/soft-remove, image upload, price, discount, stock, and storefront display.
- Orders with stock decrement, customer/seller visibility, order history, and seller status management.
- Admin control through Django Admin at `/admin/` for users, shops, products, orders, payout requests, and platform fee settings.
- REST endpoints: `/api/products/` and `/api/orders/` (session-authenticated; order visibility is scoped to the current user/shop).
- Withdrawal request records for JazzCash, Easypaisa, and bank transfer, subject to admin review.

## Run locally (Windows PowerShell)

1. Create and activate a virtual environment, then install dependencies from `requirements.txt`.
2. Run `python manage.py makemigrations marketplace` and `python manage.py migrate`.
3. Run `python manage.py createsuperuser` to create the platform administrator.
4. Run `python manage.py runserver` and open `http://127.0.0.1:8000/`.
5. Run tests with `python manage.py test`.

For production, set `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=False`, and `DJANGO_ALLOWED_HOSTS`; use PostgreSQL, HTTPS, secure cookie settings, and a production media storage service. See `.env.example` for the local configuration variables. Never use the development secret in production.

## Integration status and important limitations

Google/Facebook sign-in buttons are intentionally disabled until OAuth applications, callback URLs, and a vetted auth integration are configured. Phone numbers are stored but **SMS OTP delivery and automatic OTP autofill are not connected**; these require an SMS provider and client-side verification flow. JazzCash, Easypaisa, bank payout execution, and online customer checkout are **not connected**: checkout creates a pending order and payout forms create admin-reviewed requests only. Do not collect or claim successful payments until verified provider integrations, webhook signature validation, reconciliation, and security review are implemented.

Admins can select percentage commission or monthly-rent settings in Django Admin. This starter stores the fee policy and per-shop commission value; automated monthly billing and settlement/payout transfers are not implemented. The MVP currently does not calculate or remit platform fees on completed orders. Implement billing, accounting ledger entries, refunds, and audited settlement rules before launching commercially.

The SQLite database and Django development server are for local testing only. Before deployment, review security settings, add rate limits and monitoring, enable production logging/backups, and arrange local legal/tax/privacy review.
