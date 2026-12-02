from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import Http404, JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from .models import Movies, Categories, WorkOrder
from .forms import MoviesForm, CategoryForm, LoginForm, WorkOrderForm


# Create your views here.


def log_in(request):
    if request.user.is_authenticated:
        return redirect('movies:home')
    # Diccionario que almacena los datos que enviamos a la vista
    form = LoginForm(
        request.POST or None
    )
    context = {
        'message': None,
        'form': form,
        'form_title': 'Acceso Coordinadores · Panel Central de Operaciones',
        'submit_label': 'Iniciar Sesión',
        'submit_icon': 'lock_open',
    }
    if request.POST and form.is_valid():
        # Verificar credenciales
        # Devuelve un objeto User si las credenciales son válidas.
        # Si las credenciales no son válidas, devuelve None
        user = authenticate(**form.cleaned_data)
        if user is not None:
            # Verificar si el usuario esta activo
            if user.is_active:
                # Adjuntar usuario autenticado a la sesión actual
                login(request, user)
                # Redireccionar a una vista utilizando el nombre de la url
                return redirect('movies:home')
            else:
                context['message'] = 'El usuario coordinador ha sido desactivado'
        else:
            context['message'] = 'Credenciales inválidas: verifique su usuario o contraseña'
    return render(request, 'movies/login.html', context)


# decorador para restringir el acceso a solo usuarios autenticados
@login_required
def log_out(request):
    logout(request)
    return redirect('movies:log-in')


@login_required
def movie_list(request):
    query = request.GET.get('q', '').strip()
    status_filter = request.GET.get('estado', '').strip()

    all_dispensers = list(Movies.objects.select_related('category').all())
    vigentes_count = sum(1 for d in all_dispensers if d.filter_health['code'] == 'VIGENTE')
    proximos_count = sum(1 for d in all_dispensers if d.filter_health['code'] == 'PROXIMO')
    vencidos_count = sum(1 for d in all_dispensers if d.filter_health['code'] == 'VENCIDO')

    movies_qs = Movies.objects.select_related('category').all()
    if query:
        movies_qs = movies_qs.filter(
            Q(name__icontains=query) |
            Q(serial_code__icontains=query) |
            Q(client_name__icontains=query) |
            Q(location__icontains=query)
        )

    movies = list(movies_qs)
    if status_filter in ('VIGENTE', 'PROXIMO', 'VENCIDO'):
        movies = [m for m in movies if m.filter_health['code'] == status_filter]

    context = {
        'movies': movies,
        'query': query,
        'status_filter': status_filter,
        'total_count': len(all_dispensers),
        'vigentes_count': vigentes_count,
        'proximos_count': proximos_count,
        'vencidos_count': vencidos_count,
    }
    return render(request, 'movies/index.html', context)


@login_required
def movie_detail(request, pk):
    try:
        # recuperamos el objeto mediante la
        # API de abstracción de base de datos
        # que ofrece Django
        m = Movies.objects.select_related('category').get(pk=pk)
    except Movies.DoesNotExist:
        raise Http404("Este dispensador no existe en el registro")

    # version con shortcuts de django, equivalente al codigo anterior
    # m = get_object_or_404(Movies, pk=pk)
    confirm_delete = request.GET.get('confirmar_eliminar') == '1'
    return render(request, 'movies/detail.html', {
        'movie': m,
        'confirm_delete': confirm_delete,
    })


@login_required
def movie_create(request, **kwargs):
    # Instanciamos la clase form
    # si el diccionario request.POST no esta vacio
    # la instancia se creara con dichos datos, sino estara vacia
    form = MoviesForm(
        request.POST or None,
        request.FILES or None
    )
    # Comprobamos que la peticion es del metodo POST
    # y que el formulario es valido
    if request.POST and form.is_valid():
        # Guardamos el objeto
        dispenser = form.save()
        messages.success(
            request,
            'Dispensador "{}" ({}) registrado exitosamente en el sistema.'.format(
                dispenser.name, dispenser.serial_code
            )
        )
        # redirigir a una nueva URL
        return redirect('movies:home')
    return render(request, 'movies/form.html', {
        'form': form,
        'form_title': 'Registrar Nuevo Dispensador de Agua en Comodato',
        'form_subtitle': 'Complete los datos técnicos de instalación, ubicación y categoría de filtro asignado.',
        'submit_label': 'Guardar Dispensador',
        'submit_icon': 'save',
        'is_edit': False,
    })


