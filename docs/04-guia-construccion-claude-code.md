# SISTEMA DE GESTIÓN DE PROPIEDADES

**Guía de Construcción con Claude Code**

16 módulos — prompts listos para copiar y pegar en Claude Code

v1.0 — Mayo 2026

## 1. Cómo usar este documento

Este documento contiene todos los prompts para construir el Sistema de Gestión de Propiedades con Claude Code. Cada prompt produce un resultado concreto y verificable antes de pasar al siguiente.

**Convenciones visuales:**

- Bloque **"Prompt para Claude Code"**: texto para copiar y pegar en Claude Code.
- Bloque de código `bash`: comando para ejecutar en tu terminal Linux.
- Cita (líneas que empiezan con ✓): lo que debes ver en pantalla para confirmar que el paso funcionó.

### 1.1 Orden obligatorio de construcción

| # | Módulo | Resultado | Tiempo estimado |
|---|---|---|---|
| 0 | Preparación del entorno | Servidor configurado y listo | 1-2 horas |
| 1 | Base de datos | 36 tablas en PostgreSQL con triggers | 1 hora |
| 2 | Backend — autenticación y utilidades | FastAPI con JWT y funciones financieras | 1-2 horas |
| 3 | Backend — propiedades y contratos | Endpoints de gestión principal | 1-2 horas |
| 4 | Backend — finanzas | Pagos, gastos, créditos, flujo de caja | 1-2 horas |
| 5 | Backend — inversiones y módulos restantes | Todos los endpoints del negocio | 1-2 horas |
| 6 | Backend — automatización y reportes | Bot, notificaciones, PDFs | 1-2 horas |
| 7 | Frontend — estructura y login | React PWA con navegación y auth | 1-2 horas |
| 8 | Frontend — dashboard | Pantalla de inicio completa | 1-2 horas |
| 9 | Frontend — propiedades | Fichas, expediente, crédito | 1-2 horas |
| 10 | Frontend — contratos y pagos | Gestión de inquilinos completa | 1-2 horas |
| 11 | Frontend — finanzas | Flujo de caja, plan vs real | 1 hora |
| 12 | Frontend — inversiones y contabilidad | Embudo kanban y bandeja del bot | 1-2 horas |
| 13 | Frontend — sección sistema | Admin panel completo | 1 hora |
| 14 | Pruebas de integración | Sistema verificado end-to-end | 1-2 horas |
| 15 | Despliegue en producción | Nginx, SSL, DuckDNS, backups | 1-2 horas |

### 1.2 Reglas para usar Claude Code

- Abre Claude Code en la terminal desde la carpeta del proyecto: cd ~/sgp && claude

- Si Claude Code genera algo distinto a lo esperado en la verificación, usa el prompt de corrección al final de cada módulo.

- Guarda el código generado antes de cerrar la sesión. Claude Code no recuerda sesiones anteriores.

- Si Claude Code te pregunta algo ambiguo, responde: 'Sigue la especificación del prompt. Si hay duda, elige la opción más simple.'

- Trabaja siempre con el entorno virtual activado: source ~/sgp/backend/venv/bin/activate

## Módulo 0 — Preparación del entorno

Configura tu PC Linux como entorno de desarrollo. Ejecuta estos comandos en la terminal, NO en Claude Code.

### 0.1 Instalar herramientas

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y python3 python3-pip python3-venv nodejs npm git curl postgresql postgresql-contrib
npm install -g @anthropic-ai/claude-code
python3 --version && node --version && claude --version
```

> ✓ Debes ver versiones de Python (3.10+), Node (18+) y claude sin errores.
> ✓ Si algo falla, anota el error y úsalo en el prompt de corrección al final.

### 0.2 Crear estructura del proyecto

```bash
mkdir -p ~/sgp/{backend,frontend,docs,scripts,backups,almacenamiento}
cd ~/sgp && git init
echo 'node_modules/\n__pycache__/\n.env\n*.pyc\nvenv/' > .gitignore
cd backend && python3 -m venv venv && source venv/bin/activate
pwd && ls ~/sgp
```

> ✓ Ves las carpetas: backend frontend docs scripts backups almacenamiento
> ✓ El prompt muestra (venv) al inicio — el entorno virtual está activo.

### 0.3 Configurar PostgreSQL

```bash
sudo systemctl start postgresql && sudo systemctl enable postgresql
sudo -u postgres psql -c "CREATE USER sgp_user WITH PASSWORD 'sgp_pass_2026';"
sudo -u postgres psql -c "CREATE DATABASE sgp_db OWNER sgp_user;"
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE sgp_db TO sgp_user;"
psql -h localhost -U sgp_user -d sgp_db -c '\conninfo'
```

> ✓ Ves: 'You are connected to database sgp_db as user sgp_user'
> ✓ Anota la contraseña (sgp_pass_2026). La cambiarás en el Módulo 15.

### 0.4 Prompt — Configuración inicial del proyecto

Abre Claude Code: cd ~/sgp && claude — luego pega este prompt:

**Prompt para Claude Code:**

```text
Configuración inicial del proyecto SGP (Sistema de Gestión de Propiedades).

Stack: Python 3.10 + FastAPI + PostgreSQL + React. Sistema operativo: Linux Ubuntu.
El usuario no tiene experiencia en programación, así que todo debe ser automático.

TAREA 1 — Crea ~/sgp/backend/requirements.txt con estas dependencias exactas:
fastapi==0.111.0
uvicorn[standard]==0.29.0
sqlalchemy==2.0.30
alembic==1.13.1
psycopg2-binary==2.9.9
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
python-multipart==0.0.9
pdfplumber==0.11.0
openpyxl==3.1.2
weasyprint==62.3
httpx==0.27.0
python-dotenv==1.0.1
pywebpush==2.0.0
apscheduler==3.10.4
google-auth==2.29.0
google-api-python-client==2.128.0

TAREA 2 — Crea ~/sgp/backend/.env con este contenido exacto:
DATABASE_URL=postgresql://sgp_user:sgp_pass_2026@localhost:5432/sgp_db
SECRET_KEY=dev_secret_key_cambiar_en_produccion_min_64_caracteres_xxxxxxxxxxx
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
REFRESH_TOKEN_EXPIRE_DAYS=7
UPLOAD_DIR=/home/REEMPLAZA_CON_TU_USUARIO/sgp/almacenamiento
MAX_FILE_SIZE_MB=10
BACKUP_DIR=/home/REEMPLAZA_CON_TU_USUARIO/sgp/backups
ENVIRONMENT=development

IMPORTANTE: Reemplaza REEMPLAZA_CON_TU_USUARIO con el nombre de usuario Linux actual.
Para saber cuál es, ejecuta: whoami

TAREA 3 — Instala las dependencias:
cd ~/sgp/backend && source venv/bin/activate && pip install -r requirements.txt

TAREA 4 — Crea la estructura base del backend:
~/sgp/backend/app/__init__.py (vacío)
~/sgp/backend/app/main.py — FastAPI con ruta GET / que retorna {status: ok, version: 1.0.0}
~/sgp/backend/app/config.py — lee todas las variables del .env
~/sgp/backend/app/database.py — conexión SQLAlchemy a PostgreSQL con get_db()
~/sgp/backend/app/models/__init__.py (vacío)
~/sgp/backend/app/schemas/__init__.py (vacío)
~/sgp/backend/app/routers/__init__.py (vacío)
~/sgp/backend/app/services/__init__.py (vacío)
~/sgp/backend/app/utils/__init__.py (vacío)

TAREA 5 — Inicia el servidor y verifica:
cd ~/sgp/backend && source venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

Confirma cuando el servidor esté corriendo en http://localhost:8000
```

> ✓ http://localhost:8000 muestra: {"status": "ok", "version": "1.0.0"}
> ✓ http://localhost:8000/docs muestra la interfaz de Swagger.
> ✓ No hay errores rojos en la terminal.

#### Prompt de corrección — Módulo 0

**Prompt para Claude Code:**

```text
Hubo un error en la configuración. El error exacto es:
[PEGA AQUÍ EL ERROR]

