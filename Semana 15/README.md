# Semana 15 – Tienda Horizonte

Versión ejecutable del laboratorio sobre los proyectos Django y React del curso.

## Servidor

Desde `servidor`, activa un entorno virtual de Python y ejecuta:

```powershell
python -m pip install -r requirements.txt
$env:DJANGO_SECRET_KEY = (python -c "import secrets; print(secrets.token_urlsafe(48))")
python manage.py migrate
python manage.py seed_catalog
python manage.py createsuperuser
python manage.py runserver
```

El administrador está en http://127.0.0.1:8000/admin/. Crea dos cuentas de cliente desde Usuarios para verificar los pedidos cuando la versión incluye sesión. Usa una base local y cuentas de prueba. El catálogo incluye tres categorías y ocho productos, con una sola unidad en Auriculares Studio para el escenario de inventario.

## Cliente

Desde `cliente`, ejecuta `npm ci` y `npm run dev`. Abre http://localhost:5173. Si cambia la dirección de la API, ajusta `VITE_API_URL` y el origen permitido en el servidor.

## Verificación

```text
python manage.py test catalog orders
npm run build
```

La guía Word y las capturas se incluyen en esta carpeta. Las pruebas crean datos y cuentas aislados.

La tienda usa `Bearer` para pedidos y escritura del catálogo. `/api/token/` emite el par y `/api/token/refresh/` lo renueva. La sesión de la tienda vive en memoria y se vuelve a solicitar tras una recarga completa. El carrito se conserva en el navegador. La configuración del servidor se lee desde variables del entorno del proceso.
