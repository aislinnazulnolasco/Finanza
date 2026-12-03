# Checklist de entrega — Finanza. (Reforzamiento U4, vence 3 dic 2026, 11:00 a. m.)

Verificado en local el 3 de diciembre de 2026 (SQLite, Django 5.2.20):

## Verificación técnica

- [x] `python manage.py check` — sin errores.
- [x] `python manage.py test core` — **36 pruebas, 36 aprobadas**.
- [x] `python manage.py migrate` — migraciones 0001–0004 aplicadas.
- [x] `python manage.py cargar_categorias` — 25 categorías globales.
- [x] `python manage.py crear_admin` — admin `admin@finanza.local` creado.
- [x] `python manage.py cargar_demo` — datos demo cargados (ver
      `CREDENCIALES_DEMO.md`).
- [x] `runserver` local — `/login/` 200, `/static/css/styles.css` 200,
      `/admin/login/` 200.
- [x] Smoke test con cliente Django — login demo → `/dashboard/` 200,
      `/presupuestos/` 200, `/fijos/` 200, `/deudas/` 200, `/ahorros/` 200,
      `/movimientos/` 200, `/api/resumen/` 200.
- [x] `/admin/` funciona — login admin directo 200, lista de usuarios 200.
      (Se añadió `path('admin/', admin.site.urls)` en
      `finanza_project/urls.py`: antes solo existía `/admin-panel/`.)
- [x] `/admin-panel/` funciona tras el cambio de contraseña inicial del
      admin (el primer login por `/login/` exige cambiarla, por diseño).

## Datos demo visibles (correcciones de Sonia)

- [x] Presupuesto mensual basado en ingreso real, con fuente visible
      (Salario $12,000.00 → presupuesto $6,000.00).
- [x] Gasto fijo Internet $500 pagado el 01-dic y sí restado del
      presupuesto ($2,000.00 / $6,000.00, 33.3%); siguiente obligación
      01-ene en Pendiente (periodicidad mensual).
- [x] Gasto fijo Luz $350 pagado.
- [x] Deuda por pagar a Nu con fecha límite (20-dic) y saldo pendiente
      $1,500.00 tras abono de $300.00; deuda por cobrar a Carlos Pérez
      $1,200.00 (15-dic).
- [x] Ahorro Fondo de emergencia: meta $10,000.00, aportado $1,000.00.
- [x] Admin ve usuarios activos/inactivos y última actividad, sin ver
      sus finanzas (privacidad).

## Archivos de despliegue en Render

- [x] `render.yaml` — Web Service Python + PostgreSQL (free).
- [x] `build.sh` — pip install, collectstatic, migrate,
      cargar_categorias, crear_admin (tolerante), cargar_demo.
- [x] `requirements.txt` — Django 5.2, psycopg, dj-database-url,
      gunicorn, whitenoise.
- [x] `settings.py` — `DATABASE_URL`, WhiteNoise, `DEBUG`/`ALLOWED_HOSTS`
      por entorno, `RENDER_EXTERNAL_HOSTNAME` y `CSRF_TRUSTED_ORIGINS`.
- [x] `README_DEPLOY.md` — pasos exactos en Render.

## Lo que falta (lo hace la usuaria, no está en este repo)

- [ ] Crear cuenta en GitHub y subir el repo.
- [ ] Crear cuenta en Render.
- [ ] Crear la PostgreSQL `finanza-db` en Render (plan free).
- [ ] Crear el Web Service desde GitHub (o Blueprint con `render.yaml`).
- [ ] Poner `ADMIN_PASSWORD` en las variables de entorno de Render.
- [ ] Revisar los logs del deploy: migrate y crear_admin sin errores.
- [ ] Abrir el link público `/admin/` con sesión iniciada y comprobarlo.

## Capturas para el SGEI (todas con fecha y hora visibles en la barra de tareas)

1. **Base de datos creada** — panel de Render con la PostgreSQL
   `finanza-db` en estado Available (o la consola de Render mostrando
   la base).
2. **Consola / logs del deploy sin errores** — logs de Render donde se
   vean `migrate`, `cargar_categorias` y `crear_admin` terminados
   correctamente.
3. **Navegador en `/admin/` con sesión iniciada** — la URL pública
   `https://<tu-servicio>.onrender.com/admin/` mostrando el panel de
   Django con la sesión del administrador iniciada.

> Entrega en el SGEI antes de las **11:00 a. m. del 3 de diciembre de 2026**:
> documento del reforzamiento con el link público a `/admin` + las
> 3 capturas.
