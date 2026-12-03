# Credenciales DEMO — Finanza. (solo demostración)

> ⚠️ Son cuentas de demostración para la entrega y la revisión de la
> profesora. **No son cuentas reales ni deben usarse en producción.**
> Cambia las contraseñas antes de un uso real.

## Administrador (Django admin `/admin/` y panel `/admin-panel/`)

- Correo: `admin@finanza.local`
- Usuario: `administrador`
- Contraseña: `FinanzaDemo!2026`

Comportamiento al entrar por primera vez:
- En **`/admin/`** entra directo con estas credenciales (es el link que
  pide el reforzamiento).
- En **`/login/`** (la página normal) el sistema le pide cambiar la
  contraseña en el primer ingreso y después lo lleva a `/admin-panel/`.

## Usuario normal de demostración (dashboard, presupuestos, deudas...)

- Correo: `demo@finanza.local`
- Usuario: `demo`
- Contraseña: `DemoFinanza!2026`
- Nombre: Aislinn (demo)

## Qué muestra la cuenta demo al entrar

| Dato | Valor |
|---|---|
| Ingreso real | Salario $12,000.00 (01-dic) + Freelance $2,000.00 |
| Dinero disponible | $10,700.00 |
| Presupuesto diciembre | $2,000.00 gastados de $6,000.00 (33.3%), financiado por el Salario |
| Internet $500 mensual | Pagado el 01-dic (sí restó del presupuesto) y siguiente obligación 01-ene Pendiente |
| Luz $350 | Pagado el 02-dic |
| Deuda por pagar | Nu — Tarjeta de crédito, $1,800.00, vence 20-dic, abono $300.00, saldo $1,500.00 |
| Deuda por cobrar | Carlos Pérez, $1,200.00, vence 15-dic |
| Ahorro | Fondo de emergencia, meta $10,000.00, aportado $1,000.00 (10%) |

## Cómo se cargan / se recrean

```bash
python manage.py cargar_demo
```

Es idempotente: borra y recrea solo la cuenta demo. En Render lo ejecuta
`build.sh` en cada deploy. Para recrearla en local, corre el comando
después de `migrate` y `cargar_categorias`.
