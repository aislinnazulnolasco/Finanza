#!/usr/bin/env bash
# Build de Finanza. en Render: instala, estáticos, migraciones, catálogo,
# administrador (si ADMIN_PASSWORD está configurado) y datos demo.
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --noinput
python manage.py migrate --noinput
python manage.py cargar_categorias

# crear_admin es tolerante: si ADMIN_PASSWORD no está en el entorno, el
# deploy continúa y el admin se crea luego desde la Shell de Render.
python manage.py crear_admin || echo "AVISO: admin no creado (falta ADMIN_PASSWORD)."

# Datos demo (solo la cuenta demo@finanza.local; no toca al admin).
# Quita esta línea si ya no quieres que cada deploy recree la demo.
python manage.py cargar_demo || echo "AVISO: no se cargaron los datos demo."
