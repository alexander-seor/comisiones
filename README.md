# Sistema de Comisiones – Wall Street English Chile

Plataforma permanente para calcular, conciliar, emitir y validar las liquidaciones de comisiones de todas las áreas de Wall Street English Chile.

El sistema obtiene las ventas desde HubSpot, las enlaza con cada trabajador, aplica las reglas de comisión vigentes de su área y cargo, permite que un administrador revise y apruebe los resultados, genera un PDF por trabajador con el timbre de su área, lo envía por correo y a Talana, y registra la firma del trabajador como validación final. Las tareas recurrentes se automatizan con n8n y, en una etapa futura, un asistente de IA (RAG) permitirá consultar reglas y liquidaciones en lenguaje natural.

> Corporate es el primer caso de uso. Las demás áreas se incorporan agregando su configuración, sin modificar el motor.

---

## 1. Funcionalidades

- Registro permanente de áreas, cargos, trabajadores y esquemas de comisión con fecha de vigencia.
- Sincronización de ventas desde HubSpot (solo lectura).
- Enlace de cada venta con su asesora mediante el ID de usuario de HubSpot.
- Cálculo de comisiones según reglas configurables por área y cargo.
- Separación de formas de pago: buena forma, mala forma, orden de compra SENCE y pagos mixtos.
- Alertas automáticas de datos faltantes, inconsistentes o reglas inexistentes.
- Conciliación: revisión, ajustes y aprobación por un administrador con credenciales.
- Generación de Excel consolidado y PDF individual con el timbre de cada área.
- Envío al correo personal del trabajador y carga en Talana.
- Firma del trabajador en Talana; al firmarse, la liquidación queda validada.
- Versionado de liquidaciones y auditoría completa de cada cambio.
- Automatización de tareas recurrentes con n8n.
- (Futuro) Asistente de IA con RAG para consultar reglas, liquidaciones e historial.

---

## 2. Flujo mensual

```text
0. Configuración      Áreas, cargos, trabajadores, reglas e ID de HubSpot
1. Período            El administrador elige el período comercial; el mes de pago es el siguiente
2. Ventas             Sincronización desde HubSpot y enlace con cada asesora   (n8n puede programarlo)
3. Cálculo            Regla vigente → venta comisionable → meta y tramo → comisión, bonos y ajustes
4. Conciliación       Revisión del administrador → ajustes → aprobación         (siempre humana)
5. PDF                Solo liquidaciones aprobadas, con el timbre del área
6. Envío              Correo personal + Talana                                 (n8n)
7. Firma              Firmada → VALIDADA · Objetada → nueva versión            (n8n consulta Talana)
```

Diagrama detallado: [`docs/flujo.md`](docs/flujo.md)

### Estados de una liquidación

`CALCULADA → APROBADA → EMITIDA → ENVIADA → VALIDADA`
Si el trabajador la objeta: `OBJETADA → nueva versión → APROBADA → …`

---

## 3. Arquitectura

### 3.1 Vista general

```text
                         ┌───────────────────────────────┐
                         │  n8n (orquestador)            │
                         │  Calendario · correos · Talana│
                         │  consulta de firmas · avisos  │
                         └──────────────┬────────────────┘
                                        │ HTTP
┌────────────────────────┐   ┌──────────▼───────────────┐
│ Streamlit (app.py)     │   │ API del sistema (FastAPI)│
│ Pantalla del           │   │ /sincronizar /calcular   │
│ administrador          │   │ /emitir /firmas /ia      │
└───────────┬────────────┘   └──────────┬───────────────┘
            │  ambos usan la misma librería; ninguno calcula por su cuenta
┌───────────▼───────────────────────────▼──────────────────────┐
│  LIBRERÍA DEL SISTEMA (src/comisiones)                       │
│  integraciones · normalizacion · reglas · calculo            │
│  validacion · reportes · seguridad · ia (futuro)             │
└───────────────────────────────┬──────────────────────────────┘
                                │ SQLAlchemy
┌───────────────────────────────▼──────────────────────────────┐
│  BASE DE DATOS                                               │
│  SQLite (desarrollo) → PostgreSQL (producción)               │
│  Alembic (migraciones) · pgvector (futuro, para el RAG)      │
└──────────────────────────────────────────────────────────────┘

Sistemas externos: HubSpot (ventas) · Talana (firma) · Correo · Proveedor de IA (futuro)
```

