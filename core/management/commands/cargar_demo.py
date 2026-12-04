"""Carga datos de demostración (SOLO DEMO) que muestran las correcciones de Sonia.

Uso:  python manage.py cargar_demo

Crea un usuario normal demo@finanza.local y deja visible en la UI:
- ingreso real (Salario $12,000) y presupuesto mensual basado en él, con
  fuente de ingreso visible;
- gasto fijo Internet $500 mensual (vence el 1ro): pagado el 01-dic y su
  siguiente obligación del 01-ene en estado Pendiente; al pagar sí resta
  del presupuesto (el pago genera un único movimiento de gasto);
- otro gasto fijo pagado (Luz $350);
- deuda por pagar a Nu con fecha límite y saldo pendiente tras un abono;
- deuda por cobrar a una persona;
- ahorro con meta y aportación reservada;
- usuario normal además del administrador.

Es idempotente: si el usuario demo existe, borra sus datos y los recrea.
NO crea ni modifica al administrador.
"""
from datetime import date
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.utils import timezone

from core.models import (
    Ahorro, AbonoDeuda, Categoria, Deuda, GastoFijo, Movimiento,
    PartidaPresupuesto, Presupuesto, Usuario,
)
from core.services import abonar_deuda, aportar_ahorro, pagar_gasto_fijo

D = Decimal


