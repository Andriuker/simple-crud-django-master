from datetime import date, timedelta
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from .models import Categories, Movies


class DispenserCrudTestCase(TestCase):
    """
    Pruebas unitarias e integrales del CRUD de Dispensadores de Agua y Categorías de Filtros.
    Verifica patrones MVT, reglas de negocio de vida útil, control de acceso (@login_required)
    y flujo seguro de eliminación por POST.
    """
    def setUp(self):
        self.user = User.objects.create_user(username='admin', password='admin1234')
        self.category = Categories.objects.create(
            name='Filtro Carbón en Bloque (CTO)',
            filtration_stage='Etapa 3 · Carbón en Bloque (CTO)',
            minimum_age=6,
            technical_spec='Retención 1 micra · Norma NCh 409/1'
        )
        self.dispenser = Movies.objects.create(
            name='Dispensador Glacier Pro Torre Inox',
            serial_code='QR-SCL-2026-001',
            client_name='Clínica Santa María',
            location='Casino Subterráneo Piso -2',
            category=self.category,
            release_date=date.today() - timedelta(days=30),
            operational_status='OPERATIVO',
            description='Presión de red 3.2 bar óptima.'
        )

    def test_authentication_protection(self):
        """Verifica que el patrón Decorador (@login_required) proteja las vistas del CRUD."""
        response = self.client.get(reverse('movies:home'))
        self.assertEqual(response.status_code, 302)

    def test_filter_health_calculation(self):
        """Verifica el cálculo automático de vigencia de filtros y payload QR."""
        self.assertEqual(self.dispenser.filter_health['code'], 'VIGENTE')
        self.assertIn('QR-SCL-2026-001', self.dispenser.qr_payload)

        # Simular un filtro con fecha vencida (>180 días para categoría de 6 meses)
        self.dispenser.release_date = date.today() - timedelta(days=200)
        self.dispenser.save()
        self.assertEqual(self.dispenser.filter_health['code'], 'VENCIDO')

    def test_full_crud_flow_and_mobile_api(self):
        """Verifica Lectura, Creación, Detalle, Actualización, Eliminación por POST y API JSON."""
        self.client.login(username='admin', password='admin1234')

        # 1. Listado principal (index.html)
        resp_list = self.client.get(reverse('movies:home'))
        self.assertEqual(resp_list.status_code, 200)
        self.assertContains(resp_list, 'QR-SCL-2026-001')

        # 2. Listado de Categorías (category_list.html)
        resp_cat = self.client.get(reverse('movies:category-list'))
        self.assertEqual(resp_cat.status_code, 200)
        self.assertContains(resp_cat, 'Filtro Carbón en Bloque (CTO)')

        # 3. Creación de nuevo dispensador (form.html)
        resp_create = self.client.post(reverse('movies:movies-create'), {
            'name': 'Purificador AquaTouch UV',
            'serial_code': 'QR-SCL-2026-099',
            'client_name': 'UNAB Sede República',
            'location': 'Piso 1 Hall Central',
            'category': self.category.pk,
            'release_date': date.today().strftime('%Y-%m-%d'),
            'operational_status': 'OPERATIVO',
            'description': 'Instalación validada.',
        })
        self.assertEqual(resp_create.status_code, 302)
        self.assertEqual(Movies.objects.count(), 2)

        # 4. Detalle / Hoja de Vida (detail.html)
        resp_detail = self.client.get(reverse('movies:movies-detail', kwargs={'pk': self.dispenser.pk}))
        self.assertEqual(resp_detail.status_code, 200)
        self.assertContains(resp_detail, 'Hoja de Vida del Equipo')

        # 5. Actualización (form.html)
        resp_update = self.client.post(reverse('movies:movies-edit', kwargs={'pk': self.dispenser.pk}), {
            'name': 'Dispensador Glacier Pro Actualizado',
            'serial_code': 'QR-SCL-2026-001',
            'client_name': 'Clínica Santa María',
            'location': 'Casino Subterráneo Piso -2',
            'category': self.category.pk,
            'release_date': date.today().strftime('%Y-%m-%d'),
            'operational_status': 'MANTENCION_PREVENTIVA',
            'description': 'Se programa cambio preventivo.',
        })
        self.assertEqual(resp_update.status_code, 302)
        self.dispenser.refresh_from_db()
        self.assertEqual(self.dispenser.name, 'Dispensador Glacier Pro Actualizado')

        # 6. Endpoint API JSON de sincronización móvil
        resp_api = self.client.get(reverse('movies:api-dispensers'))
        self.assertEqual(resp_api.status_code, 200)
        self.assertEqual(resp_api.json()['count'], 2)

        # 7. Petición GET a eliminar muestra confirmación sin borrar; petición POST elimina
        resp_del_get = self.client.get(reverse('movies:movies-delete', kwargs={'pk': self.dispenser.pk}))
        self.assertEqual(resp_del_get.status_code, 200)
        self.assertEqual(Movies.objects.count(), 2)

        resp_del_post = self.client.post(reverse('movies:movies-delete', kwargs={'pk': self.dispenser.pk}))
        self.assertEqual(resp_del_post.status_code, 302)
        self.assertEqual(Movies.objects.count(), 1)
