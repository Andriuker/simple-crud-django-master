# AquaPurify Ops · Panel Web Django + Mockup Móvil Navegable (APTC106 Semana 9)

Evolución colaborativa del sistema **AquaPurify Ops** (Taller de Desarrollo Web y Móvil · **APTC106 — Semana 9 / Sumativa 3: Propuesta y Visualización al Repositorio**). Integra la plataforma web administrativa en **Django (MVT)** con la propuesta de mejora de **Semana 8** (módulo transaccional de Órdenes de Trabajo y descuento automático de inventario en bodega), endpoints REST JSON para sincronización móvil offline y un **mockup móvil Android interactivo navegable** desplegado públicamente en **GitHub Pages**.

## Enlaces del Despliegue (GitHub)
- **Repositorio Público en GitHub**: https://github.com/Andriuker/simple-crud-django-master
- **Mockup Móvil Interactivo (GitHub Pages)**: https://andriuker.github.io/simple-crud-django-master/

## Integrantes
- **Matías Rodríguez Chavarría**
- **Mario Toro Muñoz**

---

## Arquitectura y Mejoras Integradas (Semana 3 → Semana 6 → Semana 8 → Semana 9)

1. **Panel Web Administrativo (Django MVT — `apps/movies/`)**:
   - **CRUD de Dispensadores en Comodato (`Movies`)**: gestión de contratos, ubicación física, alertas automáticas de vida útil sanitaria de filtros (`VIGENTE`, `PROXIMO`, `VENCIDO`), etiquetas QR (`qr_payload`) y eliminación segura por `POST` con CSRF.
   - **Catálogo de Filtros y Control de Bodega (`Categories`)**: estandarización de etapas de filtración, vida útil en meses y **semáforo de stock en bodega** (`stock_quantity`, `min_stock_threshold`).
   - **Módulo de Órdenes de Trabajo (`WorkOrder`) — Integración Semana 8**: despacho de OTs (`URGENCIA`, `MANTENCION`, `FACTIBILIDAD`, `INSTALACION`) y cierre seguro por `POST` que renueva automáticamente la vigencia sanitaria del filtro en el dispensador y descuenta 1 unidad del stock de bodega.
   - **API REST JSON de Integración Móvil/Web**:
     - `GET /api/dispensadores/` — Catálogo de equipos, vigencia sanitaria, stock disponible y cargas útiles QR.
     - `GET /api/ordenes/` — Ruta diaria de Órdenes de Trabajo en formato JSON lista para almacenamiento local offline (SQLite móvil).

2. **Mockup Móvil Navegable Android (`mockup_movil/index.html` → GitHub Pages)**:
   - Prototipo navegable con **7 vistas estructuradas como Activities Android**: `LoginActivity`, `RouteHomeActivity` (con alerta Push de urgencia y conmutador Online/Offline), `QrScannerActivity` (lector QR simulado), `DispenserDetailActivity`, `ServiceFormActivity` (checklists dinámicos + firma táctil), `OfflineSyncActivity` (cola SQLite + contrato JSON) y `ProfileAlertsActivity` (distribución directa APK fuera de Google Play Store).

---

## Documentación en `docs/`
- [INFORME_SEMANA_9.md](docs/INFORME_SEMANA_9.md): Contenido completo del informe Word (≤ 8 páginas, normas APA, alineado al 100% con la rúbrica de Semana 9).
- [PROPUESTA_INTEGRACION_MOVIL_WEB.md](docs/PROPUESTA_INTEGRACION_MOVIL_WEB.md): Especificación técnica detallada de la integración Móvil/Web, contratos JSON, flujo offline-first y distribución directa APK.
- [GUIA_DESPLIEGUE_GITHUB_PAGES.md](docs/GUIA_DESPLIEGUE_GITHUB_PAGES.md): Paso a paso para commits, push y publicación en GitHub Pages.
- [GUIA_DESPLIEGUE_DOKPLOY.md](docs/GUIA_DESPLIEGUE_DOKPLOY.md): Guía opcional para desplegar el backend Django en vivo en servidor **Dokploy** conectado a la rama `main`.
- [CHECKLIST_RUBRICA_S9.md](docs/CHECKLIST_RUBRICA_S9.md): Lista de verificación punto por punto para asegurar el 100% de la rúbrica.

---

## Instrucciones de Ejecución Local y Pruebas

1. **Activar entorno virtual e instalar dependencias**:
   ```bash
   source .venv/bin/activate
   ```
   *(Desde cero: `python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`)*

2. **Aplicar migraciones y cargar datos semilla (Categorías con stock, Dispensadores, OTs y Usuarios)**:
   ```bash
   python manage.py migrate
   python manage.py seed_data
   ```

3. **Ejecutar pruebas automatizadas (4 suites integrales)**:
   ```bash
   python manage.py test -v 2
   ```

4. **Iniciar servidor local**:
   ```bash
   python manage.py runserver
   ```
   Abrir en navegador: `http://127.0.0.1:8000/`

### Credenciales de Acceso (Coordinadores)
- **Usuario**: `admin` | **Contraseña**: `admin1234`
- **Usuario**: `mrodriguez` | **Contraseña**: `unab2026`
- **Usuario**: `mtoro` | **Contraseña**: `unab2026`