### 3.2 Responsabilidades

| Pieza | Responsabilidad |
|---|---|
| `src/comisiones` | Reglas, cálculo, base de datos, PDF y auditoría. **Única fuente de verdad** |
| Streamlit (`app.py`) | Interfaz del administrador: revisar, ajustar y aprobar |
| FastAPI (`api/`) | Puerta de entrada para n8n y otros sistemas |
| n8n | Programación de tareas, envíos, Talana, notificaciones y reintentos. **No calcula** |
| Asistente de IA (futuro) | Lee, explica y sugiere. **Nunca calcula ni modifica comisiones** |

### 3.3 Principios

1. **Reglas fuera del código.** Tasas, tramos, metas y bonos viven en `config/` con fecha de vigencia y documento de respaldo.
2. **Trazabilidad.** Toda cifra se puede rastrear hasta la venta y la regla que la originó.
3. **Nada se borra.** Las correcciones son ajustes o nuevas versiones; el dato original se conserva.
4. **El PDF no calcula.** Excel y PDF se generan desde el mismo resultado aprobado.
5. **Fuentes de solo lectura.** HubSpot y Google Drive nunca se modifican.
6. **La aprobación es humana.** Nada se emite ni se envía sin la aprobación de un administrador.
7. **Separación de responsabilidades.** Interfaz, API, orquestación e IA solo llaman a la librería.

### 3.4 Estructura del proyecto

```text
comisiones/
├── app.py                      # Interfaz Streamlit (punto de entrada)
├── api/                        # API FastAPI para n8n
├── pyproject.toml              # Define la librería "comisiones"
├── requirements.txt            # Dependencias
├── README.md
├── .env.example                # Variables de ejemplo (sin claves reales)
├── .gitignore
├── docker-compose.yml          # Sistema + PostgreSQL + n8n (producción)
├── alembic/                    # Migraciones de la base de datos
├── assets/                     # Logo y timbre base (SVG)
├── config/
│   ├── areas.yaml              # Áreas y texto del timbre
│   └── reglas/
│       └── <area>.yaml         # Reglas de comisión por área
├── data/                       # Base SQLite y archivos locales (no se suben)
├── docs/
│   ├── decisiones.md           # Decisiones del proyecto
│   ├── reglas_negocio.md       # Reglas confirmadas y su respaldo
│   └── flujo.md                # Diagrama del flujo
├── logs/                       # Registros de ejecución (no se suben)
├── n8n/                        # Flujos de n8n exportados (sin credenciales)
├── outputs/                    # Excel y PDF generados (no se suben)
├── src/
│   └── comisiones/
│       ├── db/                 # Modelos y conexión (SQLAlchemy)
│       ├── integraciones/      # HubSpot, Talana y correo
│       ├── carga/              # Lectura de archivos (Excel, Drive)
│       ├── normalizacion/      # Limpieza y homologación
│       ├── reglas/             # Lectura de reglas y períodos
│       ├── calculo/            # Motor de comisiones
│       ├── validacion/         # Alertas y conciliación
│       ├── reportes/           # Excel, PDF y timbre
│       ├── seguridad/          # Usuarios, roles y auditoría
│       └── ia/                 # Asistente RAG (futuro)
└── tests/                      # Pruebas automáticas (pytest)
```

### 3.5 Tablas principales

| Grupo | Tablas |
|---|---|
| Organización | `areas`, `cargos`, `trabajadores`, `asignaciones_esquema` |
| Reglas | `esquemas`, `reglas` (con vigencia y respaldo) |
| Operación | `periodos`, `ventas`, `pagos_venta`, `participaciones` |
| Resultados | `liquidaciones`, `detalle_liquidacion`, `ajustes`, `alertas` |
| Documentos | `documentos` (versión y hash), `envios`, `firmas`, `observaciones` |
| Seguridad | `usuarios`, `roles`, `auditoria` |
| IA (futuro) | `documentos_ia`, `fragmentos` (con vectores en pgvector) |

