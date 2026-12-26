# Pak Bazer workspace instructions

- Backend: Django and Django REST Framework; keep server-side authorization checks on every seller/customer action.
- Frontend: Django templates, Bootstrap, and static CSS/JavaScript.
- Do not store payment credentials, OAuth secrets, OTP codes, or provider tokens in source control.
- Payment, OAuth, and SMS integrations require real provider credentials and must not be presented as live until verified.
- Run Django checks and tests after backend changes.