@login_required
def movie_update(request, **kwargs):
    # recuperamos el objeto a actualizar
    movie = get_object_or_404(Movies, pk=kwargs.get('pk'))
    # MEJORA TÉCNICA: Se incorpora request.FILES or None (omitido en el proyecto original)
    # para permitir actualizar la fotografía de respaldo del equipo en terreno.
    form = MoviesForm(
        request.POST or None,
        request.FILES or None,
        instance=movie
    )
    if request.POST and form.is_valid():
        form.save()
        messages.success(
            request,
            'Ficha técnica del dispensador "{}" actualizada correctamente.'.format(movie.serial_code)
        )
        return redirect('movies:home')
    return render(request, 'movies/form.html', {
        'form': form,
        'movie': movie,
        'form_title': 'Editar Dispensador · {}'.format(movie.serial_code),
        'form_subtitle': 'Actualice el estado operativo, fecha de recambio de filtro o datos de ubicación.',
        'submit_label': 'Actualizar Equipo',
        'submit_icon': 'check_circle',
        'is_edit': True,
    })


@login_required
def movie_delete(request, **kwargs):
    movie = get_object_or_404(Movies, pk=kwargs.get('pk'))
    # MEJORA DE SEGURIDAD Y USABILIDAD:
    # Si la petición es GET, se despliega la Hoja de Vida del equipo con el bloque
    # de confirmación de eliminación activo para prevenir borrados accidentales.
    if request.method == 'POST':
        serial_ref = movie.serial_code
        name_ref = movie.name
        movie.delete()
        messages.warning(
            request,
            'El dispensador "{}" ({}) fue dado de baja y eliminado del inventario.'.format(name_ref, serial_ref)
        )
        return redirect('movies:home')
    return render(request, 'movies/detail.html', {
        'movie': movie,
        'confirm_delete': True,
    })


@login_required
def category_list(request):
    categories = Categories.objects.all()
    form = CategoryForm()
    return render(request, 'movies/category/category_list.html', {
        'categories': categories,
        'form': form,
    })


@login_required
def category_create(request):
    form = CategoryForm(request.POST or None)
    if request.POST and form.is_valid():
        cat = form.save()
        messages.success(
            request,
            'Categoría de filtro "{}" ({} meses de vida útil) creada exitosamente.'.format(
                cat.name, cat.minimum_age
            )
        )
        return redirect('movies:category-list')
    return render(request, 'movies/form.html', {
        'form': form,
        'form_title': 'Nueva Categoría de Filtro Purificador',
        'form_subtitle': 'Defina la etapa de filtración, norma sanitaria y vida útil máxima en meses.',
        'submit_label': 'Registrar Categoría de Filtro',
        'submit_icon': 'filter_alt',
        'is_edit': False,
    })


@login_required
def workorder_list(request):
    """
    Integración de Propuesta de Mejora (Semana 8 -> Semana 9):
    Panel central de Órdenes de Trabajo (OT) asignadas a técnicos en terreno.
    """
    status_filter = request.GET.get('estado', '').strip()
    all_orders = list(WorkOrder.objects.select_related('dispenser', 'dispenser__category').all())

    pending_count = sum(1 for o in all_orders if o.status in ('PENDIENTE', 'EN_RUTA'))
    urgent_count = sum(1 for o in all_orders if o.visit_type == 'URGENCIA' and o.status != 'FINALIZADA')
    completed_count = sum(1 for o in all_orders if o.status == 'FINALIZADA')

    orders = all_orders
    if status_filter in ('PENDIENTE', 'EN_RUTA', 'FINALIZADA'):
        orders = [o for o in all_orders if o.status == status_filter]

    return render(request, 'movies/workorders/workorder_list.html', {
        'orders': orders,
        'status_filter': status_filter,
        'total_orders': len(all_orders),
        'pending_count': pending_count,
        'urgent_count': urgent_count,
        'completed_count': completed_count,
    })