class Command(BaseCommand):
    help = 'Carga datos demo realistas (solo demostración).'

    def handle(self, *args, **options):
        # Borrar primero lo que protege movimientos: los presupuestos protegen
        # su fuente de ingreso y los abonos protegen su movimiento. Si se
        # borrara al usuario directo, Django rechazaría el borrado.
        demo_qs = Usuario.objects.filter(email__iexact='demo@finanza.local')
        if demo_qs.exists():
            demo_id = demo_qs.values_list('pk', flat=True).first()
            Presupuesto.objects.filter(usuario_id=demo_id).delete()
            AbonoDeuda.objects.filter(deuda__usuario_id=demo_id).delete()
        demo_qs.delete()
        demo = Usuario.objects.create_user(
            username='demo', email='demo@finanza.local',
            password='DemoFinanza!2026', first_name='Aislinn',
            correo_verificado=True, ultima_actividad=timezone.now(),
        )
        self.stdout.write(f'Usuario demo creado: {demo.email}')

        def cat(nombre):
            return Categoria.objects.get(usuario__isnull=True, nombre=nombre)

        # 1. Ingreso real: el dinero que sí hay en cuenta.
        salario = Movimiento.objects.create(
            usuario=demo, categoria=cat('Salario / Nómina'), tipo='INGRESO',
            importe=D('12000.00'), descripcion='Salario diciembre — Nómina',
            fecha=date(2026, 12, 1), periodicidad='MENSUAL')
        Movimiento.objects.create(
            usuario=demo, categoria=cat('Freelance / Servicios Profesionales'),
            tipo='INGRESO', importe=D('2000.00'),
            descripcion='Diseño freelance — proyecto diciembre',
            fecha=date(2026, 12, 2), periodicidad='UNICO')
        self.stdout.write('  + Ingresos: Salario $12,000.00 (01-dic) y Freelance $2,000.00 (02-dic)')

        # 2. Presupuesto mensual basado en el ingreso real, con su fuente visible.
        presupuesto = Presupuesto.objects.create(
            usuario=demo, nombre='Presupuesto diciembre — Gastos del hogar',
            categoria=None, monto_limite=D('6000.00'), periodo='MENSUAL',
            fecha_inicio=date(2026, 12, 1), fecha_fin=date(2026, 12, 31),
            fuente_ingreso=salario)
        self.stdout.write(
            '  + Presupuesto mensual $6,000.00 (01–31 dic), fuente: Salario $12,000.00')
        # El presupuesto de diciembre es agrupado: dos partidas que suman su
        # total, para que se vea de qué se compone.
        PartidaPresupuesto.objects.create(
            presupuesto=presupuesto, nombre='Gastos del hogar', monto=D('3500.00'))
        PartidaPresupuesto.objects.create(
            presupuesto=presupuesto, nombre='Comida y despensa', monto=D('2500.00'))
        self.stdout.write(
            '  + Partidas del presupuesto: Gastos del hogar $3,500.00 '
            '(58.3%) y Comida y despensa $2,500.00 (41.7%)')

        # 3. Gasto fijo Internet $500 mensual, vence el 1ro: se paga y genera
        #    el siguiente vencimiento (01-ene) en estado Pendiente.
        internet = GastoFijo.objects.create(
            usuario=demo, categoria=cat('Internet y Telefonía'),
            concepto='Internet mensual', importe=D('500.00'),
            periodicidad='MENSUAL', fecha_vencimiento=date(2026, 12, 1))
        pagar_gasto_fijo(internet.pk, demo, fecha=date(2026, 12, 1))
        self.stdout.write(
            '  + Internet $500.00 mensual: PAGADO el 01-dic (resta del presupuesto) '
            'y siguiente obligación 01-ene PENDIENTE')

        # 4. Otro gasto fijo pagado.
        luz = GastoFijo.objects.create(
            usuario=demo, categoria=cat('Servicios Básicos (Luz, Agua, Gas)'),
            concepto='Luz — diciembre', importe=D('350.00'),
            periodicidad='MENSUAL', fecha_vencimiento=date(2026, 12, 2))
        pagar_gasto_fijo(luz.pk, demo, fecha=date(2026, 12, 2))
        self.stdout.write('  + Luz $350.00: PAGADO el 02-dic')

        # 5. Gastos variables para que el presupuesto tenga consumo real.
        for desc, cat_nombre, importe in [
            ('Supermercado semanal', 'Supermercado y Despensa', '850.00'),
            ('Transporte — gasolina', 'Transporte y Combustible', '300.00'),
        ]:
            Movimiento.objects.create(
                usuario=demo, categoria=cat(cat_nombre), tipo='GASTO',
                importe=D(importe), descripcion=desc, fecha=date(2026, 12, 2))
        self.stdout.write('  + Gastos variables: Supermercado $850.00 y Transporte $300.00')
        self.stdout.write(
            f'  = Presupuesto: gastado ${presupuesto.gasto_actual()} de '
            f'${presupuesto.monto_limite} ({presupuesto.porcentaje_consumido()}%)')

        # 6. Deuda por pagar a un banco, con fecha límite y saldo pendiente.
        deuda_nu = Deuda.objects.create(
            usuario=demo, persona='Nu — Tarjeta de crédito', tipo='PAGAR',
            descripcion='Tarjeta de crédito Nu', importe_original=D('1800.00'),
            fecha_registro=date(2026, 12, 3), fecha_vencimiento=date(2026, 12, 20))
        abonar_deuda(deuda_nu.pk, demo, D('300.00'), fecha=date(2026, 12, 3))
        self.stdout.write(
            '  + Deuda POR PAGAR: Nu — Tarjeta de crédito $1,800.00, vence 20-dic, '
            f'abono $300.00, saldo pendiente ${deuda_nu.saldo_pendiente}')

        # 7. Deuda por cobrar a una persona.
        Deuda.objects.create(
            usuario=demo, persona='Carlos Pérez', tipo='COBRAR',
            descripcion='Préstamo personal a Carlos Pérez',
            importe_original=D('1200.00'), fecha_registro=date(2026, 12, 3),
            fecha_vencimiento=date(2026, 12, 15))
        self.stdout.write(
            '  + Deuda POR COBRAR: Carlos Pérez $1,200.00, vence 15-dic')

        # 8. Ahorro con meta y aportación reservada.
        ahorro = Ahorro.objects.create(
            usuario=demo, titulo='Fondo de emergencia',
            monto_objetivo=D('10000.00'), porcentaje_sugerido=10,
            fecha_limite=date(2027, 6, 30))
        aportar_ahorro(ahorro, D('1000.00'))
        self.stdout.write(
            '  + Ahorro: Fondo de emergencia, meta $10,000.00, aportado $1,000.00 (10%)')

        # Admin visible como activo reciente (sin tocar su contraseña).
        Usuario.objects.filter(email__iexact='admin@finanza.local').update(
            ultima_actividad=timezone.now())
        self.stdout.write(self.style.SUCCESS(
            'Demo lista. Entra con demo@finanza.local / DemoFinanza!2026'))