Analízalo y corrígelo. Soy nuevo en programación, explica cada paso.
Si es de permisos: usa sudo.
Si es un paquete incompatible: busca la versión compatible más reciente.
Verifica que la corrección funcionó mostrando la salida esperada.
```

## Módulo 1 — Base de Datos (36 tablas)

### 1.1 Prompt — Modelos SQLAlchemy parte 1 (Dominios 1-4)

**Prompt para Claude Code:**

```text
Módulo 1/15. La estructura base del backend funciona.
Crea los modelos SQLAlchemy para los Dominios 1 al 4.
Archivos en ~/sgp/backend/app/models/

REGLAS para todos los modelos:
- SQLAlchemy 2.0 con Mapped y mapped_column
- IDs: Integer, primary_key=True, autoincrement=True
- Timestamps: DateTime(timezone=True) default=func.now()
- Decimales monetarios: Numeric(12,2)
- Campos activo: Boolean, default=True

ARCHIVO models/parametros.py — tabla parametros_sistema:
id, tasa_ir Numeric, comision_gestor Numeric, vacancia_estimada Numeric,
fondo_reserva_mensual Numeric, gastos_admin_fijos Numeric, publicidad_dpto_vacio Numeric,
saldo_caja_inicial Numeric, saldo_caja_fecha_inicio Date,
inflacion_estimada_anual Numeric nullable, notif_whatsapp_niveles JSON,
notif_push_niveles JSON, vigente_desde Date unique, creado_en DateTime

ARCHIVO models/activos.py — tablas: edificios, propiedades, inquilinos,
contratos, addendas_contrato, servicios_propiedad.

edificios: id, nombre String(100) unique, direccion String(200), distrito String(60),
total_unidades Integer, administrador_edificio String(100) nullable,
telefono_administrador String(20) nullable, cuota_mantenimiento_mensual Numeric,
notas Text nullable, activo Boolean

propiedades: id, codigo_registro String(10) unique, edificio_id FK->edificios nullable,
nombre String(100), tipo_inmueble String(30), direccion String(200), distrito String(60),
piso Integer nullable, tipo String(20), metraje_m2 Numeric, anio_construccion Integer nullable,
legalizacion String(30) nullable, alquiler_base Numeric, reajuste_anual_pct Numeric default=0.00,
garantia_meses Integer, predial_mensual Numeric,
porcentaje_participacion_edificio Numeric nullable,
valor_mercado_actual Numeric nullable, fecha_valoracion Date nullable,
estado String(30), descripcion_corta String(150) nullable,
descripcion_larga Text nullable, activa Boolean, creada_en DateTime

inquilinos: id, nombre_completo String(150), dni String(15) unique,
telefono String(20), email String(100) nullable, activo Boolean, creado_en DateTime

contratos: id, propiedad_id FK->propiedades, inquilino_id FK->inquilinos,
fecha_inicio Date, fecha_vencimiento Date, alquiler_pactado Numeric,
garantia_meses Integer, garantia_monto Numeric, estado String(20),
observaciones Text nullable, creado_en DateTime

addendas_contrato: id, contrato_id FK->contratos, fecha_vigencia Date,
tipo_cambio String(30), valor_anterior String(200), valor_nuevo String(200),
motivo Text, documento_id Integer nullable, creado_en DateTime

servicios_propiedad: id, propiedad_id FK->propiedades, tipo_servicio String(30),
proveedor String(100), codigo_cliente String(50), numero_contrato String(50) nullable,
titular String(100), quien_paga String(20), monto_tope_inquilino Numeric nullable,
excedente_asume_propietario Boolean nullable, observaciones Text nullable

ARCHIVO models/transacciones.py — tablas: registros_pago, gastos, garantias,
deudas_municipales, pagos_credito.

registros_pago: id, contrato_id FK->contratos, propiedad_id FK->propiedades,
periodo_anio Integer, periodo_mes Integer, monto_esperado Numeric,
monto_cobrado Numeric nullable, fecha_cobro Date nullable,
estado_registro String(20) default='pendiente', pago_completo Boolean default=False,
metodo_pago String(30) nullable, razon_demora Text nullable,
categoria_financiera String(30) default='renta_alquiler',
fuente_patrimonio String(20) default='inmuebles',
fuente_externa_id String(100) nullable, fuente_externa_sistema String(50) nullable,
observaciones Text nullable, creado_en DateTime

gastos: id, propiedad_id FK->propiedades, periodo_anio Integer, periodo_mes Integer,
fecha_gasto Date nullable, ambito String(20), categoria String(40), concepto String(200),
monto Numeric, monto_proporcional Numeric nullable,
categoria_financiera String(40) nullable, fuente_patrimonio String(20) default='inmuebles',
fuente_externa_id String(100) nullable, creado_en DateTime

garantias: id, contrato_id FK->contratos, tipo String(20), monto Numeric,
fecha Date, observaciones Text nullable, activo Boolean

deudas_municipales: id, propiedad_id FK->propiedades, municipalidad String(100),
tipo String(20), periodo_desde Date, periodo_hasta Date,
monto_original Numeric, intereses_mora Numeric default=0, monto_total Numeric,
monto_pagado Numeric default=0, saldo_pendiente Numeric,
fraccionado Boolean default=False, cuota_mensual_fraccionamiento Numeric nullable,
estado String(30), observaciones Text nullable

pagos_credito: id, credito_id Integer, fecha_pago Date, periodo_anio Integer,
periodo_mes Integer, monto_total_pagado Numeric, tipo String(20),
saldo_antes Numeric, capital_aplicado Numeric, intereses_del_periodo Numeric,
saldo_despues Numeric, nueva_cuota_minima Numeric nullable,
nuevo_plazo_restante Integer nullable, observaciones Text nullable, creado_en DateTime

ARCHIVO models/creditos.py — tabla creditos_hipotecarios:
id, propiedad_id FK->propiedades,
credito_origen_id FK->creditos_hipotecarios nullable (autorreferencia),
oportunidad_financiamiento_id Integer nullable,
banco String(60), numero_prestamo String(50), monto_original Numeric,
saldo_pendiente Numeric, tasa_interes_anual Numeric, plazo_meses_original Integer,
cuota_minima Numeric, modalidad_prepago String(20), fecha_inicio Date,
estado String(20), creado_en DateTime

Al terminar, actualiza models/__init__.py para importar todos los modelos.
```

> ✓ Claude Code confirma que creó los 4 archivos de modelos.
> ✓ Reinicia uvicorn — no debe haber errores de importación.

### 1.2 Prompt — Modelos SQLAlchemy parte 2 (Dominios 5-12)

**Prompt para Claude Code:**

```text
Continuación Módulo 1. Crea los modelos para Dominios 5 al 12.

ARCHIVO models/legal.py:
litigios: id, propiedad_id FK->propiedades, inquilino_id FK->inquilinos,
contrato_id FK->contratos nullable, tipo_proceso String(30), fecha_apertura Date,
instancia String(150), monto_reclamado Numeric, monto_recuperado Numeric default=0,
estado String(30), abogado String(150) nullable, observaciones Text nullable,
activo Boolean, creado_en DateTime

acciones_litigio: id, litigio_id FK->litigios, accion Text, fecha_limite Date,
responsable String(20), prioridad String(10), completada Boolean default=False,
completada_en DateTime nullable, activo Boolean

ARCHIVO models/inversiones.py:
oportunidades: id, nombre_referencia String(150), direccion String(200),
distrito String(60), tipo String(20), area_m2 Numeric nullable,
piso Integer nullable, antiguedad_anios Integer nullable,
url_anuncio String(500) nullable, fuente String(30),
etapa String(30) default='avistada', razon_descarte String(200) nullable,
score Numeric nullable, score_calculado_en DateTime nullable,
fecha_avistada Date, fecha_decision Date nullable,
propiedad_id FK->propiedades nullable, notas Text nullable, creado_en DateTime

