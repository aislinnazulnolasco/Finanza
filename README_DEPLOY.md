# Despliegue de Finanza. en Render + PostgreSQL

> Elección del equipo en su documento U4: Render + PostgreSQL.
> Nota: la guía del reforzamiento en el SGEI menciona PythonAnywhere +
> MySQL; este despliegue sigue la plataforma elegida por el equipo
> (Render + PostgreSQL). Si la profesora exige MySQL/PythonAnywhere,
> habría que seguir la guía `Practica_Despliegue_Django_MySQL-v2.pdf`.

## 1. Subir el código a GitHub

1. En GitHub crea un repositorio nuevo (p. ej. `finanza`), **sin** README
   inicial para no mezclar historiales.
2. Desde la carpeta del proyecto:
   ```bash
   git init
   git add .
   git commit -m "Finanza. lista para Render"
   git branch -M main
   git remote add origin https://github.com/TU-USUARIO/finanza.git
   git push -u origin main
   ```
   No subas `.env`, `db.sqlite3` ni `.venv/` (ya están en `.gitignore`).

## 2. Crear la base de datos PostgreSQL en Render

1. En [render.com](https://render.com) entra a tu cuenta → **New → PostgreSQL**.
2. Name: `finanza-db` · Database: `finanza_db` · User: `finanza_app` ·
   Plan: **Free** · Región: la más cercana (Oregon).
3. Create Database y espera a que diga **Available**.
4. Anota su **Internal Database URL** (Render la inyecta sola con el Blueprint).
   ⚠️ La PostgreSQL gratuita de Render dura **30 días** y luego se puede
   perder si no se actualiza el plan.

## 3. Crear el Web Service

1. **New → Web Service** → conecta el repositorio `finanza` de GitHub.
2. Name: `finanza` · Runtime: **Python** · Plan: **Free**.
3. Build Command: `./build.sh`
4. Start Command: `gunicorn finanza_project.wsgi:application --bind 0.0.0.0:$PORT --workers 2`
   (Si usas el Blueprint con `render.yaml`, los pasos 2–4 ya vienen hechos.)
5. Variables de entorno (Environment):

   | Variable | Valor |
   |---|---|
   | `SECRET_KEY` | Generate (Render la genera) |
   | `DEBUG` | `false` |
   | `DB_ENGINE` | `postgresql` |
   | `DATABASE_URL` | Se enlaza desde la base `finanza-db` (Internal Database URL) |
   | `ALLOWED_HOSTS` | `.onrender.com` |
   | `EMAIL_BACKEND` | `django.core.mail.backends.console.EmailBackend` |
   | `ADMIN_EMAIL` | `admin@finanza.local` |
   | `ADMIN_USERNAME` | `administrador` |
   | `ADMIN_PASSWORD` | **Ponla tú en Render** (sugerencia solo-demo: `FinanzaDemo!2026`) |

6. **Create Web Service** y mira los **Logs** del deploy: deben verse
   `collectstatic`, `migrate`, `cargar_categorias`, `crear_admin` y
   `cargar_demo` **sin errores**.

## 4. Comprobar que funciona

1. Abre `https://finanza.onrender.com/admin/` (tu subdominio real puede
   variar) e inicia sesión con el admin.
2. Abre `https://finanza.onrender.com/login/` con la cuenta demo
   (`demo@finanza.local`, ver `CREDENCIALES_DEMO.md`) y revisa el
   dashboard: disponible $10,700.00, presupuesto diciembre $2,000 / $6,000.
3. El plan gratuito se duerme tras 15 min sin uso: la primera carga tras
   ese tiempo puede tardar ~1 minuto. Es normal.

## 5. Entregar en el SGEI (antes de las 11:00 a. m. del 3 de diciembre)

Sube el documento del reforzamiento con el link público a `/admin` y las
3 capturas (ver `CHECKLIST.md`).