Reglas de diseño: montos en **pesos enteros**, fechas como **fecha real**, sin funciones exclusivas de SQLite.

---

## 4. Roles del sistema

| Rol | Permisos |
|---|---|
| Administrador | Configurar, sincronizar, calcular, ajustar, aprobar, emitir y reabrir |
| Revisor (opcional) | Ver resultados y registrar observaciones, sin modificar |
| Trabajador | No entra al sistema; firma u objeta su liquidación en Talana |

Toda acción con credenciales queda registrada en `auditoria`: quién, cuándo, valor anterior, valor nuevo y motivo.

---

## 5. Requisitos de software

### 5.1 Herramientas de desarrollo

| Herramienta | Uso | Etapa |
|---|---|---|
| Windows 10/11 | Sistema operativo de desarrollo | Actual |
| Python 3.11 o superior | Lenguaje del sistema | Actual |
| Git + GitHub (repositorio privado) | Control de versiones | Actual |
| Visual Studio Code | Editor | Actual |
| Extensiones Python y Markdown Preview Mermaid Support | Código y diagramas | Actual |
| DBeaver | Ver y consultar la base de datos | Base de datos |
| Postman o Bruno | Probar APIs de HubSpot, Talana y del sistema | Integraciones |
| Docker Desktop | Ejecutar PostgreSQL y n8n localmente | Producción |

### 5.2 Librerías de Python

| Librería | Uso | Estado |
|---|---|---|
| `pandas` | Tratamiento de datos | Instalada |
| `openpyxl` | Lectura de Excel | Instalada |
| `xlsxwriter` | Excel con formato | Instalada |
| `streamlit` | Interfaz del administrador | Instalada |
| `reportlab` | PDF | Instalada |
| `PyYAML` | Configuración de reglas | Instalada |
| `python-dotenv` | Variables privadas | Instalada |
| `pytest` | Pruebas | Instalada |
| `SQLAlchemy` | Acceso a base de datos | Por instalar |
| `alembic` | Migraciones de base de datos | Por instalar |
| `requests` o `httpx` | Llamadas a HubSpot y Talana | Por instalar |
| `bcrypt` | Cifrado de contraseñas | Por instalar |
| `fastapi` + `uvicorn` | API del sistema | Por instalar |
| `pydantic` | Validación de datos de la API | Por instalar |
| `psycopg` | Conexión a PostgreSQL | Producción |
| `pgvector` + cliente del modelo de IA | Asistente RAG | Futuro |

### 5.3 Servicios en producción

| Servicio | Uso |
|---|---|
| PostgreSQL 15+ | Base de datos permanente |
| n8n | Orquestación y automatización |
| Proxy HTTPS (Caddy o Nginx) | Acceso seguro por web |
| Docker Compose | Instalación uniforme de todos los servicios |

### 5.4 Accesos externos

| Servicio | Qué se necesita | Responsable |
|---|---|---|
| HubSpot | App privada con token de solo lectura (negocios, propietarios, contactos) | Administrador de HubSpot |
| Talana | Acceso a la API para cargar documentos y consultar firmas | RR. HH. / Talana |
| Correo | Cuenta de envío (SMTP o Google Workspace) | TI |
| Nómina | Trabajadores con área, cargo, correo y usuario de HubSpot | RR. HH. |
| Reglas | Contratos y anexos de comisión vigentes por área | RR. HH. y gerencias |
| Identidad visual | Logo vectorial y autorización del timbre | Marketing |
| Proveedor de IA (futuro) | Contrato empresarial con política de privacidad y no retención | Gerencia / TI |

---

## 6. Requisitos de hardware

### 6.1 Desarrollo (computador local)

| Recurso | Mínimo | Recomendado |
|---|---|---|
| Procesador | 4 núcleos | 4–8 núcleos con virtualización activada (Docker) |
| Memoria RAM | 8 GB | 16 GB |
| Disco libre | 20 GB | 50 GB SSD |
| Red | Internet estable | — |