oportunidad_financiamiento: id, oportunidad_id FK->oportunidades,
nombre_escenario String(100), modalidad String(20),
precio_venta Numeric, precio_negociado Numeric,
cuota_inicial_pct Numeric nullable, cuota_inicial_monto Numeric nullable,
monto_financiado Numeric nullable, tasa_interes_anual Numeric nullable,
plazo_anios Integer nullable, cuota_mensual Numeric nullable,
total_pagado_banco Numeric nullable, total_intereses Numeric nullable,
gastos_cierre Numeric default=0, costo_total_propiedad Numeric nullable,
es_escenario_base Boolean default=False, creado_en DateTime

oportunidad_proyeccion_renta: id, oportunidad_id FK->oportunidades,
financiamiento_id FK->oportunidad_financiamiento,
alquiler_estimado Numeric, vacancia_estimada_pct Numeric default=0.083,
predial_estimado Numeric, mantenimiento_estimado Numeric,
ingreso_bruto_anual Numeric nullable, costos_fijos_anuales Numeric nullable,
beneficio_neto_anual Numeric nullable, roi_bruto Numeric nullable,
roi_neto Numeric nullable, payback_anios Numeric nullable, creado_en DateTime

oportunidad_comparativa_mercado: id, oportunidad_id FK->oportunidades,
precio_m2_propiedad Numeric nullable, precio_m2_zona_min Numeric,
precio_m2_zona_max Numeric, precio_m2_zona_promedio Numeric,
fuente_comparativa String(200), potencial_revalorizacion_pct Numeric,
valor_estimado_5_anios Numeric nullable, ganancia_potencial_venta Numeric nullable,
fecha_investigacion Date, notas_zona Text nullable

oportunidad_visitas: id, oportunidad_id FK->oportunidades, fecha_visita Date,
tipo String(20), contacto String(100) nullable, telefono_contacto String(20) nullable,
precio_en_visita Numeric, observaciones Text

ARCHIVO models/soporte.py:
usuarios: id, nombre String(100), email String(150) unique, rol String(20),
tipo_acceso String(10) default='humano', hashed_password String(200) nullable,
token_api String(200) nullable, permisos JSON nullable, activo Boolean

refresh_tokens: id, user_id FK->usuarios, token_hash String(64) unique,
expires_at DateTime, created_at DateTime, revoked Boolean default=False

proveedores_servicio: id, nombre String(150), tipo String(20),
telefono_principal String(20), telefono_alternativo String(20) nullable,
email String(100) nullable, direccion String(200) nullable,
horario String(100) nullable, precio_aproximado String(100) nullable,
calificacion Integer nullable, recomendado_por String(100) nullable,
notas Text nullable, activo Boolean, creado_en DateTime

categorias_proveedor: id, categoria String(60), especialidad String(100),
activa Boolean default=True, creada_por FK->usuarios

proveedor_especialidades: id, proveedor_id FK->proveedores_servicio,
categoria_id FK->categorias_proveedor

ARCHIVO models/documentos.py:
documentos: id, entidad_tipo String(40), entidad_id Integer,
tipo_documento String(50), nombre_archivo String(200),
ruta_almacenamiento String(500), formato String(10),
tamanio_kb Integer nullable, descripcion Text nullable,
fecha_documento Date nullable, fecha_vencimiento Date nullable,
es_documento_critico Boolean default=False, version Integer default=1,
origen String(20) default='manual', subido_por FK->usuarios,
activo Boolean, creado_en DateTime

reportes_generados: id, tipo_reporte String(40), parametros JSON,
generado_por FK->usuarios, generado_en DateTime,
documento_id FK->documentos nullable, vigente Boolean default=True

declaracion_anual_renta: id, anio_fiscal Integer unique,
total_alquileres_cobrados Numeric, deduccion_ficta_20pct Numeric,
renta_neta Numeric, ir_anual_calculado Numeric,
pagos_a_cuenta_realizados Numeric, diferencia Numeric,
estado String(20) default='borrador', fecha_presentacion Date nullable,
creado_en DateTime

ARCHIVO models/automatizacion.py:
recursos_contables_cola: id, origen String(20),
gmail_message_id String(200) unique nullable,
remitente String(200), asunto String(300) nullable, nombre_archivo String(200),
ruta_temporal String(500), formato String(10),
tipo_detectado String(40) nullable, propiedad_sugerida_id FK->propiedades nullable,
confianza_sugerencia Numeric nullable, registros_sugeridos JSON nullable,
estado String(20) default='pendiente', intentos_procesamiento Integer default=0,
ultimo_error Text nullable, proximo_reintento DateTime nullable,
requiere_intervencion Boolean default=False,
confirmado_por FK->usuarios nullable, confirmado_en DateTime nullable, creado_en DateTime

bot_tareas_pendientes: id, tipo_tarea String(40), descripcion Text,
datos_propuestos JSON, origen_id FK->recursos_contables_cola nullable,
prioridad String(10), estado String(20) default='pendiente',
confirmado_por FK->usuarios nullable, confirmado_en DateTime nullable, creado_en DateTime

gastos_recurrentes: id, propiedad_id FK->propiedades, categoria String(40),
concepto String(200), monto Numeric, dia_del_mes Integer, frecuencia String(20),
fecha_inicio Date, fecha_fin Date nullable,
confirmacion_automatica Boolean default=False, activo Boolean default=True,
ultimo_generado Date nullable

ARCHIVO models/comunicacion.py:
comunicaciones: id, contrato_id FK->contratos nullable,
litigio_id FK->litigios nullable, inquilino_id FK->inquilinos,
fecha Date, canal String(20), iniciado_por String(20), resumen Text,
compromiso_fecha Date nullable, compromiso_cumplido Boolean nullable,
activo Boolean, creado_por FK->usuarios, creado_en DateTime

inventario_inmueble: id, contrato_id FK->contratos, tipo String(10),
fecha Date, firmado_por_inquilino Boolean default=False,
observaciones_generales Text nullable, creado_en DateTime

inventario_items: id, inventario_id FK->inventario_inmueble, zona String(30),
elemento String(150), estado String(20), observacion Text nullable,
foto_id FK->documentos nullable, activo Boolean

recordatorios: id, titulo String(150), descripcion Text nullable,
fecha_recordatorio Date, hora_recordatorio Time nullable,
entidad_tipo String(30) nullable, entidad_id Integer nullable,
completado Boolean default=False, completado_en DateTime nullable,
creado_por FK->usuarios

ARCHIVO models/infraestructura.py:
notificaciones_enviadas: id, tipo_alerta String(20), canal String(20),
destinatario_id FK->usuarios, mensaje Text, entidad_tipo String(40) nullable,
entidad_id Integer nullable, enviada Boolean default=False,
enviada_en DateTime nullable, error Text nullable

auditoria: id BigInteger PK, tabla String(60), registro_id Integer,
operacion String(10), campo_modificado String(60) nullable,
valor_anterior Text nullable, valor_nuevo Text nullable,
modificado_por FK->usuarios, modificado_en DateTime with timezone, ip_origen String(45)
ESTA TABLA NO TIENE campo activo — es inmutable.

Actualiza models/__init__.py para importar todos los modelos.
Verifica que no hay errores de importación circular.
```

> ✓ Reinicia uvicorn — debe iniciar sin errores de importación.
> ✓ Claude Code confirma que creó los 8 archivos de modelos restantes.

### 1.3 Prompt — Migraciones, tablas y datos iniciales

**Prompt para Claude Code:**

```text
Continuación Módulo 1. Todos los modelos están creados.

PASO 1 — Configura Alembic:
cd ~/sgp/backend && source venv/bin/activate && alembic init alembic

Edita alembic/env.py para usar la Base de app.database,
importar todos los modelos de app.models,
y usar DATABASE_URL del config para la conexión.

