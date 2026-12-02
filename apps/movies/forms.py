from django import forms
from .models import Movies, Categories, WorkOrder


class MoviesForm(forms.ModelForm):
    """
    Patrón Factory / Form Builder (ModelForm):
    Construye y valida automáticamente el formulario de creación y edición de
    Dispensadores de Agua a partir de la definición del modelo ORM.
    """
    class Meta:
        model = Movies
        fields = [
            'name',
            'serial_code',
            'client_name',
            'location',
            'category',
            'release_date',
            'operational_status',
            'description',
            'image',
        ]
        labels = {
            'name': 'Modelo y Nombre del Dispensador',
            'serial_code': 'Código de Serie / Etiqueta QR del Equipo',
            'client_name': 'Empresa / Cliente (Contrato en Comodato)',
            'location': 'Ubicación Física en Cliente (Piso, Casino, Cobertura)',
            'category': 'Categoría de Filtro Purificador Instalado',
            'release_date': 'Fecha de Instalación / Último Recambio de Filtro (AAAA-MM-DD)',
            'operational_status': 'Estado Operativo Actual',
            'description': 'Observaciones Técnicas y Hoja de Vida (Presión de Red, Distancia Eléctrica, Historial)',
            'image': 'Fotografía de Respaldo del Dispensador en Terreno',
        }
        widgets = {
            'release_date': forms.DateInput(
                format='%Y-%m-%d',
                attrs={'type': 'date', 'class': 'validate'}
            ),
            'description': forms.Textarea(
                attrs={'class': 'materialize-textarea validate', 'rows': 3}
            ),
        }


class CategoryForm(forms.ModelForm):
    """
    Formulario para registrar o actualizar Categorías de Filtros Purificadores,
    sus meses de vida útil sanitaria y el control de stock en bodega.
    """
    class Meta:
        model = Categories
        fields = ['name', 'filtration_stage', 'minimum_age', 'stock_quantity', 'min_stock_threshold', 'technical_spec']
        labels = {
            'name': 'Nombre Comercial / Modelo del Filtro Purificador',
            'filtration_stage': 'Etapa en el Tren de Filtración',
            'minimum_age': 'Vida Útil Sanitaria Recomendada (en Meses)',
            'stock_quantity': 'Stock Disponible en Bodega (Unidades)',
            'min_stock_threshold': 'Umbral de Alerta de Stock Bajo (Unidades)',
            'technical_spec': 'Especificación Técnica (Micraje, Caudal y Norma)',
        }


class WorkOrderForm(forms.ModelForm):
    """
    Formulario ModelForm (Patrón Factory) para la creación y despacho de
    Órdenes de Trabajo (OT) hacia los técnicos en terreno.
    """
    class Meta:
        model = WorkOrder
        fields = [
            'order_code',
            'name',
            'dispenser',
            'visit_type',
            'status',
            'assigned_technician',
            'scheduled_date',
            'replace_filter',
            'offline_captured',
            'field_notes',
        ]
        labels = {
            'order_code': 'Código de Orden de Trabajo (Ej: OT-2026-006)',
            'name': 'Título / Resumen de la Intervención',
            'dispenser': 'Dispensador en Comodato (Serie QR)',
            'visit_type': 'Tipo de Visita Técnica',
            'status': 'Estado Inicial de la Orden',
            'assigned_technician': 'Técnico Asignado en Terreno',
            'scheduled_date': 'Fecha Programada (AAAA-MM-DD)',
            'replace_filter': 'Descontar 1 filtro de bodega y renovar vigencia al finalizar',
            'offline_captured': 'Zona subterránea sin señal (habilitar cola Offline)',
            'field_notes': 'Instrucciones / Observaciones para el Técnico',
        }
        widgets = {
            'scheduled_date': forms.DateInput(
                format='%Y-%m-%d',
                attrs={'type': 'date', 'class': 'validate'}
            ),
            'field_notes': forms.Textarea(
                attrs={'class': 'materialize-textarea validate', 'rows': 3}
            ),
        }


class LoginForm(forms.Form):
    username = forms.CharField(
        label='Usuario Coordinador',
        widget=forms.TextInput(attrs={'placeholder': 'Ej: admin o mrodriguez'})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'placeholder': 'Ingrese su contraseña de acceso'}),
        label='Contraseña'
    )
