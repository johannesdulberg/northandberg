import os
from .base import *

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = "django-insecure-j+!4!w9#u%83lx-4a948=1axk(^&96-ux6$q-syugbs=9=)k%3"

# SECURITY WARNING: define the correct hosts in production!
ALLOWED_HOSTS = ["*"]

EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"


try:
    from .local import *
except ImportError:
    pass

# Testzahlung im Shop (statt Stripe).
SHOP_TEST_PAYMENT = os.environ.get("SHOP_TEST_PAYMENT", "1") == "1"