PASO 2 — Crea y ejecuta la migración inicial:
alembic revision --autogenerate -m 'initial_schema'
alembic upgrade head

PASO 3 — Crea scripts/seed_data.py con los datos iniciales:

a) Usuario admin:
   nombre='Administrador', email='admin@sgp.local', rol='admin',
   tipo_acceso='humano', password='admin123' (hasheada con bcrypt)

b) Parámetros del sistema:
   tasa_ir=0.05, comision_gestor=0.05, vacancia_estimada=0.083,
   fondo_reserva_mensual=150, gastos_admin_fijos=250, publicidad_dpto_vacio=150,
   saldo_caja_inicial=0, saldo_caja_fecha_inicio=hoy,
   notif_whatsapp_niveles=['critica','alta'],
   notif_push_niveles=['critica','alta','media'],
   vigente_desde=hoy

c) Catálogo base de categorias_proveedor (creada_por = id del admin):
   Electricidad: Instalaciones eléctricas, Cambio de focos/luminarias,
     Reparación de electrodomésticos, Instalación de equipos eléctricos
   Gasfitería y agua: Tuberías y desagüe, Inodoros y grifería,
     Calentadores de agua, Instalación de gas
   Carpintería: Muebles de melamina, Muebles de madera,
     Muebles con tapizado/cuero, Puertas y ventanas, Reparación de muebles
   Revestimientos: Mayólicas y cerámicos, Pisos laminados/parqué, Porcelanato
   Pintura: Pintura interior, Pintura exterior, Saneamiento de paredes, Empaste y resane
   Cerrajería: Cambio de chapas, Duplicado de llaves,
     Apertura de emergencia, Cerraduras de seguridad
   Limpieza: Limpieza profunda, Alfombras y tapizones, Vidrios en altura, Desinfección
   Infraestructura: Ascensores, Bombas de agua, Portones automáticos,
     Intercomunicadores/videoporteros
   Otros: Aire acondicionado, Impermeabilización, Fumigación, Mudanzas

PASO 4 — Ejecuta el seed:
python scripts/seed_data.py

PASO 5 — Crea el trigger de auditoría.
Archivo: scripts/create_audit_trigger.sql
Función PL/pgSQL que inserta en auditoria en INSERT/UPDATE/DELETE de estas tablas:
registros_pago, gastos, contratos, garantias, pagos_credito,
creditos_hipotecarios, deudas_municipales.
Para UPDATE registra campo por campo comparando OLD vs NEW.
El user_id lo lee de la variable de sesión: current_setting('sgp.current_user_id', true)
La IP lo lee de: current_setting('sgp.current_ip', true)

Ejecuta el SQL:
psql -h localhost -U sgp_user -d sgp_db -f scripts/create_audit_trigger.sql

Verifica las 36 tablas:
psql -h localhost -U sgp_user -d sgp_db -c '\dt' | wc -l
```

> ✓ El conteo de tablas debe ser 36 (más algunas de Alembic).
> ✓ El seed termina con: '✓ Datos iniciales insertados correctamente'
> ✓ Verificar: psql -U sgp_user -d sgp_db -c 'SELECT email,rol FROM usuarios;'
> ✓ Debe mostrar: admin@sgp.local | admin

## Módulo 2 — Backend: Auth, Utilidades y Funciones Financieras

**Prompt para Claude Code:**

```text
Módulo 2/15. Las 36 tablas están creadas y el seed corrió correctamente.

Implementa el sistema completo de autenticación y las funciones financieras base.

PARTE A — Autenticación JWT (app/utils/security.py y app/routers/auth.py):

app/utils/security.py:
  hash_password(password) → str — bcrypt cost factor 12
  verify_password(plain, hashed) → bool
  create_access_token(data, expires_delta) → str — JWT con payload: sub, rol, tipo_acceso, exp
  create_refresh_token() → str — UUID4
  decode_token(token) → dict — lanza HTTPException 401 si inválido o expirado
  get_current_user(token, db) → Usuario — extrae user_id del token, busca en BD
  require_role(*roles) → función que verifica el rol del usuario, lanza 403 si no cumple

app/schemas/auth.py:
  LoginRequest: email str, password str
  TokenResponse: access_token, refresh_token, token_type='bearer', expires_in int
  RefreshRequest: refresh_token str
  UserResponse: id, nombre, email, rol, tipo_acceso, activo

app/routers/auth.py:
  POST /auth/login:
    Busca usuario por email, verifica password.
    Si ok: crea access_token (60 min) y refresh_token.
    Guarda hash SHA-256 del refresh_token en tabla refresh_tokens.
    Rate limiting: 5 intentos por IP en 15 min. Espera 1 segundo antes de responder si falla.
    Retorna TokenResponse.
  POST /auth/refresh:
    Verifica refresh_token en BD (no revocado, no expirado).
    Genera nuevo access_token. Retorna TokenResponse.
  POST /auth/logout:
    Requiere auth. Marca el refresh_token como revocado=True.

app/utils/audit_middleware.py:
  Middleware FastAPI que antes de cada request autenticado ejecuta:
  SET sgp.current_user_id = {user_id}
  SET sgp.current_ip = {ip del request}
  (Esto alimenta el trigger de auditoría de PostgreSQL)

PARTE B — Utilidades financieras (app/utils/calculos.py):

  calcular_cuota_hipotecaria(monto, tea, plazo_meses) → Decimal:
    TEM = (1+TEA)^(1/12) - 1
    C = monto * (TEM*(1+TEM)^n) / ((1+TEM)^n - 1)

  calcular_desglose_pago(saldo_actual, tea, monto_pagado) → dict:
    intereses = saldo_actual * TEM
    capital = monto_pagado - intereses
    nuevo_saldo = saldo_actual - capital
    Retorna: {intereses, capital, nuevo_saldo}

  calcular_nuevo_plazo(saldo, cuota_minima, tea) → int:
    n = ceil(log(cuota/(cuota - saldo*TEM)) / log(1+TEM))

  calcular_nueva_cuota(saldo, plazo_restante, tea) → Decimal

  calcular_meses_mora(registros_pago_lista) → int:
    Ordena por periodo DESC. Cuenta consecutivos donde pago_completo=False.
    Para en el primer pago_completo=True.

  calcular_exposicion_neta(deuda_acumulada, garantia_disponible) → Decimal:
    max(0, deuda_acumulada - garantia_disponible)

  calcular_score_oportunidad(roi_neto, revalorizacion, descuento_mercado,
                              payback_anios, cuota_mensual, flujo_libre) → Decimal:
    Pondera: ROI 30%, revalorizacion 25%, precio_mercado 20%, payback 15%, asequibilidad 10%.
    Normaliza cada componente al rango 0-1. Resultado final: 1.0 a 10.0.

  generate_codigo_registro(db) → str:
    Lee el último codigo_registro de propiedades.
    Genera el siguiente en formato A00001...A99999 con SELECT FOR UPDATE.

Agrega tests en if __name__ == '__main__' al final de calculos.py:
  - cuota_hipotecaria(100000, 0.08, 120) debe ser ≈ S/1213.28
  - calcular_meses_mora([False, False, True, False]) debe ser 2

Registra el router de auth en app/main.py.
Registra el audit_middleware en app/main.py.
```

> ✓ POST /auth/login con {email:'admin@sgp.local',password:'admin123'} retorna access_token.
> ✓ python app/utils/calculos.py muestra los tests pasando con valores correctos.
> ✓ Con token inválido, los endpoints devuelven 401.

## Módulos 3-6 — Backend completo

### Prompt — Módulo 3: Propiedades, Contratos e Inquilinos

**Prompt para Claude Code:**

```text
Módulo 3/15. Auth y funciones financieras funcionan.

Implementa CRUD completo para Edificios, Propiedades, Inquilinos y Contratos.
Patrón: schemas/{entidad}.py → services/{entidad}_service.py → routers/{entidad}.py