@login_required
def workorder_create(request):
    form = WorkOrderForm(request.POST or None)
    if request.POST and form.is_valid():
        order = form.save()
        messages.success(
            request,
            'Orden de Trabajo "{}" creada y despachada a {}.'.format(
                order.order_code, order.assigned_technician
            )
        )
        return redirect('movies:workorder-list')
    return render(request, 'movies/form.html', {
        'form': form,
        'form_title': 'Emitir Nueva Orden de Trabajo (OT) en Terreno',
        'form_subtitle': 'Asigne la intervención técnica a un dispensador para sincronizarla con la App Móvil.',
        'submit_label': 'Despachar Orden de Trabajo',
        'submit_icon': 'assignment_turned_in',
        'is_edit': False,
    })


@login_required
def workorder_complete(request, pk):
    """
    Cierre transaccional seguro (solo POST) de una OT:
    Actualiza la fecha de cambio de filtro del dispensador y descuenta 1 unidad en bodega.
    """
    order = get_object_or_404(WorkOrder.objects.select_related('dispenser', 'dispenser__category'), pk=pk)
    if request.method == 'POST':
        changed = order.complete_order()
        if changed:
            if order.replace_filter:
                messages.success(
                    request,
                    'OT "{}" finalizada. Filtro renovado en {} y stock actualizado ({} unid. disponibles).'.format(
                        order.order_code,
                        order.dispenser.serial_code,
                        order.dispenser.category.stock_quantity,
                    )
                )
            else:
                messages.success(
                    request,
                    'OT "{}" marcada como finalizada y sincronizada.'.format(order.order_code)
                )
        else:
            messages.warning(request, 'La OT "{}" ya se encontraba finalizada.'.format(order.order_code))
    return redirect('movies:workorder-list')


@login_required
def api_dispensers_sync(request):
    """
    Componente de Integración Cliente-Servidor (Propuesta Semana 3 / Mejora Semana 8):
    Endpoint API REST que entrega el paquete JSON con el estado de los dispensadores,
    stock de filtros en bodega, OTs activas y códigos QR para sincronización móvil offline.
    """
    dispensers = Movies.objects.select_related('category').prefetch_related('work_orders').all()
    payload = [
        {
            'id': d.pk,
            'serial_code': d.serial_code,
            'name': d.name,
            'client_name': d.client_name,
            'location': d.location,
            'filter_category': d.category.name,
            'lifespan_months': d.category.minimum_age,
            'filter_stock_available': d.category.stock_quantity,
            'filter_stock_status': d.category.stock_status['code'],
            'last_filter_change': d.release_date.strftime('%Y-%m-%d'),
            'next_maintenance_date': d.next_maintenance_date.strftime('%Y-%m-%d'),
            'filter_health': d.filter_health['code'],
            'operational_status': d.operational_status,
            'open_work_orders': sum(1 for o in d.work_orders.all() if o.status != 'FINALIZADA'),
            'qr_payload': d.qr_payload,
        }
        for d in dispensers
    ]
    return JsonResponse({
        'system': 'AquaPurify Ops - API de Sincronización Terreno',
        'api_version': '2.0',
        'count': len(payload),
        'dispensers': payload,
    })


@login_required
def api_workorders_sync(request):
    """
    Endpoint API REST de Órdenes de Trabajo (Integración Móvil/Web Semana 9):
    Permite a la App Móvil descargar la ruta diaria del técnico en formato JSON
    para operación offline en subterráneos y sincronización diferida.
    """
    orders = WorkOrder.objects.select_related('dispenser', 'dispenser__category').all()
    payload = [
        {
            'id': o.pk,
            'order_code': o.order_code,
            'title': o.name,
            'visit_type': o.visit_type,
            'visit_type_label': o.get_visit_type_display(),
            'status': o.status,
            'assigned_technician': o.assigned_technician,
            'scheduled_date': o.scheduled_date.strftime('%Y-%m-%d'),
            'replace_filter': o.replace_filter,
            'offline_captured': o.offline_captured,
            'field_notes': o.field_notes,
            'dispenser': {
                'id': o.dispenser.pk,
                'serial_code': o.dispenser.serial_code,
                'name': o.dispenser.name,
                'client_name': o.dispenser.client_name,
                'location': o.dispenser.location,
                'filter_category': o.dispenser.category.name,
                'filter_stock': o.dispenser.category.stock_quantity,
                'qr_payload': o.dispenser.qr_payload,
            },
        }
        for o in orders
    ]
    return JsonResponse({
        'system': 'AquaPurify Ops - API de Órdenes de Trabajo en Terreno',
        'api_version': '2.0',
        'count': len(payload),
        'work_orders': payload,
    })
