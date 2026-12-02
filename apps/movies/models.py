from datetime import date, timedelta
from django.db import models
from django.urls import reverse_lazy


# Create your models here.
# Patrón de Diseño: Clase Base Abstracta (Template Method / Herencia de Modelos)
# Centraliza atributos comunes de identificación y auditoría temporal para todas las entidades.
class BaseName(models.Model):
    name = models.CharField(max_length=150, verbose_name='Nombre / Identificador')
    created = models.DateTimeField(auto_now=False, auto_now_add=True, verbose_name='Fecha de registro')
    updated = models.DateTimeField(auto_now=True, auto_now_add=False, verbose_name='Última actualización')

    class Meta:
        abstract = True

    def __str__(self):
        return self.name


class Categories(BaseName):
    """
    Adaptación del modelo Categories al dominio de Categorías de Filtros Purificadores.
    Permite estandarizar los meses de vida útil recomendada, la etapa de filtración
    y la norma sanitaria aplicable para el cálculo automático de mantenciones preventivas.
    """
    FILTRATION_STAGE_CHOICES = [
        ('Etapa 1 · Sedimentos (PP)', 'Etapa 1 · Pre-filtro Sedimentos Polipropileno'),
        ('Etapa 2 · Carbón Granular (GAC)', 'Etapa 2 · Carbón Activado Granular (GAC)'),
        ('Etapa 3 · Carbón en Bloque (CTO)', 'Etapa 3 · Carbón Activado en Bloque (CTO)'),
        ('Etapa 4 · Ultrafiltración / RO', 'Etapa 4 · Membrana Ultrafiltración / Ósmosis'),
        ('Etapa 5 · Esterilización UV', 'Etapa 5 · Lámpara Germicida Ultravioleta (UV)'),
    ]

    minimum_age = models.PositiveIntegerField(
        default=6,
        verbose_name='Vida útil máxima (Meses)'
    )
    filtration_stage = models.CharField(
        max_length=120,
        choices=FILTRATION_STAGE_CHOICES,
        default='Etapa 1 · Sedimentos (PP)',
        verbose_name='Etapa / Tecnología de Filtración'
    )
    technical_spec = models.CharField(
        max_length=180,
        default='Retención 5 micras · Norma NCh 409/1',
        verbose_name='Especificación Técnica y Norma'
    )
    stock_quantity = models.PositiveIntegerField(
        default=12,
        verbose_name='Stock en Bodega (Unidades)'
    )
    min_stock_threshold = models.PositiveIntegerField(
        default=5,
        verbose_name='Stock Mínimo de Alerta'
    )

    class Meta:
        verbose_name = 'Categoría de Filtro'
        verbose_name_plural = 'Categorías de Filtros'
        ordering = ['name']

    @property
    def lifespan_months(self):
        """Alias semántico del dominio para meses de vida útil del filtro."""
        return self.minimum_age

    @property
    def active_dispensers_count(self):
        """Retorna la cantidad de dispensadores asociados a esta categoría de filtro."""
        return self.movies_set.count()

    @property
    def stock_status(self):
        """Semáforo de control de bodega integrado desde la propuesta de mejora (Semana 8)."""
        if self.stock_quantity == 0:
            return {'code': 'SIN_STOCK', 'label': 'Sin Stock', 'badge_color': 'red darken-2'}
        if self.stock_quantity <= self.min_stock_threshold:
            return {'code': 'BAJO', 'label': 'Stock Bajo', 'badge_color': 'amber darken-3'}
        return {'code': 'OPTIMO', 'label': 'Stock Óptimo', 'badge_color': 'teal darken-1'}


