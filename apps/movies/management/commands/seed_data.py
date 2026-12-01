import os
from datetime import date, timedelta
from django.conf import settings
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from PIL import Image, ImageDraw
from apps.movies.models import Categories, Movies


def generate_dispenser_image(filename, title, serial_code, accent_color):
    """Genera una ilustración limpia de dispensador de agua para pruebas locales."""
    media_dir = os.path.join(settings.MEDIA_ROOT, 'movies')
    os.makedirs(media_dir, exist_ok=True)
    filepath = os.path.join(media_dir, filename)

    img = Image.new('RGB', (640, 420), color=(236, 246, 248))
    draw = ImageDraw.Draw(img)

    # Fondo decorativo superior
    draw.rectangle([(0, 0), (640, 85)], fill=accent_color)
    draw.rectangle([(0, 385), (640, 420)], fill=(38, 50, 56))

    # Cuerpo del dispensador de agua
    draw.rectangle([(225, 60), (415, 375)], fill=(250, 252, 252), outline=(144, 164, 174), width=3)
    draw.rectangle([(238, 75), (402, 130)], fill=(38, 50, 56))
    # Indicadores LED de purificación y temperatura (Fría / Caliente / Purificada)
    draw.ellipse([(260, 95), (276, 111)], fill=(0, 200, 83))
    draw.ellipse([(290, 95), (306, 111)], fill=(0, 176, 255))
    draw.ellipse([(320, 95), (336, 111)], fill=(255, 82, 82))

    # Nicho de dispensado y gota de agua
    draw.rectangle([(252, 150), (388, 255)], fill=(207, 216, 220), outline=(120, 144, 156), width=2)
    draw.rectangle([(285, 152), (302, 175)], fill=(2, 136, 209))
    draw.rectangle([(338, 152), (355, 175)], fill=(211, 47, 47))
    # Vaso / Flujo de agua
    draw.polygon([(294, 178), (300, 235), (288, 235)], fill=(79, 195, 247))

    # Compartimento inferior de filtros (Red Hídrica)
    draw.rectangle([(242, 272), (398, 360)], fill=(224, 242, 241), outline=accent_color, width=2)
    # 3 cartuchos de filtro internos visibles
    draw.rectangle([(262, 286), (288, 348)], fill=(0, 131, 143))
    draw.rectangle([(307, 286), (333, 348)], fill=(0, 150, 136))
    draw.rectangle([(352, 286), (378, 348)], fill=(2, 119, 189))

    # Etiqueta QR simulada en el costado del dispensador
    draw.rectangle([(435, 130), (585, 270)], fill=(255, 255, 255), outline=accent_color, width=2)
    draw.text((450, 145), "SERIE QR ACTIVA", fill=accent_color)
    draw.text((450, 170), serial_code, fill=(38, 50, 56))
    draw.text((450, 200), title[:22], fill=(84, 110, 122))
    draw.text((450, 225), "Red Hidrica NCh409", fill=(0, 121, 107))

    img.save(filepath, format='JPEG', quality=92)
    return 'movies/{}'.format(filename)