EDIFICIOS — GET/POST/PUT/DELETE /edificios y /edificios/{id}
  DELETE valida: sin propiedades activas vinculadas.

PROPIEDADES — endpoints según Doc3 sección 1.2:
  GET /propiedades — lista con filtros (distrito, estado, edificio_id)
  GET /propiedades/{id} — detalle con contrato_activo, credito_activo, kpis_mes
  GET /propiedades/{id}/historial — historial mensual por año
  GET /propiedades/{id}/kpis — mora, deuda, exposicion_neta, patrimonio_neto
  GET /propiedades/{id}/expediente — documentos agrupados por categoría
  POST /propiedades — auto-genera codigo_registro con generate_codigo_registro()
  PUT /propiedades/{id} — no permite editar codigo_registro
  DELETE /propiedades/{id} — valida sin contratos vigentes ni créditos activos

INQUILINOS — GET/POST/PUT /inquilinos y /inquilinos/{id}
  POST valida: DNI único, 8 dígitos numéricos para Perú.
  GET /{id} incluye historial de contratos y litigios activos.

CONTRATOS — endpoints según Doc3 sección 1.3:
  POST /contratos — lógica completa al crear:
    1. Valida solapamiento de fechas para la propiedad
    2. Calcula garantia_monto = alquiler_pactado * garantia_meses
    3. Guarda el contrato
    4. Cambia estado de la propiedad a 'alquilado'
    5. Genera registros_pago pendientes para cada mes hasta fecha_vencimiento
  PUT /contratos/{id}/rescindir — cancela registros futuros pendientes
  PUT /contratos/{id}/renovar — cierra actual, crea nuevo
  POST /contratos/{id}/salida — liquidación completa (inventario + garantía + estado propiedad)
  GET /contratos/{id}/liquidacion — calcula sin guardar

Registra todos los routers en app/main.py.
```

> ✓ En Swagger aparecen los grupos: Edificios, Propiedades, Inquilinos, Contratos.
> ✓ POST /propiedades retorna codigo_registro='A00001' en la primera propiedad.

### Prompt — Módulo 4: Finanzas

**Prompt para Claude Code:**

```text
Módulo 4/15. Propiedades y contratos funcionan.

Implementa todos los endpoints financieros.

PAGOS — POST /pagos con lógica completa:
  1. Validar contrato Vigente o Vencido
  2. Si monto=0 sin flag confirmado_sin_pago: retornar 400
  3. Calcular suma de pagos del período. Si suma+nuevo >= esperado: pago_completo=True
  4. Si monto > esperado_restante: aceptar, registrar exceso en observaciones
  5. Guardar registro_pago
  6. Recalcular mora con calcular_meses_mora()
  7. Si mora cambió de umbral: crear entrada en notificaciones_enviadas
  8. Si pago_completo=True y primer pago completo del mes:
     crear gasto con categoria='ir_primera_categoria',
     monto = suma_mes * tasa_ir_vigente
  También: PUT /pagos/{id} (solo admin, auditoría)
  GET /pagos/mora-cartera — estado de mora de todas las propiedades

GASTOS — POST /gastos con lógica:
  Si ambito='edificio': calcular monto_proporcional = monto * porcentaje_participacion_edificio
  Categorías hipoteca_* e ir_primera_categoria: solo el sistema puede crearlas (verificar rol)
  También: GET, PUT (admin), DELETE (admin, soft), GET /gastos/resumen-mes

GARANTÍAS — GET /garantias/{contrato_id}, POST /garantias
  POST valida que saldo no quede negativo.

CRÉDITOS — endpoints según Doc3 sección 1.6:
  POST /creditos — auto-calcula cuota_minima. Valida un solo crédito activo por propiedad.
  POST /creditos/{id}/pagos — lógica completa:
    1. Calcular desglose con calcular_desglose_pago()
    2. Según tipo y modalidad: recalcular plazo o cuota
    3. Guardar en pagos_credito
    4. Actualizar saldo_pendiente en creditos_hipotecarios
    5. Crear gastos: hipoteca_capital e hipoteca_intereses
    6. Si pago_total: cambiar estado crédito a 'cancelado'
  POST /creditos/{id}/refinanciar

FINANZAS CONSOLIDADAS:
  GET /finanzas/flujo-caja — implementa lógica de saldo encadenado mes a mes.
    saldo_inicial del primer mes: leer saldo_caja_inicial de parametros_sistema.
  GET /finanzas/plan-vs-real — varianzas con marca en >20%
  GET /finanzas/cartera-kpis — KPIs consolidados
  GET /finanzas/proyeccion — motor de 36 meses del Doc2 sección 6.4
  GET /declaracion-anual/{anio} — cálculo del Doc2 sección 6.6

GASTOS RECURRENTES — CRUD completo /gastos-recurrentes

DEUDAS MUNICIPALES — CRUD completo /deudas-municipales

Registra todos los routers en app/main.py.
```

> ✓ En Swagger aparecen: Pagos, Gastos, Garantías, Créditos, Finanzas.
> ✓ GET /finanzas/cartera-kpis retorna un JSON válido (con ceros si no hay datos).

### Prompt — Módulo 5: Inversiones, Documentos, Comunicaciones y APIs restantes

**Prompt para Claude Code:**

```text
Módulo 5/15. El backend financiero funciona.

Implementa todos los módulos restantes del backend.

INVERSIONES /oportunidades — endpoints del Doc3 sección 1.8:
  POST /{id}/comprar — al confirmar compra: crea propiedad + crédito si hipotecario +
    gastos_recurrentes para predial. Vincula oportunidad.propiedad_id.
  POST /{id}/financiamiento — auto-calcula cuota, intereses y costo_total.
  POST /{id}/proyeccion-renta — auto-calcula ROI, yield, payback.
  POST /{id}/mercado — auto-calcula precio_m2 y valores estimados.
  POST /{id}/calcular-score — usa calcular_score_oportunidad() con flujo libre actual.
  GET /oportunidades/comparar?ids=1,2,3 — retorna métricas comparativas.
  GET /{id}/impacto-cartera — flujo libre actual vs. si se compra.

COMUNICACIONES — GET/POST /comunicaciones, PUT /{id}/cumplimiento
  POST valida: contrato_id o litigio_id debe estar presente (al menos uno).

INVENTARIOS — /inventarios
  POST /inventarios/{id}/salida — auto-genera ítems del inventario de entrada.
  PUT /{inv_id}/items/{item_id} — actualizar estado de ítem.

LITIGIOS — CRUD + acciones /litigios y /litigios/{id}/acciones

DOCUMENTOS — /documentos según Doc3 sección 1.7:
  POST /upload — valida formato por magic bytes, guarda en UPLOAD_DIR/{entidad}/{id}/
  GET /{id}/download — sirve el archivo con autenticación (no exponer ruta directa)

PROVEEDORES — /proveedores, /categorias-proveedor
  POST /categorias-proveedor permite agregar nueva especialidad.

RECORDATORIOS — GET/POST /recordatorios, PUT /{id}/completar