class Movies(BaseName):
    """
    Adaptación del modelo principal (Movies -> Dispensador de Agua en Comodato).
    Gestiona la hoja de vida técnica de cada dispensador conectado a la red hídrica,
    su ubicación en las instalaciones del cliente, el filtro instalado y el estado de vigencia.
    """
    STATUS_CHOICES = [
        ('OPERATIVO', 'Operativo en Norma'),
        ('MANTENCION_PREVENTIVA', 'Requiere Mantención Preventiva'),
        ('URGENCIA_FILTRACION', 'Urgencia / Revisión Técnica en Terreno'),
    ]

    serial_code = models.CharField(
        max_length=50,
        default='QR-SCL-2026-001',
        verbose_name='Código de Serie / Etiqueta QR'
    )
    client_name = models.CharField(
        max_length=150,
        default='Empresa en Comodato',
        verbose_name='Cliente / Contrato en Comodato'
    )
    location = models.CharField(
        max_length=180,
        default='Casino Central - Conexión Red Hídrica',
        verbose_name='Ubicación Física (Piso / Sector / Cobertura)'
    )
    category = models.ForeignKey(
        Categories,
        on_delete=models.CASCADE,
        verbose_name='Categoría de Filtro Instalado'
    )
    release_date = models.DateField(
        verbose_name='Fecha de Instalación / Último Cambio de Filtro'
    )
    operational_status = models.CharField(
        max_length=30,
        choices=STATUS_CHOICES,
        default='OPERATIVO',
        verbose_name='Estado Operativo del Dispensador'
    )
    description = models.CharField(
        max_length=350,
        verbose_name='Historial Técnico / Observaciones de Factibilidad (Presión, Red, Acceso)'
    )
    image = models.ImageField(
        upload_to='movies',
        blank=True,
        null=True,
        verbose_name='Fotografía de Respaldo en Terreno'
    )

    class Meta:
        verbose_name = 'Dispensador de Agua'
        verbose_name_plural = 'Dispensadores de Agua'
        ordering = ['release_date', 'name']

    def get_edit_url(self):
        return reverse_lazy('movies:movies-edit', kwargs={'pk': self.pk})

    def get_delete_url(self):
        return reverse_lazy('movies:movies-delete', kwargs={'pk': self.pk})

    def get_detail_url(self):
        return reverse_lazy('movies:movies-detail', kwargs={'pk': self.pk})

    @property
    def next_maintenance_date(self):
        """
        Regla de Negocio: Calcula automáticamente la fecha del próximo recambio
        sumando los meses de vida útil de la categoría de filtro a la fecha de último cambio.
        """
        if not self.release_date:
            return date.today()
        months = self.category.minimum_age if self.category_id else 6
        return self.release_date + timedelta(days=months * 30)

    @property
    def days_until_maintenance(self):
        """Días restantes (o vencidos si es negativo) para el recambio obligatorio del filtro."""
        return (self.next_maintenance_date - date.today()).days

    @property
    def filter_health(self):
        """
        Motor de alertas visuales de vida útil del filtro (Propuesta Semana 3):
        - VENCIDO: <= 0 días restantes o en estado de urgencia.
        - PROXIMO: <= 30 días restantes para vencer o en mantención preventiva.
        - VIGENTE: > 30 días de vida útil remanente.
        """
        days = self.days_until_maintenance
        if days < 0 or self.operational_status == 'URGENCIA_FILTRACION':
            return {
                'code': 'VENCIDO',
                'label': 'Filtro Vencido / Crítico',
                'badge_color': 'red darken-1',
                'text_color': 'red-text text-darken-2',
                'icon': 'error',
                'summary': 'Vencido hace {} días'.format(abs(days)) if days < 0 else 'Alerta de urgencia reportada'
            }
        elif days <= 35 or self.operational_status == 'MANTENCION_PREVENTIVA':
            return {
                'code': 'PROXIMO',
                'label': 'Próximo a Recambio',
                'badge_color': 'amber darken-3',
                'text_color': 'orange-text text-darken-3',
                'icon': 'warning',
                'summary': 'Recambio en {} días'.format(days)
            }
        return {
            'code': 'VIGENTE',
            'label': 'Filtro Vigente en Norma',
            'badge_color': 'teal darken-1',
            'text_color': 'teal-text text-darken-2',
            'icon': 'verified_user',
            'summary': '{} días de vigencia restante'.format(days)
        }

    @property
    def qr_payload(self):
        """Cadena estructurada para lectura de Código QR desde la App Móvil del Técnico en Terreno."""
        return "AQUAPURIFY|ID:{}|SERIE:{}|CLIENTE:{}|FILTRO:{}|VENCE:{}".format(
            self.pk,
            self.serial_code,
            self.client_name,
            self.category.name if self.category_id else 'N/A',
            self.next_maintenance_date.strftime('%Y-%m-%d')
        )


