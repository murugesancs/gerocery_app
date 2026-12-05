import secrets
from datetime import timedelta
from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import make_password, check_password
from django.core.mail import send_mail
from django.utils.timezone import now
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from .models import EmailOTP
User = get_user_model()

def send_code(user, purpose):
    EmailOTP.objects.filter(user=user, purpose=purpose).delete()
    code = f"{secrets.randbelow(1_000_000):06d}"
    EmailOTP.objects.create(user=user, otp_hash=make_password(code), purpose=purpose, expires_at=now()+timedelta(minutes=5))
    subject = "FreshMart email verification" if purpose == "registration" else "FreshMart password reset"
    send_mail(subject, f"Your FreshMart OTP is {code}. It expires in 5 minutes. Do not share it.", settings.DEFAULT_FROM_EMAIL, [user.email])

@api_view(["POST"])
@permission_classes([AllowAny])
def register_send_otp(request):
    email=(request.data.get("email") or "").strip().lower(); username=(request.data.get("username") or "").strip(); password=request.data.get("password") or ""; phone=request.data.get("phone") or ""
    if not email or not username or len(password)<8: return Response({"detail":"Name, email and password (8+ characters) are required."},status=400)
    if User.objects.filter(email=email).exists(): return Response({"detail":"Email already registered."},status=400)
    user=User.objects.create_user(username=username,email=email,phone=phone,password=password,role="customer",is_verified=False,is_active=False)
    try: send_code(user,"registration")
    except Exception: user.delete(); return Response({"detail":"Email sending failed. Check SMTP settings."},status=503)
    return Response({"detail":"OTP sent. Check your email or Django terminal in local development."})

@api_view(["POST"])
@permission_classes([AllowAny])
def register_verify_otp(request):
    email=(request.data.get("email") or "").strip().lower(); code=str(request.data.get("otp") or "")
    try: user=User.objects.get(email=email,role="customer",is_active=False); rec=EmailOTP.objects.filter(user=user,purpose="registration").latest("created_at")
    except (User.DoesNotExist,EmailOTP.DoesNotExist): return Response({"detail":"Invalid verification request."},status=400)
    if rec.expires_at<=now() or rec.attempts>=5: return Response({"detail":"OTP expired or too many attempts."},status=400)
    rec.attempts+=1; rec.save(update_fields=["attempts"])
    if not check_password(code,rec.otp_hash): return Response({"detail":"Incorrect OTP."},status=400)
    user.is_active=True; user.is_verified=True; user.save(update_fields=["is_active","is_verified"]); rec.delete()
    return Response({"detail":"Email verified. You can now log in."})

@api_view(["POST"])
@permission_classes([AllowAny])
def password_send_otp(request):
    email=(request.data.get("email") or "").strip().lower()
    try:
        user=User.objects.get(email=email,is_active=True); send_code(user,"password_reset")
    except User.DoesNotExist: pass
    except Exception: return Response({"detail":"Email sending failed. Check SMTP settings."},status=503)
    return Response({"detail":"If this account exists, a password reset OTP has been sent."})

@api_view(["POST"])
@permission_classes([AllowAny])
def password_verify_otp(request):
    email=(request.data.get("email") or "").strip().lower(); code=str(request.data.get("otp") or "")
    try: user=User.objects.get(email=email,is_active=True); rec=EmailOTP.objects.filter(user=user,purpose="password_reset").latest("created_at")
    except (User.DoesNotExist,EmailOTP.DoesNotExist): return Response({"detail":"Invalid or expired OTP."},status=400)
    if rec.verified_at or rec.expires_at<=now() or rec.attempts>=5: return Response({"detail":"OTP expired or already used."},status=400)
    rec.attempts+=1
    if not check_password(code,rec.otp_hash): rec.save(update_fields=["attempts"]); return Response({"detail":"Incorrect OTP."},status=400)
    rec.verified_at=now(); rec.save(update_fields=["attempts","verified_at"])
    return Response({"detail":"OTP verified. You can reset your password."})

@api_view(["POST"])
@permission_classes([AllowAny])
def password_reset(request):
    email=(request.data.get("email") or "").strip().lower(); password=request.data.get("new_password") or ""
    if len(password)<8: return Response({"detail":"Password must contain at least 8 characters."},status=400)
    try: user=User.objects.get(email=email,is_active=True); rec=EmailOTP.objects.filter(user=user,purpose="password_reset",verified_at__isnull=False).latest("verified_at")
    except (User.DoesNotExist,EmailOTP.DoesNotExist): return Response({"detail":"Verify OTP before resetting password."},status=400)
    if rec.verified_at < now()-timedelta(minutes=10): return Response({"detail":"OTP verification expired. Request a new OTP."},status=400)
    user.set_password(password); user.save(update_fields=["password"]); rec.delete()
    return Response({"detail":"Password reset successful. Please log in."})