### 6.2 Producción (servidor)

Recomendación: una máquina virtual en la nube con Docker.

| Recurso | Especificación |
|---|---|
| CPU | 2–4 vCPU |
| Memoria RAM | 8 GB (sistema, PostgreSQL y n8n) |
| Disco | 80 GB SSD |
| Sistema operativo | Ubuntu Server LTS |
| Dominio | Subdominio de la empresa con certificado HTTPS |
| Acceso | VPN o lista de IP permitidas |
| Respaldos | Copia diaria de la base fuera del servidor, con 30 días de retención |

### 6.3 Asistente de IA (futuro)

| Opción | Hardware adicional |
|---|---|
| API de proveedor de IA (recomendada para empezar) | Ninguno |
| Modelo propio en servidor | GPU con 16–24 GB de VRAM (modelo pequeño) o 48 GB o más (modelo grande) |

---

## 7. Instalación (desarrollo)

```powershell
# 1. Clonar el repositorio
git clone https://github.com/alexander-seor/comisiones.git
cd comisiones

# 2. Crear y activar el entorno virtual
python -m venv .venv
.venv\Scripts\activate

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Instalar el proyecto como librería editable
pip install -e .

# 5. Crear el archivo de variables privadas
copy .env.example .env
```

## 8. Uso

```powershell
# Abrir la interfaz del administrador
streamlit run app.py

# Ejecutar las pruebas
pytest
```

La interfaz se abre en `http://localhost:8501`.

---

## 9. Seguridad, privacidad y aspectos legales

Nunca se suben a GitHub:

- RUT, correos personales u otros datos personales.
- Ventas, sueldos o comisiones reales.
- Archivos de la base de datos (`*.db`) y respaldos.
- Archivos `.env`, tokens, contraseñas o credenciales de n8n.
- Excel y PDF generados.
- Registros (`logs/`).
- Archivos originales de Drive.
- El entorno virtual `.venv`.

El repositorio solo contiene código, documentación, configuraciones de ejemplo, pruebas y datos ficticios.

Medidas adicionales:

- Contraseñas cifradas con `bcrypt`.
- Tokens con permisos mínimos (solo lectura cuando sea posible).
- Auditoría de cada cambio realizado con credenciales.
- La firma electrónica es gestionada por Talana.
- El tratamiento de datos personales debe revisarse con el área legal según la normativa chilena vigente (Ley 21.719).
- Ningún dato sensible se envía a un proveedor de IA sin contrato y política de privacidad aprobados.

---

## 10. Personas involucradas

| Rol | Participación |
|---|---|
| Líder del proyecto / desarrollador | Construcción y mantenimiento del sistema |
| Sponsor (gerencia) | Aprobación del proyecto, presupuesto y servidor |
| RR. HH. | Nómina, contratos, Talana y comunicación con trabajadores |
| Finanzas / Remuneraciones | Validación y aprobación de liquidaciones |
| TI | Servidor, correo, seguridad y respaldos |
| Administrador de HubSpot | Token y calidad de los datos de ventas |
| Legal | Datos personales y documentos |

---

## 11. Hoja de ruta

| Etapa | Contenido | Estado |
|---|---|---|
| 1 | Cimientos: estructura, librería, interfaz base y primeras pruebas | En curso |
| 2 | Base de datos: modelos, SQLite y migraciones | Pendiente |
| 3 | Configuración de áreas, cargos y reglas | Pendiente |
| 4 | Integración con HubSpot y enlace con asesoras | Pendiente |
| 5 | Motor de cálculo y alertas | Pendiente |
| 6 | Conciliación, ajustes y aprobación con credenciales | Pendiente |
| 7 | Excel y PDF con timbre por área | Pendiente |
| 8 | API del sistema (FastAPI) | Pendiente |
| 9 | Envío por correo y carga en Talana | Pendiente |
| 10 | Firma en Talana y validación | Pendiente |
| 11 | Automatización con n8n | Pendiente |
| 12 | Producción: Docker, PostgreSQL, servidor y respaldos | Pendiente |
| 13 | Asistente de IA (RAG) con pgvector | Futuro |
