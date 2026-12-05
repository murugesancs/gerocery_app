# Module 1 - Email OTP and Password Reset

1. Copy `.env.example` to `.env` if not already done.
2. For local testing, keep `EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend`. OTP codes appear in the Django runserver terminal.
3. Run:
```powershell
cd backend
python manage.py makemigrations store
python manage.py migrate
python manage.py runserver
```
4. Start React with `cd frontend`, `npm install`, `npm run dev`.
5. Register a customer, copy the OTP from the Django terminal, click “I received OTP”, verify, then log in.
6. Test Forgot password, request OTP, verify it, continue to reset and log in with the new password.

## Real email via Gmail SMTP
Use a Gmail App Password (requires 2-Step Verification), not your normal Gmail password:
```env
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=youraddress@gmail.com
EMAIL_HOST_PASSWORD=your-16-character-app-password
DEFAULT_FROM_EMAIL=FreshMart <youraddress@gmail.com>
```
Restart Django after editing `.env`. Never put SMTP credentials in React or upload `.env` to GitHub.

## API endpoints
- POST `/api/auth/register/send-otp/` `{username,email,phone,password}`
- POST `/api/auth/register/verify-otp/` `{email,otp}`
- POST `/api/auth/password/send-otp/` `{email}`
- POST `/api/auth/password/verify-otp/` `{email,otp}`
- POST `/api/auth/password/reset/` `{email,new_password}`

OTP expires in 5 minutes, allows up to 5 attempts, and password reset must follow OTP verification within 10 minutes. Before production, add API rate limiting, CAPTCHA/abuse controls, HTTPS, email delivery monitoring and automated tests.