class WorkOrder(BaseName):
    """
    Integración de Propuesta de Mejora (Semana 8 -> Semana 9):
    Módulo transaccional de Órdenes de Trabajo (OT) en Terreno.
    Conecta el Panel Web con la App Móvil del Técnico y automatiza el recambio de filtro
    junto con el descuento de inventario en bodega al finalizar la intervención.
    """
    VISIT_TYPE_CHOICES = [
        ('MANTENCION', 'Mantención Preventiva y Recambio de Filtro'),
        ('URGENCIA', 'Urgencia / Filtración en Terreno'),
        ('FACTIBILIDAD', 'Visita de Factibilidad Técnica'),
        ('INSTALACION', 'Instalación de Dispensador en Comodato'),
    ]
    ORDER_STATUS_CHOICES = [
        ('PENDIENTE', 'Pendiente de Ejecución'),
        ('EN_RUTA', 'En Ruta / Técnico Asignado'),
        ('FINALIZADA', 'Finalizada y Sincronizada'),
    ]

    order_code = models.CharField(
        max_length=30,
        unique=True,
        verbose_name='Código de Orden de Trabajo (OT)'
    )
    dispenser = models.ForeignKey(
        Movies,
        on_delete=models.CASCADE,
        related_name='work_orders',
        verbose_name='Dispensador Asociado (Serie QR)'
    )
    visit_type = models.CharField(
        max_length=20,
        choices=VISIT_TYPE_CHOICES,
        default='MANTENCION',
        verbose_name='Tipo de Visita Técnica'
    )
    status = models.CharField(
        max_length=20,
        choices=ORDER_STATUS_CHOICES,
        default='PENDIENTE',
        verbose_name='Estado de la Orden'
    )
    assigned_technician = models.CharField(
        max_length=120,
        default='Matías Rodríguez',
        verbose_name='Técnico Asignado en Terreno'
    )
    scheduled_date = models.DateField(
        default=date.today,
        verbose_name='Fecha Programada de Visita'
    )
    replace_filter = models.BooleanField(
        default=True,
        verbose_name='Incluye Recambio de Filtro (Descuenta Bodega)'
    )
    offline_captured = models.BooleanField(
        default=False,
        verbose_name='Sincronizada desde Modo Offline (Subterráneo)'
    )
    field_notes = models.TextField(
        blank=True,
        verbose_name='Observaciones de Terreno / Checklist Técnico'
    )

    class Meta:
        verbose_name = 'Orden de Trabajo'
        verbose_name_plural = 'Órdenes de Trabajo'
        ordering = ['status', 'scheduled_date', '-created']

    def get_complete_url(self):
        return reverse_lazy('movies:workorder-complete', kwargs={'pk': self.pk})

    @property
    def status_badge(self):
        if self.status == 'FINALIZADA':
            return {'color': 'teal darken-1', 'icon': 'check_circle'}
        if self.visit_type == 'URGENCIA':
            return {'color': 'red darken-1', 'icon': 'priority_high'}
        if self.status == 'EN_RUTA':
            return {'color': 'cyan darken-3', 'icon': 'directions_car'}
        return {'color': 'amber darken-3', 'icon': 'schedule'}

    def complete_order(self):
        """
        Regla de negocio integrada (Semana 8):
        Marca la OT como FINALIZADA; si incluye recambio de filtro, renueva la fecha de
        instalación del dispensador, restablece estado OPERATIVO y descuenta 1 unidad en bodega.
        """
        if self.status == 'FINALIZADA':
            return False
        self.status = 'FINALIZADA'
        self.save()

        if self.replace_filter and self.dispenser_id:
            dispenser = self.dispenser
            dispenser.release_date = date.today()
            dispenser.operational_status = 'OPERATIVO'
            dispenser.save()

            category = dispenser.category
            if category and category.stock_quantity > 0:
                category.stock_quantity -= 1
                category.save()
        return True
