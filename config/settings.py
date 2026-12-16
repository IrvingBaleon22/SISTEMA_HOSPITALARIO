import os
from pathlib import Path
from dotenv import load_dotenv
BASE_DIR=Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR/".env")
DEBUG=os.getenv("DEBUG","1").strip()=="1"
SECRET_KEY=os.getenv("SECRET_KEY", "").strip()
if not SECRET_KEY:
 if DEBUG: SECRET_KEY="solo-desarrollo-no-usar-en-produccion"
 else: raise RuntimeError("Configura una SECRET_KEY privada en .env")
if not DEBUG and SECRET_KEY=="REEMPLAZA_POR_UNA_CLAVE_LARGA_Y_PRIVADA":
 raise RuntimeError("Sustituye la SECRET_KEY de ejemplo por una clave privada")
ALLOWED_HOSTS=[x.strip() for x in os.getenv("ALLOWED_HOSTS","localhost,127.0.0.1").split(",") if x.strip()]
CSRF_TRUSTED_ORIGINS=[x.strip() for x in os.getenv("CSRF_TRUSTED_ORIGINS","").split(",") if x.strip()]
INSTALLED_APPS=["django.contrib.admin","django.contrib.auth","django.contrib.contenttypes","django.contrib.sessions","django.contrib.messages","django.contrib.staticfiles","cuentas","pacientes","citas","gestion"]
MIDDLEWARE=["django.middleware.security.SecurityMiddleware","django.contrib.sessions.middleware.SessionMiddleware","django.middleware.common.CommonMiddleware","django.middleware.csrf.CsrfViewMiddleware","django.contrib.auth.middleware.AuthenticationMiddleware","django.contrib.messages.middleware.MessageMiddleware","django.middleware.clickjacking.XFrameOptionsMiddleware"]
ROOT_URLCONF="config.urls"
TEMPLATES=[{"BACKEND":"django.template.backends.django.DjangoTemplates","DIRS":[BASE_DIR/"templates"],"APP_DIRS":True,"OPTIONS":{"context_processors":["django.template.context_processors.request","django.contrib.auth.context_processors.auth","django.contrib.messages.context_processors.messages"]}}]
WSGI_APPLICATION="config.wsgi.application"
if os.getenv("DB_ENGINE","sqlite")=="sqlite":DATABASES={"default":{"ENGINE":"django.db.backends.sqlite3","NAME":BASE_DIR/"db.sqlite3","OPTIONS":{"timeout":20}}}
else:
 def _driver():
  forced=os.getenv("DB_DRIVER","").strip()
  if forced:return forced
  try:
   import pyodbc
   ds=[d for d in pyodbc.drivers() if d.startswith("ODBC Driver ") and d.endswith("for SQL Server")]
   if ds:return max(ds,key=lambda d:int(d.split()[2]))
  except Exception:pass
  return "ODBC Driver 18 for SQL Server"
 opts={"driver":_driver(),"extra_params":"TrustServerCertificate=yes"}
 if not os.getenv("DB_USER"):opts["extra_params"]+=";Trusted_Connection=yes"
 DATABASES={"default":{"ENGINE":"mssql","NAME":os.getenv("DB_NAME","Hospital"),"HOST":os.getenv("DB_HOST","localhost"),"PORT":os.getenv("DB_PORT",""),"USER":os.getenv("DB_USER",""),"PASSWORD":os.getenv("DB_PASSWORD",""),"OPTIONS":opts}}
AUTH_USER_MODEL="cuentas.Usuario"
AUTH_PASSWORD_VALIDATORS=[{"NAME":"django.contrib.auth.password_validation.MinimumLengthValidator"},{"NAME":"django.contrib.auth.password_validation.CommonPasswordValidator"}]
LANGUAGE_CODE="es-mx";TIME_ZONE="America/Mexico_City";USE_I18N=True;USE_TZ=True
STATIC_URL="/static/";STATIC_ROOT=BASE_DIR/"staticfiles"
SECURE_SSL_REDIRECT=os.getenv("SECURE_SSL_REDIRECT", "0" if DEBUG else "1").strip()=="1"
SESSION_COOKIE_SECURE=not DEBUG
CSRF_COOKIE_SECURE=not DEBUG
SECURE_CONTENT_TYPE_NOSNIFF=True
SECURE_REFERRER_POLICY="strict-origin-when-cross-origin"
X_FRAME_OPTIONS="DENY"
if not DEBUG:
 SECURE_HSTS_SECONDS=int(os.getenv("SECURE_HSTS_SECONDS","31536000"))
 SECURE_HSTS_INCLUDE_SUBDOMAINS=os.getenv("SECURE_HSTS_INCLUDE_SUBDOMAINS","1").strip()=="1"
 SECURE_HSTS_PRELOAD=os.getenv("SECURE_HSTS_PRELOAD","0").strip()=="1"
 if os.getenv("SECURE_PROXY_SSL_HEADER"):
  SECURE_PROXY_SSL_HEADER=("HTTP_X_FORWARDED_PROTO","https")
DEFAULT_AUTO_FIELD="django.db.models.BigAutoField"
LOGIN_URL="login";LOGIN_REDIRECT_URL="inicio";LOGOUT_REDIRECT_URL="login"