EXPORTACIÓN — /export/* solo rol admin. Formatos: json y csv.
  GET /schema.json — público, sin auth.

SISTEMA — /sistema/alertas, /sistema/parametros, /sistema/usuarios, /auditoria
  GET /sistema/alertas — implementa las 15 condiciones del Doc2 sección 5.1.
  POST /sistema/backup — ejecuta pg_dump y retorna nombre del archivo creado.

Registra todos los routers en app/main.py.
```

> ✓ GET /sistema/alertas retorna una lista JSON (vacía si no hay alertas).
> ✓ En Swagger aparecen todos los grupos de endpoints.

### Prompt — Módulo 6: Automatización, Bot y Reportes PDF

**Prompt para Claude Code:**

```text
Módulo 6/15. Todos los endpoints del negocio funcionan.

Implementa el bot de captura contable, el scheduler y los reportes PDF.

BOT DE CAPTURA — services/bot_service.py + routers/contabilidad.py:
  Función procesar_documento(cola_id, db):
    1. Lee el archivo de ruta_temporal con pdfplumber (PDF) u openpyxl (Excel)
    2. Si PDF: busca código de cliente en texto, cruza con servicios_propiedad
    3. Si Excel BCP (columnas: Fecha, Descripción, Cargo, Abono, Saldo):
       Para cada fila con Abono > 0: busca registros_pago pendientes con monto ≈ Abono (±1%)
    4. Calcula confianza_sugerencia según tabla del Doc3 sección 2.3
    5. Guarda tipo_detectado, propiedad_sugerida_id, confianza, registros_sugeridos en la cola
    6. Si error: incrementa intentos, guarda error, programa reintento en 30 min
    7. Si intentos=3: requiere_intervencion=True

  Endpoints /contabilidad/* según Doc3 sección 1.10.
  Configuración del bot en ~/sgp/backend/bot_config.json

SCHEDULER — services/scheduler.py con APScheduler:
  Tarea 1 escanear_gmail() — cada 60 min:
    Por ahora: log 'Escáner Gmail ejecutado. Integración real pendiente.'
  Tarea 2 generar_gastos_recurrentes() — día 1 de cada mes 6:00 AM:
    Para cada gastos_recurrentes activo no generado este mes:
    Si confirmacion_automatica=True: crea gasto directamente.
    Si False: crea tarea en bot_tareas_pendientes.
    Actualiza ultimo_generado.
  Tarea 3 evaluar_alertas_y_notificar() — cada 30 min:
    Calcula alertas. Para alertas nuevas entre 7AM-10PM:
    Crea registros en notificaciones_enviadas (enviada=False por ahora).
  Tarea 4 backup_base_datos() — 2:00 AM diario:
    Ejecuta pg_dump → comprime con gzip → registra en log.
    Elimina backups de más de 30 días.
  Inicia el scheduler en el evento startup de FastAPI.

REPORTES PDF — services/reportes_service.py + routers/reportes.py:
  POST /reportes/generar — genera en background con BackgroundTasks.
  Implementa con WeasyPrint y plantillas HTML:
    resumen_mensual: flujo de caja + alertas + estado de propiedades
    estado_cuenta_inquilino: historial de pagos + comunicaciones
    declaracion_anual: datos de declaracion_anual_renta
    Otros tipos: PDF placeholder 'En construcción — próximamente'
  Guarda PDF en UPLOAD_DIR/reportes/ y crea registro en reportes_generados.
  GET /reportes/{id}/status — generando/listo/error
  GET /reportes/{id}/download — descarga el PDF con autenticación

Instala: pip install apscheduler
```

> ✓ El servidor inicia y muestra en logs: 'Scheduler iniciado. 4 tareas programadas.'
> ✓ POST /contabilidad/subir con un PDF retorna el item en la cola con estado='pendiente'.
> ✓ POST /reportes/generar retorna un reporte_id.

## Módulos 7-13 — Frontend completo

### Prompt — Módulo 7: React PWA y estructura

**Prompt para Claude Code:**

```text
Módulo 7/15. El backend completo está funcionando en localhost:8000.

Crea la aplicación React PWA.

PASO 1 — Inicializar:
cd ~/sgp/frontend
npx create-react-app . --template cra-template-pwa
npm install react-router-dom axios recharts lucide-react @tanstack/react-query
Agrega en package.json: "proxy": "http://localhost:8000"

PASO 2 — Estructura de carpetas en src/:
api/, components/common/, components/layout/, pages/dashboard/,
pages/propiedades/, pages/contratos/, pages/finanzas/, pages/inversiones/,
pages/contabilidad/, pages/sistema/, hooks/, context/, utils/

PASO 3 — src/utils/formatters.js:
  formatMoneda(monto) → 'S/ 1,234.56'
  formatFecha(fecha) → '15/05/2026' (DD/MM/YYYY)
  formatPorcentaje(decimal) → '5.0%'
  formatMesesMora(n) → 'Al día' / '1 mes mora' / '2 meses mora' / '3+ meses mora'
  colorMora(n) → 'green'/'yellow'/'orange'/'red'

PASO 4 — src/api/client.js:
  Instancia axios con baseURL='/'.
  Interceptor request: agrega Authorization: Bearer {token}.
  Interceptor response: si 401, intenta refresh y reintenta. Si falla: redirige a /login.

PASO 5 — src/context/AuthContext.jsx:
  Estado: user, token, isAuthenticated, isLoading.
  login(email, password), logout(), refreshToken().
  Token en memoria (no localStorage). Al cargar: intenta refresh automático.

PASO 6 — Layout: Sidebar.jsx con 7 ítems y badge de alertas críticas.
  Header.jsx con nombre/rol del usuario y botón logout.

PASO 7 — src/App.jsx con rutas protegidas:
  /login, /, /propiedades, /contratos, /finanzas,
  /inversiones, /contabilidad, /sistema (solo admin)
  Redirige a /login si no está autenticado.

PASO 8 — Componentes comunes: Button, Input, Modal, Badge, Table, Card, Alert, LoadingSkeleton

PASO 9 — LoginPage.jsx: formulario centrado con email, password, manejo de errores.

PASO 10 — Páginas placeholder para todas las rutas (muestra nombre + 'En construcción').

Inicia: cd ~/sgp/frontend && npm start
```

> ✓ http://localhost:3000 muestra la pantalla de login.
> ✓ Con admin@sgp.local / admin123 entras al dashboard placeholder.
> ✓ El menú lateral muestra los 7 ítems y la navegación funciona.

### Prompt — Módulo 8: Dashboard

**Prompt para Claude Code:**

```text
Módulo 8/15. Login y navegación funcionan.

Implementa el Dashboard completo (src/pages/dashboard/DashboardPage.jsx).
Usa react-query para todas las llamadas. Muestra skeletons de carga.

7 ZONAS según Doc3 sección 4.1:

ZONA 1 — 4 KPIs en fila (GET /finanzas/cartera-kpis):
  Ingreso bruto mes | Beneficio neto mes | Ocupación X/Y propiedades | Deuda total
  Cada card: label, valor grande, subtexto, ícono de lucide-react.
  Deuda en rojo si > 0.

ZONA 2 — Alertas activas (GET /sistema/alertas):
  Ordenadas por nivel. Cada alerta: ícono coloreado, descripción, entidad, días,
  botón 'Ver' que navega. Sin alertas: banner verde 'Todo en orden ✓'.
  Botón silenciar por 7 días en cada alerta.

ZONA 3 — Recordatorios de hoy (GET /recordatorios?solo_hoy=true):
  Lista con botón 'Hecho' en cada ítem.

ZONA 4 — Semáforo de propiedades (GET /propiedades):
  Fila por propiedad: punto de color + nombre + inquilino + mora.
  Verde/Amarillo/Rojo/Gris según mora. Click navega a /propiedades/{id}.

ZONA 5 — Próximas acciones (combina contratos + litigios + créditos + recordatorios):
  5 ítems más urgentes. Ícono de tipo, descripción, fecha, días restantes.

ZONA 6 — Gráfico de flujo de caja (recharts BarChart):
  GET /finanzas/flujo-caja para últimos 6 meses + proyección 6 meses.
  Barras: ingresos (verde) y egresos (rojo). Línea de beneficio neto (azul).
  Opacidad: pasados 100%, actual rayado, futuros 40%.

ZONA 7 — Bandeja del bot (GET /contabilidad/cola?estado=pendiente, solo count):
  Si count > 0: banner amarillo con botón 'Revisar' → /contabilidad.

LAYOUT: Desktop (≥1024px) en grid. Móvil: columna.
refetchInterval: 5 minutos. staleTime: 1 minuto.
```

> ✓ El dashboard carga y muestra las 7 zonas.
> ✓ Los KPIs muestran S/ 0.00 si no hay datos (es correcto en esta etapa).

### Prompt — Módulo 9: Propiedades

**Prompt para Claude Code:**

```text
Módulo 9/15. El dashboard funciona.

Implementa la sección de Propiedades completa.

LISTA /propiedades — PropiedadesPage.jsx:
  Filtros rápidos: Todas | Alquiladas | Vacías | Con mora | Con litigio.
  Búsqueda por nombre o distrito.
  Tabla: código, nombre, distrito, alquiler (S/), estado (badge coloreado),
  inquilino, mora (badge), acciones (ver).
  Botón 'Nueva propiedad' — admin y gestor.

FICHA PropiedadDetalle.jsx — 5 pestañas:

  Resumen: datos del inmueble + inquilino actual (con mora en badge y
  días hasta vencimiento en color) + 4 KPIs del mes +
  widget de crédito si tiene hipoteca activa.

  Historial: selector de año, tabla mensual (mes/cobrado/gastos/beneficio/margen/estado),
  totales al pie, botón exportar CSV.

  Crédito (solo si tiene crédito activo):
  Panel: banco, monto original, saldo pendiente (grande), cuota mínima, meses restantes.
  Widget de ahorro en meses y S/ generado por prepagos.
  Botón 'Registrar pago' → modal con campo monto (prellenado con cuota),
  preview en tiempo real del desglose capital/intereses/nuevo saldo.
  Tabla de historial de pagos.

  Expediente: acordeón por categorías del Doc2.
  Documentos con nombre, fecha, versión, botón descargar, alerta si vence.
  Críticos faltantes en rojo. Botón 'Subir documento' por categoría.

  Servicios: tabla de servicios + botón 'Agregar servicio'.

FORMULARIO PropiedadForm.jsx (crear/editar):
  Secciones: Identificación, Ubicación, Características, Financiero, Estado.
  Validaciones en tiempo real. Al crear: muestra el código generado.
```

> ✓ La lista carga propiedades del backend.
> ✓ Las 5 pestañas de la ficha son navegables.
> ✓ El formulario de nueva propiedad funciona.

### Prompt — Módulo 10: Contratos y Pagos

**Prompt para Claude Code:**

```text
Módulo 10/15. Propiedades funciona.

Implementa la sección de Contratos completa.

LISTA ContratosPage.jsx:
  Filtros: Todos | Vigentes | Por vencer ≤90 días | Vencidos | Históricos.
  Tabla: propiedad, inquilino, fechas, alquiler, estado (badge), mora, días restantes.

FICHA ContratoDetalle.jsx — 4 pestañas:

  Contrato: datos completos, días para vencer (coloreado por urgencia),
  botones 'Renovar' y 'Registrar salida' si está vencido,
  resumen de garantía (recibida / aplicada / saldo).

  Pagos: tabla de todos los meses del contrato.
  Columnas: mes, esperado, cobrado, fecha, método, estado (badge).
  Mes actual resaltado con borde azul. Botón 'Registrar pago' → modal.
  Modal: monto (default: saldo pendiente), fecha (hoy), método, razón demora.
  Si monto=0: checkbox de confirmación explícita obligatorio.

  Comunicaciones: timeline vertical por fecha DESC.
  Ítem: fecha, canal (ícono), iniciado por, resumen, compromiso (si tiene) y si cumplió.
  Botón 'Registrar comunicación' → modal.

  Inventario: si no hay entrada → botón crear. Si hay → tabla por zona.
  Si hay salida → muestra entrada vs. salida lado a lado. Ítems empeorados en amarillo.

WIZARD NuevoContratoWizard.jsx — 4 pasos con barra de progreso:
  Paso 1: seleccionar propiedad vacía.
  Paso 2: buscar/crear inquilino. Advertencia si tiene litigio activo.
  Paso 3: términos (fechas, alquiler, garantía). Preview en tiempo real.
  Paso 4: confirmación + toggle de garantía recibida hoy.
```

> ✓ El wizard de nuevo contrato completa los 4 pasos.
> ✓ La ficha del contrato muestra las 4 pestañas con datos.

### Prompt — Módulo 11: Finanzas, Inversiones y Sistema

**Prompt para Claude Code:**

```text
Módulo 11/15. Contratos y pagos funcionan.

Implementa las secciones de Finanzas, Inversiones, Recursos Contables y Sistema.

═══ FINANZAS FinanzasPage.jsx — 5 pestañas ═══

  Flujo de caja: selector de período.
  Tabla con secciones colapsables: INGRESOS / EGRESOS / RESULTADO / SALDO.
  Hipoteca capital en color especial (es patrimonio, no pérdida).
  Vista anual: 12 columnas. Botones: registrar pago, agregar gasto.

  Gastos: filtros, tabla, totales por categoría.
  Modal de nuevo gasto — si ambito=edificio: muestra % participación y proporcional.

  Créditos: lista de créditos activos. Click expande historial + proyección 12 meses.

  Plan vs Real: tabla de varianzas. Amarillo >20%, rojo >50%. Subtabla por propiedad.

  Declaración anual: selector de año, tabla de cálculo del IR, resultado destacado.
  Botón 'Generar PDF para contador'. Selector de estado (borrador/presentada...).

═══ INVERSIONES InversionesPage.jsx ═══

  Embudo kanban: 5 columnas. Tarjetas con nombre, precio, score (badge 1-10).
  Botón 'Nueva oportunidad'. Selección múltiple + botón 'Comparar'.
  Comparador: side-by-side con métricas del Doc3 sección 4.5.

  OportunidadDetalle.jsx — 4 pestañas:
    Inmueble: datos + steps de etapa + botones avanzar/descartar.
    Simulador: cards de escenarios, cuota auto-calculada en tiempo real.
      Widget de impacto en cartera.
    Mercado: gráfico de barras precio/m² vs zona.
    Seguimiento: timeline de visitas + botón registrar.

═══ RECURSOS CONTABLES ContabilidadPage.jsx ═══

  Bandeja: lista de pendientes. Badge de confianza (verde/amarillo/rojo).
  Modal 'Ver': PDF en iframe a la izquierda + acciones editables a la derecha.
  Drag & drop para subir archivos manualmente.
  Documentos procesados: historial con filtros.
  Configuración: chips editables para remitentes y keywords.

═══ SISTEMA SistemaPage.jsx — 7 sub-vistas ═══

  Parámetros: formulario editable + botón 'Guardar nueva versión' + historial.
  Usuarios: tabla + nuevo usuario + toggle activo/inactivo.
  Notificaciones: configuración de canales + historial de las últimas 50.
  Backups: último backup + botón 'Ejecutar ahora' + historial de 30 días.
  Litigios: lista + detalle con acciones pendientes + nuevo litigio.
  Proveedores: cards con calificación en estrellas. Botón 'Llamar' en móvil.
    Especialidades con dropdown agrupado + opción '+ Agregar nueva'.
  Edificios: tabla + CRUD completo.
  Auditoría: tabla de solo lectura con filtros.
```

> ✓ Todas las secciones cargan sin errores.
> ✓ El kanban de inversiones muestra las 5 columnas.
> ✓ La sección Sistema solo es visible para el rol admin.

## Módulos 14-15 — Pruebas y Despliegue

### Prompt — Módulo 14: Pruebas de integración

**Prompt para Claude Code:**

```text
Módulo 14/15. Todas las pantallas están implementadas.

Ejecuta las siguientes pruebas de integración completas. Corrige cualquier error.

PRUEBA 1 — Flujo completo de una propiedad (haz cada paso y confirma el resultado):
  1. Crea edificio 'Edificio Test', 10 unidades, cuota S/300, distrito 'Miraflores'.
  2. Crea propiedad 'Dept 101' vinculada al edificio, 2 dorm., 50 m², S/1500 alquiler.
  3. Crea inquilino 'Juan Pérez', DNI: 12345678, tel: 999000111.
  4. Crea contrato para Dept 101 con Juan Pérez, alquiler S/1500, 2 meses garantía.
  5. Verifica que el estado de Dept 101 cambió a 'alquilado'.
  6. Registra pago de alquiler del mes actual, S/1500.
  7. Verifica en GET /finanzas/flujo-caja que aparece el ingreso de S/1500.
  8. Registra gasto de mantenimiento S/150 para Dept 101.
  9. Verifica el beneficio neto en GET /propiedades/{id}/kpis.
  10. Registra salida del inquilino. Verifica que propiedad volvió a 'vacio'.

PRUEBA 2 — Crédito hipotecario con prepago:
  1. Crea crédito para Dept 101: banco BCP, S/100000, TEA 8%, 120 meses.
  2. Verifica que la cuota calculada es ≈ S/1213.
  3. Registra pago normal de S/1213.
  4. Verifica el desglose en el historial de pagos.
  5. Registra prepago de S/6213 (cuota + S/5000 extra), modalidad reducir_plazo.
  6. Verifica que el plazo restante disminuyó más de lo normal.

PRUEBA 3 — Recursos contables:
  1. Sube cualquier archivo PDF a la cola desde la interfaz.
  2. Verifica que aparece en la bandeja con estado='pendiente'.
  3. Haz clic en 'Descartar'. Verifica que desaparece de la cola pendiente.

PRUEBA 4 — Inversiones:
  1. Crea oportunidad 'Flat Lince' en etapa avistada.
  2. Avanza a 'en análisis', completa área y tipo.
  3. Agrega escenario hipotecario: S/200000 precio, 20% inicial, TEA 7%, 20 años.
  4. Verifica que la cuota se calculó automáticamente.
  5. Agrega proyección de renta: S/1800 alquiler estimado.
  6. Calcula el score. Verifica que aparece en la tarjeta del kanban.

PRUEBA 5 — Alertas:
  1. Registra pago de S/0 para el mes actual de alguna propiedad (confirma sin pago).
  2. Verifica que GET /sistema/alertas incluye una alerta de mora.
  3. El dashboard debe mostrar esa alerta.

Si alguna prueba falla, muestra el error y corrígelo antes de continuar.
Al final: genera un resumen de las 5 pruebas con sus resultados.
```

> ✓ Las 5 pruebas completan sin errores.
> ✓ El dashboard muestra datos reales después de las pruebas.
> ✓ Claude Code genera el resumen con estado: PASÓ / FALLÓ por cada prueba.

### Prompt — Módulo 15: Despliegue en producción

**Prompt para Claude Code:**

```text
Módulo 15/15. El sistema funciona completamente en desarrollo.

Configura el despliegue para producción.

PASO 1 — Build del frontend:
cd ~/sgp/frontend && npm run build

PASO 2 — Instalar y configurar Nginx:
sudo apt install -y nginx
Crea /etc/nginx/sites-available/sgp con:
  - Puerto 80: redirige todo a HTTPS (301)
  - Puerto 443 con SSL (placeholder hasta configurar certbot):
    * Sirve ~/sgp/frontend/build/ para rutas que no empiecen con /api/ o /auth/
    * Proxy /api/ → http://127.0.0.1:8000/
    * Proxy /auth/ → http://127.0.0.1:8000/auth/
    * Header X-Real-IP para que FastAPI vea la IP del cliente
    * Gzip activado para js, css, json, html
sudo ln -s /etc/nginx/sites-available/sgp /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx

PASO 3 — Configurar el backend como servicio systemd:
Crea /etc/systemd/system/sgp-backend.service.
Reemplaza TU_USUARIO con el resultado de: whoami
  [Unit]
  Description=SGP Backend
  After=network.target postgresql.service
  [Service]
  User=TU_USUARIO
  WorkingDirectory=/home/TU_USUARIO/sgp/backend
  EnvironmentFile=/home/TU_USUARIO/sgp/backend/.env
  ExecStart=/home/TU_USUARIO/sgp/backend/venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000 --workers 2
  Restart=always
  RestartSec=3
  [Install]
  WantedBy=multi-user.target
sudo systemctl daemon-reload
sudo systemctl enable sgp-backend
sudo systemctl start sgp-backend

PASO 4 — Configurar firewall:
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow 443/tcp && sudo ufw allow 80/tcp && sudo ufw allow 2847/tcp
sudo ufw enable

PASO 5 — Script de backup automático:
Crea ~/sgp/scripts/backup.sh con estos pasos:
  FECHA=$(date +%Y%m%d_%H%M%S)
  pg_dump -h localhost -U sgp_user sgp_db > ~/sgp/backups/sgp_$FECHA.sql
  gzip ~/sgp/backups/sgp_$FECHA.sql
  find ~/sgp/backups -name '*.gz' -mtime +30 -delete
  echo "Backup OK: sgp_$FECHA.sql.gz"
chmod +x ~/sgp/scripts/backup.sh
Agrega al crontab (crontab -e):
  0 2 * * * /home/TU_USUARIO/sgp/scripts/backup.sh >> ~/sgp/backups/backup.log 2>&1

PASO 6 — SSL con Let's Encrypt (solo si ya configuraste DuckDNS y el port forwarding):
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d TU_SUBDOMINIO.duckdns.org

PASO 7 — Cambiar credenciales por defecto:
  a) Cambia la contraseña del admin desde Sistema → Usuarios en la interfaz web.
  b) Actualiza SECRET_KEY en .env con una cadena aleatoria de 64+ caracteres.
     Genera una: python3 -c "import secrets; print(secrets.token_hex(32))"
  c) Reinicia el servicio: sudo systemctl restart sgp-backend

PASO 8 — Verificación final:
  1. sudo systemctl status sgp-backend — debe mostrar: active (running)
  2. sudo systemctl status nginx — debe mostrar: active (running)
  3. ~/sgp/scripts/backup.sh — debe crear un archivo .sql.gz en ~/sgp/backups/
  4. Abre http://localhost en el navegador — debe cargar el sistema.

Muestra un resumen final de todo lo configurado.
```

> ✓ sudo systemctl status sgp-backend → active (running)
> ✓ sudo systemctl status nginx → active (running)
> ✓ http://localhost carga el sistema correctamente.
> ✓ ~/sgp/backups/ tiene al menos un archivo .sql.gz
> ✓ El sistema es funcional. ¡Listo para usar!

## Prompts de Mantenimiento Post-Despliegue

### Para investigar un error en producción

**Prompt para Claude Code:**

```text
El sistema SGP tiene un error. Los detalles son:
Error visible: [PEGA EL MENSAJE DE ERROR]
Sección: [NOMBRE DE LA SECCIÓN]
Acción que lo causa: [QUÉ HICISTE]

Ejecuta estos comandos y muéstrame la salida:
  sudo systemctl status sgp-backend
  sudo journalctl -u sgp-backend -n 50 --no-pager
  sudo tail -n 30 /var/log/nginx/error.log

Analiza los logs, identifica la causa raíz y corrígela.
Explícame en términos simples qué salió mal y cómo lo resolviste.
```

### Para hacer cambios al sistema

**Prompt para Claude Code:**

```text
Quiero hacer este cambio al sistema SGP:
[DESCRIBE EL CAMBIO]

Antes de cualquier cambio:
1. Ejecuta backup manual: ~/sgp/scripts/backup.sh
2. Confirma que el backup se creó.
3. Luego realiza el cambio.
4. Dime cómo restaurar desde el backup si algo sale mal.

Explica cada paso claramente — no tengo experiencia en programación.
```

### Para crear un nuevo usuario

**Prompt para Claude Code:**

```text
Necesito agregar un usuario al sistema SGP.
Puede hacerse desde la interfaz: Sistema → Usuarios → Nuevo usuario.

Datos: Nombre: [...] Email: [...] Rol: [admin/gestor/lectura]

Si no puedo acceder a la interfaz, guíame para crearlo directamente
con un comando SQL en PostgreSQL.
IMPORTANTE: la contraseña debe guardarse hasheada con bcrypt, nunca en texto plano.
```
