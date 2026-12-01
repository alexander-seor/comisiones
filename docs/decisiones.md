# Registro de decisiones

Cada decisión indica qué se decidió, por qué y sus consecuencias.
Una decisión no se borra: si cambia, se agrega una nueva que la reemplaza.

---

## D-001 · Plataforma para toda la empresa
- **Decisión:** el sistema es una plataforma permanente para todas las áreas. Corporate es el primer caso.
- **Motivo:** evitar construir un sistema distinto por área.
- **Consecuencia:** cada área nueva se agrega con configuración (áreas, cargos, reglas), sin modificar el motor.

## D-002 · HubSpot como fuente de ventas
- **Decisión:** las ventas se leen desde HubSpot, solo lectura.
- **Motivo:** es el registro comercial oficial y permite identificar al dueño de cada negocio.
- **Consecuencia:** cada trabajador debe tener registrado su ID de usuario de HubSpot.

## D-003 · Talana gestiona la firma
- **Decisión:** el trabajador firma u objeta su liquidación en Talana.
- **Motivo:** el trabajador no entra al sistema; Talana ya es la plataforma de RR. HH.
- **Consecuencia:** si se objeta, se emite una nueva versión y la anterior se conserva.

## D-004 · Base de datos
- **Decisión:** SQLite en desarrollo y PostgreSQL en producción, con SQLAlchemy y Alembic.
- **Motivo:** SQLite no requiere instalación para aprender y probar; PostgreSQL soporta varios usuarios y respaldos.
- **Consecuencia:** montos en pesos enteros, fechas como fecha real, sin funciones exclusivas de SQLite y conexión definida en `.env`.

## D-005 · Conciliación humana antes del PDF
- **Decisión:** un administrador con credenciales revisa, ajusta y aprueba cada liquidación después del cálculo y antes del PDF.
- **Motivo:** ningún pago sale sin revisión humana.
- **Consecuencia:** todo ajuste registra monto, motivo, autor y fecha; el PDF solo se genera desde liquidaciones aprobadas y no calcula nada.

## D-006 · Timbre por área
- **Decisión:** timbre base común + nombre del área + "Emitido dd-mm-aaaa".
- **Motivo:** identidad institucional única con distinción por área.
- **Consecuencia:** un solo diseño base que se adapta por configuración.

## D-007 · Envío al correo personal y a Talana
- **Decisión:** la liquidación se envía al correo personal del trabajador y se carga en Talana.
- **Motivo:** el trabajador conserva su copia y la firma queda en el sistema oficial.
- **Consecuencia:** cada trabajador debe tener registrado su correo personal.

## D-008 · n8n como orquestador
- **Decisión:** n8n maneja el calendario, los correos, la carga en Talana, la consulta de firmas y los avisos.
- **Motivo:** automatizar el ciclo mensual sin intervención manual en tareas repetitivas.
- **Consecuencia:** n8n no calcula ni modifica comisiones; solo pide acciones a la API. Los flujos se exportan a `n8n/` sin credenciales.

## D-009 · FastAPI como API del sistema
- **Decisión:** FastAPI es la puerta de entrada por la que sistemas externos (n8n) piden acciones a la librería `comisiones`.
- **Motivo:** n8n no ejecuta código Python; necesita una dirección web a la cual llamar.
- **Consecuencia:** la API no contiene lógica de cálculo, solo llama a la librería. Streamlit y FastAPI usan la misma librería, por lo que siempre obtienen los mismos resultados.