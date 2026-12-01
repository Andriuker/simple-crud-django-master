# AquaPurify Ops · Panel Central de Operaciones y Control de Dispensadores (CRUD Django)

Adaptación del repositorio base `simple-crud-django` a la propuesta tecnológica desarrollada en la **Semana 3** y **Semana 6 (Sumativa 2 - APTC106)**: un sistema web administrativo construido bajo el patrón arquitectónico **MVT (Model-View-Template)** de Django para la gestión de contratos en comodato de dispensadores de agua purificada conectados a la red hídrica, control automático de vencimiento de filtros purificadores y trazabilidad mediante códigos QR para la aplicación móvil de técnicos en terreno.

## Integrantes
- **Matías Rodríguez Chavarría**
- **Mario Toro Muñoz**

---

## Arquitectura y Patrones de Diseño Implementados

1. **Patrón Arquitectónico MVT (Model-View-Template) e Integración Cliente-Servidor**:
   - **Model (`apps/movies/models.py`)**: Capa de acceso a datos mediante el ORM de Django y reglas de negocio encapsuladas (`next_maintenance_date`, `filter_health`, `qr_payload`).
   - **View (`apps/movies/views.py`)**: Controladores basados en funciones que gestionan el flujo HTTP, validaciones, indicadores operativos (KPIs) y el endpoint JSON (`/api/dispensadores/`) para sincronización con la App Móvil en terreno.
   - **Template (`apps/movies/templates/movies/`)**: Capa de presentación construida con Materialize CSS utilizando herencia de plantillas (`fragments/base.html`) e inclusión de fragmentos reutilizables (`fragments/forms.html`).
2. **Patrones de Diseño de Software**:
   - **Template Method / Clase Base Abstracta (`BaseName`)**: Modelo abstracto que centraliza atributos comunes (`name`, `created`, `updated`) heredados por `Categories` y `Movies`.
   - **Active Record / Domain Model**: Métodos de resolución de rutas (`get_edit_url`, `get_delete_url`, `get_detail_url` con `reverse_lazy`) y propiedades de cálculo automático de vigencia sanitaria de filtros.
   - **Decorator Pattern (`@login_required` y `@admin.register`)**: Restricción transversal de acceso a coordinadores autenticados.
   - **Factory / Form Builder (`MoviesForm` y `CategoryForm`)**: Generación y validación automática de formularios acoplados al modelo con `django-widget-tweaks`.

---

## Instrucciones de Despliegue Local Rápido

1. **Activar el entorno virtual preconfigurado** (o crear uno nuevo):
   ```bash
   source .venv/bin/activate
   ```
   *(Si deseas crear el entorno desde cero: `uv venv .venv && uv pip install --python .venv/bin/python -r requierements.txt`)*

2. **Ejecutar migraciones de base de datos SQLite**:
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

3. **Cargar datos semilla de demostración (Categorías de Filtros, Dispensadores, Fotos y Usuarios)**:
   ```bash
   python manage.py seed_data
   ```

4. **Ejecutar pruebas automatizadas**:
   ```bash
   python manage.py test
   ```

5. **Iniciar el servidor de desarrollo local**:
   ```bash
   python manage.py runserver
   ```
   Acceder en el navegador a: `http://127.0.0.1:8000/`

### Credenciales de Acceso (Coordinadores)
- **Usuario**: `admin` | **Contraseña**: `admin1234`
- **Usuario**: `mrodriguez` | **Contraseña**: `unab2026`
- **Usuario**: `mtoro` | **Contraseña**: `unab2026`