class Command(BaseCommand):
    help = 'Carga usuarios coordinadores, categorías de filtros purificadores y dispensadores en comodato.'

    def handle(self, *args, **options):
        os.makedirs(os.path.join(settings.BASE_DIR, 'static'), exist_ok=True)
        os.makedirs(settings.MEDIA_ROOT, exist_ok=True)

        # 1. Crear usuarios de prueba
        users_data = [
            ('admin', 'admin@aquapurify.cl', 'admin1234', True),
            ('mrodriguez', 'm.rodriguez@aquapurify.cl', 'unab2026', True),
            ('mtoro', 'm.toro@aquapurify.cl', 'unab2026', False),
        ]
        for username, email, pwd, is_super in users_data:
            user, created = User.objects.get_or_create(username=username, defaults={'email': email})
            user.set_password(pwd)
            user.is_staff = True
            user.is_superuser = is_super
            user.save()

        # 2. Crear Categorías de Filtros Purificadores
        categories_data = [
            {
                'name': 'Filtro Sedimentos Polipropileno 5μm (PP)',
                'filtration_stage': 'Etapa 1 · Sedimentos (PP)',
                'minimum_age': 6,
                'technical_spec': 'Retención partículas ≥5 micras · Caudal 3.8 L/min · NCh 409/1',
            },
            {
                'name': 'Filtro Carbón Activado Granular (GAC)',
                'filtration_stage': 'Etapa 2 · Carbón Granular (GAC)',
                'minimum_age': 6,
                'technical_spec': 'Absorción de cloro libre (99%), compuestos orgánicos, olor y sabor',
            },
            {
                'name': 'Filtro Carbón en Bloque Sinterizado (CTO)',
                'filtration_stage': 'Etapa 3 · Carbón en Bloque (CTO)',
                'minimum_age': 6,
                'technical_spec': 'Malla fina 1 micra · Clarificación profunda y decloración secundaria',
            },
            {
                'name': 'Membrana Ultrafiltración Capilar (UF 0.01μm)',
                'filtration_stage': 'Etapa 4 · Ultrafiltración / RO',
                'minimum_age': 12,
                'technical_spec': 'Barrera bacteriológica 0.01 micras · Conserva minerales esenciales',
            },
            {
                'name': 'Lámpara Germicida Ultravioleta (UV-C 11W)',
                'filtration_stage': 'Etapa 5 · Esterilización UV',
                'minimum_age': 12,
                'technical_spec': 'Esterilización 254nm · Inactivación 99.99% microorganismos patógenos',
            },
        ]

        cat_map = {}
        for cdata in categories_data:
            cat, _ = Categories.objects.update_or_create(
                name=cdata['name'],
                defaults={
                    'filtration_stage': cdata['filtration_stage'],
                    'minimum_age': cdata['minimum_age'],
                    'technical_spec': cdata['technical_spec'],
                }
            )
            cat_map[cdata['name']] = cat

        # 3. Crear Dispensadores de Agua en Comodato (distintos estados de vigencia)
        today = date.today()
        dispensers_data = [
            {
                'serial_code': 'QR-SCL-2026-001',
                'name': 'Dispensador Glacier Pro Torre Inox',
                'client_name': 'Clínica Santa María S.A.',
                'location': 'Casino Subterráneo Piso -2 (Zona sin cobertura móvil · Modo Offline)',
                'category': cat_map['Filtro Carbón en Bloque Sinterizado (CTO)'],
                'release_date': today - timedelta(days=45),  # Vigente (quedan ~135 días)
                'operational_status': 'OPERATIVO',
                'description': 'Presión de red hídrica 3.2 bar óptima. Enchufe a 1.2m. Operación en subterráneo requiere sincronización diferida de firma digital y fotografías en la App Móvil.',
                'img_file': 'dispensador_001.jpg',
                'color': (0, 131, 143),
            },
            {
                'serial_code': 'QR-SCL-2026-002',
                'name': 'Purificador AquaTouch Pedestal UV',
                'client_name': 'Universidad Andrés Bello · Sede República',
                'location': 'Hall Central Edificio R1, Piso 1 (Conexión Red Hídrica Matriz)',
                'category': cat_map['Lámpara Germicida Ultravioleta (UV-C 11W)'],
                'release_date': today - timedelta(days=340),  # Próximo a recambio (quedan 20 días de 360)
                'operational_status': 'MANTENCION_PREVENTIVA',
                'description': 'Alto flujo de usuarios (850 litros/semana). Alerta preventiva activada: programar OT de recambio de bulbo UV-C y sanitización de estanque frío/caliente.',
                'img_file': 'dispensador_002.jpg',
                'color': (239, 108, 0),
            },
            {
                'serial_code': 'QR-SCL-2026-003',
                'name': 'Dispensador Sobremesa PureFlow Compact',
                'client_name': 'Centro Logístico Pudahuel SpA',
                'location': 'Bodega Central Sector C · Comedor Operarios (Subterráneo -1)',
                'category': cat_map['Filtro Sedimentos Polipropileno 5μm (PP)'],
                'release_date': today - timedelta(days=198),  # Vencido hace 18 días (vida útil 180 días)
                'operational_status': 'URGENCIA_FILTRACION',
                'description': 'Filtro PP excedió los 6 meses de vida útil sanitaria y presenta baja de caudal por saturación de sedimentos. Se despachó notificación Push de urgencia al técnico de zona poniente.',
                'img_file': 'dispensador_003.jpg',
                'color': (198, 40, 40),
            },
            {
                'serial_code': 'QR-SCL-2026-004',
                'name': 'Dispensador Industrial HydroMax 50L',
                'client_name': 'Hospital Clínico Metropolitano',
                'location': 'Pabellón Ambulatorio Piso 3 · Sala de Espera Norte',
                'category': cat_map['Membrana Ultrafiltración Capilar (UF 0.01μm)'],
                'release_date': today - timedelta(days=90),  # Vigente (quedan 270 días)
                'operational_status': 'OPERATIVO',
                'description': 'Factibilidad aprobada con válvula reguladora de presión de 1/4". Última auditoría microbiológica aprobada según NCh 409/1 con firma digital recepcionada.',
                'img_file': 'dispensador_004.jpg',
                'color': (0, 121, 107),
            },
            {
                'serial_code': 'QR-SCL-2026-005',
                'name': 'Dispensador Glacier Pro Torre Inox',
                'client_name': 'Banco Corporativo Andino',
                'location': 'Torre Financiera Las Condes · Piso 14 Cafetería Central',
                'category': cat_map['Filtro Carbón Activado Granular (GAC)'],
                'release_date': today - timedelta(days=158),  # Próximo a vencer (quedan 22 días de 180)
                'operational_status': 'MANTENCION_PREVENTIVA',
                'description': 'Contrato en comodato #CMD-4092. Coordinar visita preventiva para reemplazo de cartucho GAC y descuento automático en bodega central.',
                'img_file': 'dispensador_005.jpg',
                'color': (2, 119, 189),
            },
        ]

        for ddata in dispensers_data:
            img_rel_path = generate_dispenser_image(
                ddata['img_file'],
                ddata['name'],
                ddata['serial_code'],
                ddata['color']
            )
            Movies.objects.update_or_create(
                serial_code=ddata['serial_code'],
                defaults={
                    'name': ddata['name'],
                    'client_name': ddata['client_name'],
                    'location': ddata['location'],
                    'category': ddata['category'],
                    'release_date': ddata['release_date'],
                    'operational_status': ddata['operational_status'],
                    'description': ddata['description'],
                    'image': img_rel_path,
                }
            )

        self.stdout.write(self.style.SUCCESS(
            'Datos semilla cargados: {} categorías de filtros y {} dispensadores en comodato.'.format(
                Categories.objects.count(), Movies.objects.count()
            )
        ))
