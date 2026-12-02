from datetime import date, timedelta
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from .models import Categories, Movies, WorkOrder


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

    def test_workorder_lifecycle_and_stock_deduction(self):
        """
        Verifica la integración de la Propuesta de Mejora (Semana 8 -> Semana 9):
        - Creación y listado de Órdenes de Trabajo (OT).
        - Endpoint API JSON /api/ordenes/ para sincronización con la App Móvil.
        - Cierre seguro por POST con renovación automática de filtro y descuento de bodega.
        """
        self.client.login(username='admin', password='admin1234')

        # Dejar dispensador vencido y categoría con stock inicial de 6
        self.category.stock_quantity = 6
        self.category.min_stock_threshold = 5
        self.category.save()
        self.dispenser.release_date = date.today() - timedelta(days=210)
        self.dispenser.operational_status = 'URGENCIA_FILTRACION'
        self.dispenser.save()
        self.assertEqual(self.dispenser.filter_health['code'], 'VENCIDO')

        # 1. Crear OT mediante formulario web
        resp_create = self.client.post(reverse('movies:workorder-create'), {
            'order_code': 'OT-2026-900',
            'name': 'Urgencia recambio cartucho CTO',
            'dispenser': self.dispenser.pk,
            'visit_type': 'URGENCIA',
            'status': 'EN_RUTA',
            'assigned_technician': 'Matías Rodríguez',
            'scheduled_date': date.today().strftime('%Y-%m-%d'),
            'replace_filter': True,
            'offline_captured': True,
            'field_notes': 'Atención prioritaria en subterráneo.',
        })
        self.assertEqual(resp_create.status_code, 302)
        order = WorkOrder.objects.get(order_code='OT-2026-900')

        # 2. Verificar vista de listado de OTs y endpoint API JSON /api/ordenes/
        resp_list = self.client.get(reverse('movies:workorder-list'))
        self.assertEqual(resp_list.status_code, 200)
        self.assertContains(resp_list, 'OT-2026-900')

        resp_api = self.client.get(reverse('movies:api-workorders'))
        self.assertEqual(resp_api.status_code, 200)
        data = resp_api.json()
        self.assertEqual(data['count'], 1)
        self.assertEqual(data['work_orders'][0]['order_code'], 'OT-2026-900')

        # 3. Finalizar OT por POST -> renueva vigencia, restaura OPERATIVO y descuenta 1 unidad en bodega
        resp_complete = self.client.post(reverse('movies:workorder-complete', kwargs={'pk': order.pk}))
        self.assertEqual(resp_complete.status_code, 302)

        order.refresh_from_db()
        self.dispenser.refresh_from_db()
        self.category.refresh_from_db()

        self.assertEqual(order.status, 'FINALIZADA')
        self.assertEqual(self.dispenser.operational_status, 'OPERATIVO')
        self.assertEqual(self.dispenser.filter_health['code'], 'VIGENTE')
        self.assertEqual(self.category.stock_quantity, 5)
        self.assertEqual(self.category.stock_status['code'], 'BAJO')
