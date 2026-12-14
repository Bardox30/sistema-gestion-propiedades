# SISTEMA DE GESTIÓN DE PROPIEDADES

**Documento 1 — Plan de Arquitectura**

Modelo de datos, arquitectura técnica y seguridad

v3.0 — Mayo 2026

## 1. Visión y Objetivos

El Sistema de Gestión de Propiedades e Inversiones centraliza toda la operación del portafolio inmobiliario: alquileres, contratos, créditos hipotecarios, gastos, documentos, litigios y evaluación de nuevas inversiones. Reemplaza hojas de cálculo dispersas por una plataforma web accesible desde cualquier dispositivo, con automatización inteligente y capacidad de exportación hacia un futuro sistema de finanzas personales.

### 1.1 Objetivos del sistema

- Gestión operativa completa de cartera de propiedades con estados automáticos en tiempo real.

- Automatización de cálculos: mora, rentabilidad, flujo de caja, proyecciones a 36 meses.

- Créditos hipotecarios con soporte de prepagos parciales y recálculo dinámico.

- Módulo de evaluación de oportunidades de inversión con simulador financiero y score ponderado.

- Expediente digital centralizado: todos los documentos de cada propiedad en un solo lugar.

- Captura automática de documentos contables desde Gmail y extractos bancarios.

- Notificaciones por WhatsApp (alertas críticas) y push PWA (tiempo real).

- Exportación de datos con categorías estandarizadas para interoperabilidad futura.

- Backups automáticos cifrados con historial de 30 días.

### 1.2 Perfil de uso

| Parámetro | Definición |
|---|---|
| Usuarios | 2-3 simultáneos: propietario, ayudante(s), bot automático |
| Roles | admin / gestor / lectura / bot |
| Acceso | Web y móvil desde cualquier lugar |
| Infraestructura | Servidor propio en casa (PC o Raspberry Pi 4) |
| Base de datos | PostgreSQL local |
| Notificaciones | WhatsApp (críticas/altas) + Push PWA (medias/informativas) |
| Backups | Nocturnos cifrados a Google Drive — historial 30 días |

## 2. Arquitectura Técnica

### 2.1 Stack tecnológico

| Capa | Tecnología | Función |
|---|---|---|
| Base de datos | PostgreSQL | Almacenamiento principal — nunca expuesto a internet |
| Backend | Python + FastAPI | Lógica de negocio, API REST, cálculos financieros, procesamiento de documentos |
| Frontend | React (PWA) | Interfaz web y móvil con notificaciones push nativas |
| Servidor web | Nginx | Proxy inverso, HTTPS, compresión |
| Acceso remoto | DuckDNS | URL fija ante IP dinámica del hogar |
| SSL | Let's Encrypt | Certificado HTTPS gratuito con renovación automática |
| Notificaciones | WhatsApp Business API + Web Push | Alertas fuera del navegador |
| PDFs | WeasyPrint | Generación de reportes profesionales desde HTML/CSS |
| Procesamiento docs | pdfplumber + openpyxl | Lectura de PDFs y Excels bancarios |
| Gmail | Gmail API (Google) | Captura automática de boletas y vouchers |
| Backups | pg_dump + GPG + Google Drive API | Respaldo nocturno cifrado |

### 2.2 Infraestructura del servidor

Hardware mínimo: 4 GB RAM, procesador moderno (PC vieja o Raspberry Pi 4). Sistema operativo: Ubuntu Server 24 LTS. El servidor corre 24/7 en casa.

#### Configuración única al inicio

- Instalación de PostgreSQL, Python/FastAPI, Nginx, Node.js.

- DuckDNS: registro de dominio gratuito + script de actualización automática de IP.

- Port forwarding en el router: puertos 443 (HTTPS) y 80 (redirección a HTTPS).

- Let's Encrypt: certificado SSL con renovación automática cada 90 días.

- Gmail API: autorización OAuth2 para la cuenta de captura de documentos.

- WhatsApp Business API: configuración del número de envío de alertas.

- Google Drive API: autorización para subida de backups cifrados.

- Tarea cron: backup nocturno a las 2:00 AM automático.

### 2.3 Seguridad del servidor

#### Capa 1 — Servidor físico

- Contraseña de BIOS/UEFI para bloquear arranque desde dispositivos externos.

- Ubicación física controlada — cuarto o armario cerrado en casa.

- Sin cifrado completo de disco (decisión pragmática: permite arranque autónomo tras corte de luz).

#### Capa 2 — Acceso remoto SSH

- Autenticación exclusivamente por llaves SSH — contraseñas deshabilitadas.

- Puerto SSH no estándar (2847) para eliminar tráfico automatizado de bots.

- Solo el usuario admin puede conectarse por SSH. Los roles gestor, lectura y bot no tienen acceso SSH.

#### Capa 3 — Firewall (ufw)

- Política por defecto: denegar todo el tráfico entrante.

- Puertos abiertos: 443/TCP (HTTPS), 80/TCP (redirección), 2847/TCP (SSH).

- PostgreSQL (5432) nunca expuesto — solo acceso local desde FastAPI.

#### Capa 4 — Aplicación web

- HTTPS obligatorio — toda conexión HTTP redirige a HTTPS automáticamente.

- Sesiones JWT con expiración de 1 hora. Refresh token de 7 días en dispositivos de confianza.

- Límite de 5 intentos de login fallidos por IP — bloqueo de 15 minutos.

- Token de API del bot con scopes restringidos — solo puede llamar endpoints autorizados.

- Todas las acciones financieras quedan registradas en tabla auditoria con IP de origen.

#### Capa 5 — Backups

- Flujo: pg_dump → cifrado GPG con contraseña maestra → subida a Google Drive → eliminación del archivo sin cifrar.

- Google Drive protegido con autenticación de dos factores (2FA).

- Contraseña GPG almacenada en gestor de contraseñas (Bitwarden, gratuito).

- Historial de 30 días de backups. Verificación de integridad semanal automática.

## 3. Modelo de Base de Datos — 36 Tablas

El sistema utiliza 36 tablas organizadas en 12 dominios funcionales. Las vistas calculadas (Plan vs. Real, Mes en curso, Gastos por edificio, Impacto de inversión en cartera) no son tablas — son consultas SQL ejecutadas en tiempo real. Ningún registro se elimina físicamente del sistema: toda baja es lógica mediante el campo activo.

### Dominio 1 — Configuración (1 tabla)

#### parametros_sistema

Fuente de verdad de todos los supuestos globales. Múltiples filas con fecha de vigencia — el sistema usa siempre la fila activa más reciente anterior a la fecha del cálculo, preservando integridad histórica.

| Campo | Tipo | Descripción | Restricciones |
|---|---|---|---|
| id | integer PK | Identificador | Auto-incremental |
| tasa_ir | decimal | IR 1ra categoría | 0.00 – 1.00. Default: 0.05 |
| comision_gestor | decimal | Comisión agencia/gestor | 0.00 – 1.00. Default: 0.05 |
| vacancia_estimada | decimal | % vacancia anual estimada | 0.00 – 1.00. Default: 0.083 |
| fondo_reserva_mensual | decimal | Fondo reserva por propiedad (S/) | ≥ 0. Default: 150 |
| gastos_admin_fijos | decimal | Gastos admin fijos mensuales (S/) | ≥ 0. Default: 250 |
| publicidad_dpto_vacio | decimal | Publicidad/mes por dpto. vacío (S/) | ≥ 0. Default: 150 |
| saldo_caja_inicial | decimal | Efectivo disponible al activar el sistema | ≥ 0. Obligatorio al primer uso |
| saldo_caja_fecha_inicio | date | Fecha desde la que empieza el seguimiento | ≤ hoy. Obligatorio al primer uso |
| inflacion_estimada_anual | decimal | Referencia macroeconómica (informativa) | 0.00 – 1.00. No usada en proyecciones |
| notif_whatsapp_niveles | json | Niveles de alerta por WhatsApp | Array: [critica, alta] |
| notif_push_niveles | json | Niveles de alerta por push PWA | Array: [critica, alta, media] |
| vigente_desde | date | Desde cuándo aplican estos parámetros | ≤ hoy. Único por fecha |
| creado_en | timestamp | Fecha de creación | Auto. No editable |

### Dominio 2 — Activos y Contratos (6 tablas)

#### edificios

Agrupa propiedades del mismo edificio. Permite gestionar gastos compartidos y prorrateo automático.

| Campo | Tipo | Descripción | Restricciones |
|---|---|---|---|
| id | integer PK | Identificador | Auto-incremental |
| nombre | varchar(100) | Nombre del edificio | Obligatorio. Único |
| direccion | varchar(200) | Dirección completa | Obligatorio |
| distrito | varchar(60) | Distrito | Obligatorio |
| total_unidades | integer | Total dptos. del edificio (todos los propietarios) | ≥ 1. Obligatorio |
| administrador_edificio | varchar(100) | Nombre del administrador de la junta | Opcional |
| telefono_administrador | varchar(20) | Teléfono del administrador | Opcional |
| cuota_mantenimiento_mensual | decimal | Cuota mensual del edificio (S/) | ≥ 0. Obligatorio |
| notas | text | Observaciones generales | Opcional |
| activo | boolean | Eliminación lógica | Default: true |

#### propiedades

Catálogo principal de activos. La cuota hipotecaria NO se almacena aquí — se lee siempre desde creditos_hipotecarios para evitar duplicación.

| Campo | Tipo | Descripción | Restricciones |
|---|---|---|---|
| id | integer PK | Identificador | Auto-incremental |
| codigo_registro | varchar(10) | Código propio: A00001... | Auto-generado. Permanente e inmutable |
| edificio_id | FK → edificios | Edificio al que pertenece | Nullable si es inmueble independiente |
| nombre | varchar(100) | Nombre corto: 'Las Camelias 101' | Obligatorio |
| tipo_inmueble | varchar(30) | Tipo de inmueble | apartamento/terreno/local_comercial/casa |
| direccion | varchar(200) | Dirección completa | Obligatorio |
| distrito | varchar(60) | Distrito | Obligatorio |
| piso | integer | Número de piso | ≥ 0. Opcional |
| tipo | varchar(20) | Distribución | 1_dorm/2_dorm/3_dorm/estudio/otro |
| metraje_m2 | decimal | Área en m² | > 0. Obligatorio |
| anio_construccion | integer | Año de construcción | 1900 – año actual. Opcional |
| legalizacion | varchar(30) | Estado legal del título | escritura_publica/minuta/en_tramite/sin_titulo |
| alquiler_base | decimal | Precio de lista actual (S/) | ≥ 0. Obligatorio |
| reajuste_anual_pct | decimal | % reajuste anual en proyecciones | Default: 0.00. Rango: -0.50 – 0.50 |
| garantia_meses | integer | Meses de garantía estándar | 0 – 6. Obligatorio |
| predial_mensual | decimal | Predial mensual (S/) | ≥ 0. Obligatorio |
| porcentaje_participacion_edificio | decimal | % participación en gastos del edificio | 0.00 – 1.00. Obligatorio si edificio_id no es null |
| valor_mercado_actual | decimal | Valorización estimada actual (S/) | ≥ 0. Opcional |
| fecha_valoracion | date | Cuándo se estimó el valor | ≤ hoy. Opcional |
| estado | varchar(30) | Estado actual | alquilado/vacio/ocupado_propio/ocupado_precario/en_remodelacion/en_oferta |
| descripcion_corta | varchar(150) | Nombre informal | Opcional |
| descripcion_larga | text | Descripción completa (auto-generada, editable) | Opcional |
| activa | boolean | Eliminación lógica | Default: true |
| creada_en | timestamp | Fecha de creación | Auto. No editable |

#### inquilinos

Personas arrendatarias. Separado de contratos para evitar duplicación de datos personales.

| Campo | Tipo | Descripción | Restricciones |
|---|---|---|---|
| id | integer PK | Identificador | Auto-incremental |
| nombre_completo | varchar(150) | Nombre completo | Obligatorio |
| dni | varchar(15) | DNI | Único en el sistema. Solo números. 8 dígitos para PE |
| telefono | varchar(20) | Teléfono principal | Obligatorio |
| email | varchar(100) | Correo electrónico | Opcional. Formato válido de email |
| activo | boolean | Eliminación lógica | Default: true |
| creado_en | timestamp | Fecha de creación | Auto. No editable |

#### contratos

Historial completo de arrendamientos. Puede haber múltiples contratos por propiedad pero solo uno con estado=Vigente en un momento dado.

| Campo | Tipo | Descripción | Restricciones |
|---|---|---|---|
| id | integer PK | Identificador | Auto-incremental |
| propiedad_id | FK → propiedades | Propiedad arrendada | Obligatorio |
| inquilino_id | FK → inquilinos | Inquilino del contrato | Obligatorio |
| fecha_inicio | date | Inicio del contrato | Obligatorio. Puede ser pasada o futura |
| fecha_vencimiento | date | Vencimiento pactado | Obligatorio. > fecha_inicio |
| alquiler_pactado | decimal | Alquiler mensual acordado (S/) | ≥ 0. Obligatorio |
| garantia_meses | integer | Meses de garantía pactados | 0 – 6. Obligatorio |
| garantia_monto | decimal | Monto de garantía (calculado) | Auto: alquiler_pactado × garantia_meses |
| estado | varchar(20) | Estado del contrato | Vigente/Vencido/Rescindido/Renovado. Auto-calculado |
| observaciones | text | Notas del contrato | Opcional |
| creado_en | timestamp | Fecha de registro | Auto. No editable |

📝 Regla: no puede existir más de un contrato con estado=Vigente para la misma propiedad en el mismo período. El sistema valida fechas solapadas al crear.

#### addendas_contrato

Modificaciones formales a contratos vigentes sin crear uno nuevo. Pendiente de especificación detallada en fase posterior.

| Campo | Tipo | Descripción | Restricciones |
|---|---|---|---|
| id | integer PK | Identificador | Auto-incremental |
| contrato_id | FK → contratos | Contrato modificado | Obligatorio. Solo contratos Vigentes |
| fecha_vigencia | date | Desde cuándo aplica el cambio | Obligatorio. Dentro del período del contrato |
| tipo_cambio | varchar(30) | Qué cambia | alquiler/garantia/plazo/condicion |
| valor_anterior | varchar(200) | Valor antes del cambio | Auto-capturado del contrato |
| valor_nuevo | varchar(200) | Valor nuevo | Obligatorio |
| motivo | text | Por qué se realizó el cambio | Obligatorio |
| documento_id | FK → documentos | Addenda firmada adjunta | Opcional |
| creado_en | timestamp | Fecha de registro | Auto. No editable |

#### servicios_propiedad

Servicios básicos de cada propiedad con detalle de titular y responsabilidad de pago.

| Campo | Tipo | Descripción | Restricciones |
|---|---|---|---|
| id | integer PK | Identificador | Auto-incremental |
| propiedad_id | FK → propiedades | Propiedad | Obligatorio |
| tipo_servicio | varchar(30) | Tipo de servicio | luz/gas/agua/internet/mantenimiento |
| proveedor | varchar(100) | Nombre del proveedor | Obligatorio. Ej: Enel, Calidda, Sedapal |
| codigo_cliente | varchar(50) | Número de suministro o cuenta | Obligatorio. Usado por el bot para identificar boletas |
| numero_contrato | varchar(50) | N° de contrato con el proveedor | Opcional |
| titular | varchar(100) | A nombre de quién está | Obligatorio |
| quien_paga | varchar(20) | Responsable del pago | propietario/inquilino |
| monto_tope_inquilino | decimal | Tope mensual del inquilino (S/) | ≥ 0. Obligatorio si quien_paga=inquilino |
| excedente_asume_propietario | boolean | Si supera el tope, paga el propietario | Obligatorio si monto_tope_inquilino > 0 |
| observaciones | text | Notas adicionales | Opcional |

📝 Regla: si quien_paga=propietario, los campos monto_tope_inquilino y excedente_asume_propietario se ignoran. Si quien_paga=inquilino y monto_tope_inquilino=0, el inquilino paga todo sin límite.

### Dominio 3 — Transacciones Reales (5 tablas)

#### registros_pago

Un registro por cada pago de alquiler. Soporta pagos parciales múltiples en el mismo período — el mes se considera completo cuando la suma de monto_cobrado del período ≥ monto_esperado.

| Campo | Tipo | Descripción | Restricciones |
|---|---|---|---|
| id | integer PK | Identificador | Auto-incremental |
| contrato_id | FK → contratos | Contrato al que pertenece | Obligatorio |
| propiedad_id | FK → propiedades | Propiedad (redundante para consultas directas) | Auto-poblado desde contrato |
| periodo_anio | integer | Año del período | 2020 – 2100. Obligatorio |
| periodo_mes | integer | Mes del período | 1 – 12. Obligatorio |
| monto_esperado | decimal | Alquiler pactado en el contrato (S/) | Auto-poblado desde contrato. > 0 |
| monto_cobrado | decimal | Lo cobrado en este registro (S/) | ≥ 0. Obligatorio |
| fecha_cobro | date | Fecha efectiva del cobro | Null si monto_cobrado=0. ≤ hoy |
| estado_registro | varchar(20) | Estado del registro | confirmado/pendiente/parcial/propuesto |
| pago_completo | boolean | Cubre el monto esperado completo | Auto-calculado |
| metodo_pago | varchar(30) | Método de pago | transferencia/efectivo/cheque/deposito. Null si pendiente |
| razon_demora | text | Por qué llegó tarde el pago | Opcional |
| categoria_financiera | varchar(30) | Para exportación | Default: renta_alquiler. No editable |
| fuente_patrimonio | varchar(20) | Para exportación | Default: inmuebles. No editable |
| fuente_externa_id | varchar(100) | Vinculación con sistema externo | Reservado. No editable por usuario |
| fuente_externa_sistema | varchar(50) | Sistema externo que vincula | Reservado. No editable por usuario |
| razon_demora | text | Explicación de pago tardío | Opcional |
| observaciones | text | Notas del registro | Opcional |
| creado_en | timestamp | Fecha de registro | Auto. No editable |

📝 Regla: si monto_cobrado > monto_esperado, el sistema acepta el pago pero registra el exceso en observaciones y alerta al admin. No se crea crédito automático.

#### gastos

Todos los egresos operativos. Para gastos de edificio, el monto_proporcional se calcula al guardar con el porcentaje vigente en propiedades — no se duplica el porcentaje en el registro.

| Campo | Tipo | Descripción | Restricciones |
|---|---|---|---|
| id | integer PK | Identificador | Auto-incremental |
| propiedad_id | FK → propiedades | Propiedad | Obligatorio |
| periodo_anio | integer | Año del período | 2020 – 2100. Obligatorio |
| periodo_mes | integer | Mes del período | 1 – 12. Obligatorio |
| fecha_gasto | date | Fecha exacta del gasto | Nullable para gastos estimados sin fecha específica |
| ambito | varchar(20) | Alcance del gasto | departamento/edificio |
| categoria | varchar(40) | Categoría del gasto | Ver catálogo de categorías |
| concepto | varchar(200) | Descripción libre | Obligatorio. Ej: 'Cambio cerradura dormitorio' |
| monto | decimal | Monto total del gasto (S/) | > 0. Obligatorio |
| monto_proporcional | decimal | Monto que corresponde al propietario (S/) | Auto-calculado si ambito=edificio. = monto si ambito=departamento |
| categoria_financiera | varchar(40) | Para exportación | Auto-mapeado desde categoria. No editable |
| fuente_patrimonio | varchar(20) | Para exportación | Default: inmuebles. No editable |
| fuente_externa_id | varchar(100) | Vinculación con sistema externo | Reservado |
| creado_en | timestamp | Fecha de registro | Auto. No editable |

**Catálogo de categorías de gastos**

| Categoría | Categoría financiera mapeada |
|---|---|
| mantenimiento | mantenimiento |
| servicios_comunes | mantenimiento |
| publicidad | gestion_administrativa |
| comision_gestor | gestion_administrativa |
| contabilidad_legal | gestion_administrativa |
| hipoteca_capital | hipoteca_capital |
| hipoteca_intereses | hipoteca_intereses |
| predial | impuesto_predial |
| ir_primera_categoria | impuesto_renta |
| capex | capex |
| devolucion_garantia | devolucion_garantia |
| otros | otros |

#### garantias

Ciclo de vida completo del depósito de garantía: recepción, aplicaciones parciales y devolución.

| Campo | Tipo | Descripción | Restricciones |
|---|---|---|---|
| id | integer PK | Identificador | Auto-incremental |
| contrato_id | FK → contratos | Contrato al que pertenece | Obligatorio |
| tipo | varchar(20) | Tipo de movimiento | recepcion/aplicacion_deuda/devolucion |
| monto | decimal | Monto del movimiento (S/) | Recepcion: > 0. Aplicacion/devolucion: > 0 (el signo se interpreta por tipo) |
| fecha | date | Fecha del movimiento | Obligatorio. ≤ hoy |
| observaciones | text | Notas del movimiento | Obligatorio para aplicacion_deuda y devolucion |
| activo | boolean | Eliminación lógica | Default: true |

📝 El saldo disponible de garantía = SUM(recepciones) - SUM(aplicaciones) - SUM(devoluciones). Nunca puede ser negativo — el sistema lo valida antes de guardar.

#### deudas_municipales

Deudas con municipalidades por predial, arbitrios y multas. Soporta fraccionamientos acordados.

| Campo | Tipo | Descripción | Restricciones |
|---|---|---|---|
| id | integer PK | Identificador | Auto-incremental |
| propiedad_id | FK → propiedades | Propiedad | Obligatorio |
| municipalidad | varchar(100) | Municipalidad acreedora | Obligatorio |
| tipo | varchar(20) | Tipo de deuda | predial/arbitrios/multa |
| periodo_desde | date | Inicio del período de la deuda | Obligatorio |
| periodo_hasta | date | Fin del período de la deuda | Obligatorio. ≥ periodo_desde |
| monto_original | decimal | Deuda base sin intereses (S/) | ≥ 0. Obligatorio |
| intereses_mora | decimal | Intereses acumulados (S/) | ≥ 0. Default: 0 |
| monto_total | decimal | Total (S/) | Auto: monto_original + intereses_mora |
| monto_pagado | decimal | Total pagado hasta hoy (S/) | ≥ 0. ≤ monto_total |
| saldo_pendiente | decimal | Saldo (S/) | Auto: monto_total - monto_pagado |
| fraccionado | boolean | Si hay fraccionamiento acordado | Default: false |
| cuota_mensual_fraccionamiento | decimal | Cuota mensual si hay fraccionamiento (S/) | Obligatorio si fraccionado=true |
| estado | varchar(30) | Estado de la deuda | pendiente/en_fraccionamiento/pagada/en_litigio |
| observaciones | text | Notas | Opcional |

#### pagos_credito

Cada pago al banco, sea cuota regular o prepago. El sistema calcula automáticamente el desglose capital/intereses.

| Campo | Tipo | Descripción | Restricciones |
|---|---|---|---|
| id | integer PK | Identificador | Auto-incremental |
| credito_id | FK → creditos_hipotecarios | Crédito al que pertenece | Obligatorio. Solo créditos activos |
| fecha_pago | date | Fecha del pago | Obligatorio. ≤ hoy |
| periodo_anio | integer | Año del período cubierto | Obligatorio |
| periodo_mes | integer | Mes del período cubierto | 1 – 12. Obligatorio |
| monto_total_pagado | decimal | Total desembolsado (S/) | ≥ cuota_minima del crédito. Obligatorio |
| tipo | varchar(20) | Tipo de pago | cuota_regular/prepago_parcial/pago_total |
| saldo_antes | decimal | Deuda antes del pago (S/) | Auto-calculado. No editable |
| capital_aplicado | decimal | Porción que redujo la deuda (S/) | Auto-calculado |
| intereses_del_periodo | decimal | Intereses del período (S/) | Auto-calculado |
| saldo_despues | decimal | Deuda después del pago (S/) | Auto-calculado |
| nueva_cuota_minima | decimal | Nueva cuota si el prepago la cambió (S/) | Auto si modalidad=reducir_cuota |
| nuevo_plazo_restante | integer | Meses restantes si el prepago acortó el plazo | Auto si modalidad=reducir_plazo |
| observaciones | text | Motivo del prepago | Obligatorio si tipo=prepago_parcial o pago_total |
| creado_en | timestamp | Fecha de registro | Auto. No editable |

📝 Al registrar un pago, el sistema crea automáticamente dos registros en gastos: uno con categoria=hipoteca_capital y otro con categoria=hipoteca_intereses, ambos con los montos calculados.

### Dominio 4 — Créditos Hipotecarios (1 tabla)

#### creditos_hipotecarios

Registro de cada crédito. Solo puede haber un crédito con estado=activo por propiedad en cualquier momento. El historial se mantiene con estados refinanciado/cancelado.

| Campo | Tipo | Descripción | Restricciones |
|---|---|---|---|
| id | integer PK | Identificador | Auto-incremental |
| propiedad_id | FK → propiedades | Propiedad hipotecada | Obligatorio |
| credito_origen_id | FK → creditos_hipotecarios | Crédito anterior si es refinanciamiento | Nullable si es el primero |
| oportunidad_financiamiento_id | FK → oportunidad_financiamiento | Origen del crédito | Nullable si no viene del módulo inversiones |
| banco | varchar(60) | Entidad financiera | Obligatorio. Ej: BCP, Interbank, BBVA |
| numero_prestamo | varchar(50) | N° de referencia del banco | Obligatorio |
| monto_original | decimal | Monto prestado (S/) | ≥ 0. Obligatorio |
| saldo_pendiente | decimal | Deuda actual (S/) | Auto-actualizado con cada pago. ≥ 0 |
| tasa_interes_anual | decimal | TEA del crédito | 0.00 – 1.00. Obligatorio |
| plazo_meses_original | integer | Plazo pactado al inicio | ≥ 1. Obligatorio |
| cuota_minima | decimal | Cuota base del contrato (S/) | Auto-calculada al crear. > 0 |
| modalidad_prepago | varchar(20) | Qué hace el prepago | reducir_plazo/reducir_cuota. Obligatorio |
| fecha_inicio | date | Fecha del primer pago | Obligatorio |
| estado | varchar(20) | Estado del crédito | activo/cancelado/refinanciado |
| creado_en | timestamp | Fecha de registro | Auto. No editable |

📝 Al refinanciar: el crédito anterior cambia a estado=refinanciado, se crea el nuevo con credito_origen_id apuntando al anterior. La cadena completa queda trazable.

### Dominio 5 — Legal (2 tablas)

#### litigios

| Campo | Tipo | Descripción | Restricciones |
|---|---|---|---|
| id | integer PK | Identificador | Auto-incremental |
| propiedad_id | FK → propiedades | Propiedad afectada | Obligatorio |
| inquilino_id | FK → inquilinos | Inquilino demandado | Obligatorio |
| contrato_id | FK → contratos | Contrato relacionado | Nullable — puede existir sin contrato activo |
| tipo_proceso | varchar(30) | Tipo de proceso legal | carta_notarial/conciliacion/demanda_judicial/apelacion |
| fecha_apertura | date | Fecha de inicio | Obligatorio. ≤ hoy |
| instancia | varchar(150) | Juzgado o centro de conciliación | Obligatorio |
| monto_reclamado | decimal | Total reclamado (S/) | ≥ 0. Obligatorio |
| monto_recuperado | decimal | Total cobrado (S/) | ≥ 0. Default: 0. ≤ monto_reclamado |
| estado | varchar(30) | Estado del proceso | pre_litigio/en_proceso/sentencia_esperada/apelacion/cerrado_cobrado/cerrado_incobrable |
| abogado | varchar(150) | Abogado o estudio a cargo | Opcional |
| observaciones | text | Historial y notas del caso | Opcional |
| activo | boolean | Eliminación lógica | Default: true |
| creado_en | timestamp | Fecha de registro | Auto. No editable |

#### acciones_litigio

| Campo | Tipo | Descripción | Restricciones |
|---|---|---|---|
| id | integer PK | Identificador | Auto-incremental |
| litigio_id | FK → litigios | Litigio al que pertenece | Obligatorio |
| accion | text | Descripción de la tarea | Obligatorio |
| fecha_limite | date | Plazo máximo | Obligatorio |
| responsable | varchar(20) | Quién debe ejecutarla | propietario/abogado/gestor |
| prioridad | varchar(10) | Nivel de urgencia | alta/media/baja |
| completada | boolean | Si se ejecutó | Default: false |
| completada_en | timestamp | Cuándo se completó | Auto al marcar completada |
| activo | boolean | Eliminación lógica | Default: true |

### Dominio 6 — Inversiones Futuras (5 tablas)

#### oportunidades

Embudo de decisión de compra. Una propiedad avanza por etapas hasta comprada o descartada. Al comprarse, el sistema crea automáticamente el registro en propiedades.

| Campo | Tipo | Descripción | Restricciones |
|---|---|---|---|
| id | integer PK | Identificador | Auto-incremental |
| nombre_referencia | varchar(150) | Nombre informal propio | Obligatorio. Ej: 'Flat Lince frente al parque' |
| direccion | varchar(200) | Dirección | Obligatorio |
| distrito | varchar(60) | Distrito | Obligatorio |
| tipo | varchar(20) | Tipo de inmueble | 1_dorm/2_dorm/3_dorm/comercial/otro |
| area_m2 | decimal | Área en m² | > 0. Opcional en etapa avistada |
| piso | integer | Número de piso | ≥ 0. Opcional |
| antiguedad_anios | integer | Antigüedad estimada | ≥ 0. Opcional |
| url_anuncio | varchar(500) | Enlace al portal inmobiliario | Opcional. URL válida |
| fuente | varchar(30) | Cómo se encontró | portal_web/contacto_directo/inmobiliaria/remate |
| etapa | varchar(30) | Etapa actual del embudo | avistada/en_analisis/oferta_realizada/negociando/comprada/descartada |
| razon_descarte | varchar(200) | Motivo de descarte | Obligatorio si etapa=descartada |
| score | decimal | Score calculado 1.0 – 10.0 | Auto-calculado. Null hasta etapa en_analisis |
| score_calculado_en | timestamp | Cuándo se calculó el score | Auto. Null hasta primer cálculo |
| fecha_avistada | date | Cuándo se detectó | Obligatorio. ≤ hoy |
| fecha_decision | date | Fecha de compra o descarte | Obligatorio si comprada o descartada |
| propiedad_id | FK → propiedades | Propiedad resultante | Auto-creado si etapa=comprada. Null en otros estados |
| notas | text | Observaciones libres | Opcional |
| creado_en | timestamp | Fecha de registro | Auto. No editable |

#### oportunidad_financiamiento

Escenarios de financiamiento para comparar. Múltiples escenarios por oportunidad. El sistema calcula cuota, intereses y costo total automáticamente.

| Campo | Tipo | Descripción | Restricciones |
|---|---|---|---|
| id | integer PK | Identificador | Auto-incremental |
| oportunidad_id | FK → oportunidades | Oportunidad | Obligatorio |
| nombre_escenario | varchar(100) | Nombre del escenario | Obligatorio. Ej: 'BCP 20 años 20% inicial' |
| modalidad | varchar(20) | Forma de pago | contado/hipotecario |
| precio_venta | decimal | Precio pedido (S/) | ≥ 0. Obligatorio |
| precio_negociado | decimal | Precio esperado a pagar (S/) | ≥ 0. Obligatorio |
| cuota_inicial_pct | decimal | % de entrada | 0.00 – 1.00. Obligatorio si hipotecario |
| cuota_inicial_monto | decimal | Monto de entrada (S/) | Auto: precio_negociado × cuota_inicial_pct |
| monto_financiado | decimal | Monto prestado (S/) | Auto: precio_negociado - cuota_inicial_monto |
| tasa_interes_anual | decimal | TEA del banco | 0.00 – 1.00. Obligatorio si hipotecario |
| plazo_anios | integer | Plazo en años | 1 – 30. Obligatorio si hipotecario |
| cuota_mensual | decimal | Cuota mensual (S/) | Auto-calculada con amortización francesa |
| total_pagado_banco | decimal | Total pagado al banco (S/) | Auto: cuota_mensual × 12 × plazo_anios |
| total_intereses | decimal | Total de intereses (S/) | Auto: total_pagado_banco - monto_financiado |
| gastos_cierre | decimal | Notaría, tasación, RRPP (S/) | ≥ 0. Estimado ~3-4% del precio |
| costo_total_propiedad | decimal | Costo real total (S/) | Auto: precio_negociado + total_intereses + gastos_cierre |
| es_escenario_base | boolean | Escenario principal para KPIs | Solo uno puede ser true por oportunidad |
| creado_en | timestamp | Fecha de registro | Auto. No editable |

#### oportunidad_proyeccion_renta

| Campo | Tipo | Descripción | Restricciones |
|---|---|---|---|
| id | integer PK | Identificador | Auto-incremental |
| oportunidad_id | FK → oportunidades | Oportunidad | Obligatorio |
| financiamiento_id | FK → oportunidad_financiamiento | Escenario base | Obligatorio. Debe ser es_escenario_base=true |
| alquiler_estimado | decimal | Alquiler mensual proyectado (S/) | ≥ 0. Obligatorio |
| vacancia_estimada_pct | decimal | Vacancia estimada | 0.00 – 1.00. Default: 0.083 |
| predial_estimado | decimal | Predial mensual estimado (S/) | ≥ 0. Obligatorio |
| mantenimiento_estimado | decimal | Mantenimiento mensual (S/) | ≥ 0. Obligatorio |
| ingreso_bruto_anual | decimal | Ingreso anual (S/) | Auto: alquiler × 12 × (1 - vacancia) |
| costos_fijos_anuales | decimal | Costos fijos anuales (S/) | Auto: (hipoteca + predial + mant.) × 12 |
| beneficio_neto_anual | decimal | Beneficio neto anual (S/) | Auto: ingreso_bruto - costos_fijos - IR |
| roi_bruto | decimal | ROI bruto | Auto: ingreso_bruto_anual / precio_negociado |
| roi_neto | decimal | ROI neto | Auto: beneficio_neto_anual / costo_total_propiedad |
| payback_anios | decimal | Años para recuperar inversión | Auto: costo_total / beneficio_neto_anual |
| creado_en | timestamp | Fecha de registro | Auto. No editable |

#### oportunidad_comparativa_mercado

| Campo | Tipo | Descripción | Restricciones |
|---|---|---|---|
| id | integer PK | Identificador | Auto-incremental |
| oportunidad_id | FK → oportunidades | Oportunidad | Obligatorio |
| precio_m2_propiedad | decimal | Precio/m² de la propiedad (S/) | Auto: precio_negociado / area_m2 |
| precio_m2_zona_min | decimal | Precio mínimo del mercado (S/) | ≥ 0. Obligatorio |
| precio_m2_zona_max | decimal | Precio máximo del mercado (S/) | ≥ precio_m2_zona_min |
| precio_m2_zona_promedio | decimal | Precio promedio del mercado (S/) | ≥ 0. Obligatorio |
| fuente_comparativa | varchar(200) | Fuente de la investigación | Obligatorio. Ej: 'Urbania mayo 2026, 5 propiedades' |
| potencial_revalorizacion_pct | decimal | Estimación anual de apreciación | 0.00 – 0.30. Obligatorio |
| valor_estimado_5_anios | decimal | Valor estimado en 5 años (S/) | Auto: precio × (1+revalorizacion)^5 |
| ganancia_potencial_venta | decimal | Ganancia si vendes en 5 años (S/) | Auto: valor_5_anios - costo_total |
| fecha_investigacion | date | Cuándo se investigó | Obligatorio. ≤ hoy |
| notas_zona | text | Observaciones de la zona | Opcional |

#### oportunidad_visitas

| Campo | Tipo | Descripción | Restricciones |
|---|---|---|---|
| id | integer PK | Identificador | Auto-incremental |
| oportunidad_id | FK → oportunidades | Oportunidad | Obligatorio |
| fecha_visita | date | Fecha de la visita | Obligatorio. ≤ hoy |
| tipo | varchar(20) | Modalidad | presencial/virtual |
| contacto | varchar(100) | Nombre del vendedor o corredor | Opcional |
| telefono_contacto | varchar(20) | Teléfono del contacto | Opcional |
| precio_en_visita | decimal | Precio ofertado ese día (S/) | ≥ 0. Obligatorio |
| observaciones | text | Estado del inmueble, problemas, negociación | Obligatorio |

### Dominio 7 — Documentos y Reportes (2 tablas)

#### documentos

Repositorio centralizado. Relación polimórfica: sirve para cualquier entidad. Los archivos físicos se almacenan en el servidor en /almacenamiento/{entidad_tipo}/{entidad_id}/. Solo el backend los sirve — nunca expuestos directamente.

| Campo | Tipo | Descripción | Restricciones |
|---|---|---|---|
| id | integer PK | Identificador | Auto-incremental |
| entidad_tipo | varchar(40) | Tipo de entidad | registro_pago/pago_credito/gasto/contrato/litigio/propiedad/deuda_municipal/credito_hipotecario/inventario/comunicacion/oportunidad |
| entidad_id | integer | ID de la entidad | Obligatorio. Debe existir en la tabla correspondiente |
| tipo_documento | varchar(50) | Tipo de documento | titulo_propiedad/escritura_publica/contrato_arrendamiento/contrato_hipotecario/acta_entrega/acta_devolucion/voucher_pago/boleta_servicio/factura_proveedor/resolucion_municipal/sentencia/foto_inmueble/otro |
| nombre_archivo | varchar(200) | Nombre original | Obligatorio |
| ruta_almacenamiento | varchar(500) | Ruta en el servidor | Auto-generada. No editable |
| formato | varchar(10) | Extensión del archivo | pdf/jpg/png/webp/xlsx |
| tamanio_kb | integer | Tamaño en KB | Auto. ≤ 10240 (10 MB por archivo) |
| descripcion | text | Nota opcional | Opcional |
| fecha_documento | date | Fecha que figura en el documento | Opcional |
| fecha_vencimiento | date | Para documentos que expiran | Opcional. > fecha_documento si se llena |
| es_documento_critico | boolean | No debe perderse nunca | Default: false. El sistema alerta si falta |
| version | integer | Número de versión | Auto-incremental por entidad+tipo. Empieza en 1 |
| origen | varchar(20) | Cómo llegó al sistema | manual/bot_gmail/bot_banco |
| subido_por | FK → usuarios | Quién lo subió | Obligatorio |
| creado_en | timestamp | Fecha de carga | Auto. No editable |

#### reportes_generados

| Campo | Tipo | Descripción | Restricciones |
|---|---|---|---|
| id | integer PK | Identificador | Auto-incremental |
| tipo_reporte | varchar(40) | Tipo de reporte | resumen_mensual/cartera_completa/proyeccion_inversion/flujo_anual/estado_cuenta_inquilino/informe_deudas/reporte_litigios/declaracion_anual/resumen_credito |
| parametros | json | Filtros usados al generar | Ej: {periodo: '2026-05', propiedad_id: 3} |
| generado_por | FK → usuarios | Usuario que lo solicitó | Obligatorio |
| generado_en | timestamp | Fecha y hora de generación | Auto. No editable |
| documento_id | FK → documentos | El PDF guardado | Auto-vinculado al guardar |
| vigente | boolean | Si refleja los datos actuales | Auto: false cuando datos del período cambian |

### Dominio 8 — Contabilidad Automatizada (3 tablas)

#### recursos_contables_cola

Bandeja de entrada del bot. Todo documento — desde Gmail o subido manualmente — pasa por aquí antes de crear registros definitivos. Nada se registra sin confirmación humana.

| Campo | Tipo | Descripción | Restricciones |
|---|---|---|---|
| id | integer PK | Identificador | Auto-incremental |
| origen | varchar(20) | Cómo llegó | gmail/subida_manual |
| gmail_message_id | varchar(200) | ID del correo en Gmail | Único. Evita procesar el mismo correo dos veces |
| remitente | varchar(200) | Remitente del correo o usuario que subió | Obligatorio |
| asunto | varchar(300) | Asunto del correo | Null si subida_manual |
| nombre_archivo | varchar(200) | Nombre del archivo | Obligatorio |
| ruta_temporal | varchar(500) | Ruta temporal para procesamiento | Auto. Se elimina al confirmar o descartar |
| formato | varchar(10) | Extensión | pdf/xlsx/jpg/png |
| tipo_detectado | varchar(40) | Tipo detectado por el bot | boleta_servicio/extracto_bancario/voucher_pago/factura/otro |
| propiedad_sugerida_id | FK → propiedades | Propiedad que el bot sugiere | Nullable. Se llena si confianza > 0.7 |
| confianza_sugerencia | decimal | Confianza del bot (0.0 – 1.0) | Auto-calculado |
| registros_sugeridos | json | Acciones que el bot propone | Ej: [{tabla: registros_pago, datos: {...}}] |
| estado | varchar(20) | Estado en la cola | pendiente/confirmado/descartado/error |
| intentos_procesamiento | integer | Intentos realizados | Default: 0. Máximo: 3 |
| ultimo_error | text | Descripción del último error | Null si no hubo error |
| proximo_reintento | timestamp | Cuándo reintentará | Null si estado != error o intentos >= 3 |
| requiere_intervencion | boolean | Agotó reintentos — revisión manual | Default: false. True si intentos = 3 y sigue fallando |
| confirmado_por | FK → usuarios | Usuario que tomó la decisión | Null si aún pendiente |
| confirmado_en | timestamp | Fecha de confirmación | Null si aún pendiente |
| creado_en | timestamp | Fecha de llegada a la cola | Auto. No editable |

#### bot_tareas_pendientes

Cola de acciones propuestas por el bot que esperan aprobación humana. Generadas desde recursos_contables_cola tras el procesamiento.

| Campo | Tipo | Descripción | Restricciones |
|---|---|---|---|
| id | integer PK | Identificador | Auto-incremental |
| tipo_tarea | varchar(40) | Tipo de acción | crear_registro_pago/actualizar_gasto/subir_documento/marcar_pago_hipoteca |
| descripcion | text | Qué hace y por qué | Obligatorio. Lenguaje natural para el usuario |
| datos_propuestos | json | Datos que se guardarían si se confirma | Obligatorio |
| origen_id | FK → recursos_contables_cola | Documento que originó la tarea | Nullable |
| prioridad | varchar(10) | Urgencia | alta/media/baja |
| estado | varchar(20) | Estado | pendiente/confirmado/descartado |
| confirmado_por | FK → usuarios | Quien decidió | Null si pendiente |
| confirmado_en | timestamp | Cuándo se decidió | Null si pendiente |
| creado_en | timestamp | Fecha de creación | Auto. No editable |

#### gastos_recurrentes

Plantillas de gastos que ocurren periódicamente. El bot los genera automáticamente cada mes y los pone en bot_tareas_pendientes para confirmación.

| Campo | Tipo | Descripción | Restricciones |
|---|---|---|---|
| id | integer PK | Identificador | Auto-incremental |
| propiedad_id | FK → propiedades | Propiedad | Obligatorio |
| categoria | varchar(40) | Categoría del gasto | Las mismas de tabla gastos |
| concepto | varchar(200) | Descripción fija | Obligatorio. Ej: 'Cuota hipotecaria BCP' |
| monto | decimal | Monto mensual (S/) | ≥ 0. Obligatorio |
| dia_del_mes | integer | Día en que ocurre | 1 – 28. Obligatorio |
| frecuencia | varchar(20) | Con qué frecuencia | mensual/trimestral/anual |
| fecha_inicio | date | Desde cuándo aplica | Obligatorio |
| fecha_fin | date | Hasta cuándo aplica | Nullable — si tiene fecha de término |
| confirmacion_automatica | boolean | Si se confirma solo sin revisión humana | Default: false. Solo para gastos 100% predecibles |
| activo | boolean | Si está activo | Default: true |
| ultimo_generado | date | Último período generado | Auto-actualizado por el bot |

### Dominio 9 — Comunicación e Inventario (4 tablas)

#### comunicaciones

Registro de toda interacción con inquilinos. Evidencia clave en procesos de conciliación y demanda.

| Campo | Tipo | Descripción | Restricciones |
|---|---|---|---|
| id | integer PK | Identificador | Auto-incremental |
| contrato_id | FK → contratos | Contrato relacionado | Nullable. Al menos uno de contrato_id o litigio_id debe estar presente |
| litigio_id | FK → litigios | Litigio relacionado | Nullable. Ver nota anterior |
| inquilino_id | FK → inquilinos | Inquilino | Obligatorio |
| fecha | date | Fecha de la comunicación | Obligatorio. ≤ hoy |
| canal | varchar(20) | Medio utilizado | llamada/whatsapp/email/presencial/carta |
| iniciado_por | varchar(20) | Quién inició | propietario/inquilino |
| resumen | text | Qué se habló | Obligatorio |
| compromiso_fecha | date | Fecha prometida de pago | Nullable. > fecha de la comunicación |
| compromiso_cumplido | boolean | Si el inquilino cumplió | Nullable hasta la fecha prometida |
| activo | boolean | Eliminación lógica | Default: true |
| creado_por | FK → usuarios | Quién registró | Obligatorio |
| creado_en | timestamp | Fecha de registro | Auto. No editable |

#### inventario_inmueble

Acta de entrega o devolución del inmueble. Al salida, el sistema genera automáticamente los ítems del inventario de entrada para comparar estado.

| Campo | Tipo | Descripción | Restricciones |
|---|---|---|---|
| id | integer PK | Identificador | Auto-incremental |
| contrato_id | FK → contratos | Contrato | Obligatorio |
| tipo | varchar(10) | Tipo de acta | entrada/salida |
| fecha | date | Fecha del acta | Obligatorio. ≤ hoy |
| firmado_por_inquilino | boolean | Si el inquilino firmó | Default: false |
| observaciones_generales | text | Estado general del inmueble | Opcional |
| creado_en | timestamp | Fecha de creación | Auto. No editable |

📝 Regla: solo puede haber un inventario de tipo=entrada y uno de tipo=salida por contrato. El sistema lo valida al crear.

#### inventario_items

| Campo | Tipo | Descripción | Restricciones |
|---|---|---|---|
| id | integer PK | Identificador | Auto-incremental |
| inventario_id | FK → inventario_inmueble | Inventario al que pertenece | Obligatorio |
| zona | varchar(30) | Zona del inmueble | sala/cocina/dormitorio_1/dormitorio_2/bano_1/bano_2/lavanderia/terraza/otro |
| elemento | varchar(150) | Elemento evaluado | Obligatorio. Ej: 'Puerta principal', 'Piso de cerámica' |
| estado | varchar(20) | Estado del elemento | excelente/bueno/regular/deteriorado/dañado |
| observacion | text | Detalle del estado | Obligatorio si estado=deteriorado o dañado |
| foto_id | FK → documentos | Foto del elemento | Opcional pero recomendado para dañado/deteriorado |
| activo | boolean | Eliminación lógica | Default: true |

#### recordatorios

Tareas manuales propias, no vinculadas a alertas automáticas. Aparecen en el dashboard separadas visualmente de las alertas del sistema.

| Campo | Tipo | Descripción | Restricciones |
|---|---|---|---|
| id | integer PK | Identificador | Auto-incremental |
| titulo | varchar(150) | Título del recordatorio | Obligatorio |
| descripcion | text | Detalle adicional | Opcional |
| fecha_recordatorio | date | Cuándo aparece | Obligatorio. ≥ hoy al crear |
| hora_recordatorio | time | Hora específica | Opcional |
| entidad_tipo | varchar(30) | Entidad relacionada | propiedad/contrato/oportunidad/litigio/libre |
| entidad_id | integer | ID de la entidad | Nullable si entidad_tipo=libre |
| completado | boolean | Si ya fue atendido | Default: false |
| completado_en | timestamp | Cuándo se marcó completo | Auto al marcar |
| creado_por | FK → usuarios | Quién lo creó | Obligatorio |

### Dominio 10 — Fiscal (1 tabla)

#### declaracion_anual_renta

Resumen anual del IR 1ra categoría. No reemplaza al contador — organiza y calcula la información para entregársela preparada.

| Campo | Tipo | Descripción | Restricciones |
|---|---|---|---|
| id | integer PK | Identificador | Auto-incremental |
| anio_fiscal | integer | Año de la declaración | Único en el sistema. 2020 – año actual |
| total_alquileres_cobrados | decimal | Suma registros_pago confirmados del año (S/) | Auto-calculado |
| deduccion_ficta_20pct | decimal | 20% de deducción SUNAT (S/) | Auto: total × 0.20 |
| renta_neta | decimal | Renta gravable (S/) | Auto: total - deduccion |
| ir_anual_calculado | decimal | IR del año (S/) | Auto: renta_neta × 0.0625 |
| pagos_a_cuenta_realizados | decimal | IR pagado mensualmente (S/) | Auto: SUM gastos categoria=ir_primera_categoria del año |
| diferencia | decimal | Deuda o devolución (S/) | Auto: ir_anual - pagos_a_cuenta. Positivo=deuda, negativo=devolución |
| estado | varchar(20) | Estado de la declaración | borrador/presentada/observada/aceptada |
| fecha_presentacion | date | Cuándo se presentó a SUNAT | Null si borrador |
| creado_en | timestamp | Fecha de generación del resumen | Auto. No editable |

### Dominio 11 — Infraestructura del Sistema (2 tablas)

#### notificaciones_enviadas

Historial de todas las notificaciones enviadas. Permite saber si una alerta fue entregada, cuándo y si falló.

| Campo | Tipo | Descripción | Restricciones |
|---|---|---|---|
| id | integer PK | Identificador | Auto-incremental |
| tipo_alerta | varchar(20) | Nivel de alerta | critica/alta/media/informativa |
| canal | varchar(20) | Canal de envío | whatsapp/push_pwa/email |
| destinatario_id | FK → usuarios | Usuario destinatario | Obligatorio |
| mensaje | text | Contenido enviado | Obligatorio |
| entidad_tipo | varchar(40) | Entidad que originó la alerta | Opcional |
| entidad_id | integer | ID de la entidad | Opcional |
| enviada | boolean | Si se entregó correctamente | Auto |
| enviada_en | timestamp | Fecha y hora de envío | Auto |
| error | text | Error si no se pudo enviar | Null si enviada=true |

#### auditoria

Registro inmutable de todos los cambios en tablas financieras. Implementado como trigger en PostgreSQL — no puede ser evadido desde la aplicación. Solo lectura para todos los roles incluyendo admin.

| Campo | Tipo | Descripción | Restricciones |
|---|---|---|---|
| id | bigint PK | Identificador | Auto-incremental. bigint por volumen esperado |
| tabla | varchar(60) | Tabla modificada | registros_pago/gastos/contratos/garantias/pagos_credito/creditos_hipotecarios/deudas_municipales |
| registro_id | integer | ID del registro modificado | Obligatorio |
| operacion | varchar(10) | Tipo de operación | INSERT/UPDATE/DELETE |
| campo_modificado | varchar(60) | Campo que cambió | Solo para UPDATE. Null para INSERT/DELETE |
| valor_anterior | text | Valor antes del cambio | Null para INSERT |
| valor_nuevo | text | Valor después del cambio | Null para DELETE |
| modificado_por | FK → usuarios | Usuario o bot que hizo el cambio | Obligatorio |
| modificado_en | timestamp | Cuándo ocurrió | Auto. Con timezone |
| ip_origen | varchar(45) | IP desde donde se hizo el cambio | Auto-capturada del request |

### Dominio 12 — Soporte (4 tablas)

#### usuarios

| Campo | Tipo | Descripción | Restricciones |
|---|---|---|---|
| id | integer PK | Identificador | Auto-incremental |
| nombre | varchar(100) | Nombre del usuario | Obligatorio |
| email | varchar(150) | Correo electrónico | Único. Formato email válido |
| rol | varchar(20) | Rol en el sistema | admin/gestor/lectura/bot |
| tipo_acceso | varchar(10) | Tipo de acceso | humano/bot |
| token_api | varchar(200) | Token para bots | Obligatorio si tipo_acceso=bot. Generado automáticamente |
| permisos | json | Ajuste granular dentro del rol | Opcional. Ej: {ver_finanzas: false} |
| activo | boolean | Si puede acceder al sistema | Default: true |

| Rol | Perfil | Puede hacer | No puede hacer |
|---|---|---|---|
| admin | Propietario | Todo sin excepción | — |
| gestor | Ayudante | Registrar pagos, gastos, contratos, documentos, comunicaciones, inventarios | Cambiar parámetros, exportar datos, ver auditoría, gestionar usuarios |
| lectura | Consultor/asesor | Ver cualquier dato del sistema | Crear, editar o eliminar cualquier registro |
| bot | Proceso automático | Insertar propuestas en cola y tareas pendientes vía token | Confirmar sus propias tareas, acceder a SSH, ver auditoría |

#### proveedores_servicio

| Campo | Tipo | Descripción | Restricciones |
|---|---|---|---|
| id | integer PK | Identificador | Auto-incremental |
| nombre | varchar(150) | Nombre de la persona o empresa | Obligatorio |
| tipo | varchar(20) | Tipo | persona/empresa |
| telefono_principal | varchar(20) | Teléfono principal | Obligatorio |
| telefono_alternativo | varchar(20) | Teléfono alternativo | Opcional |
| email | varchar(100) | Correo | Opcional |
| direccion | varchar(200) | Dirección si tiene local | Opcional |
| horario | varchar(100) | Horario de atención | Opcional. Ej: 'Lunes-Sábado 8am-6pm' |
| precio_aproximado | varchar(100) | Referencia de precio | Opcional. Texto libre: 'S/ 80 la visita' |
| calificacion | integer | Valoración personal | 1 – 5. Opcional |
| recomendado_por | varchar(100) | Quién lo recomendó | Opcional |
| notas | text | Observaciones y trabajos anteriores | Opcional |
| activo | boolean | Eliminación lógica | Default: true |
| creado_en | timestamp | Fecha de registro | Auto. No editable |

#### categorias_proveedor

Catálogo editable de categorías y especialidades. Se amplía desde el formulario de proveedores sin salir de la pantalla.

| Campo | Tipo | Descripción | Restricciones |
|---|---|---|---|
| id | integer PK | Identificador | Auto-incremental |
| categoria | varchar(60) | Rama principal | Obligatorio. Ej: Electricidad, Carpintería |
| especialidad | varchar(100) | Especialidad dentro de la categoría | Obligatorio |
| activa | boolean | Si aparece en el selector | Default: true |
| creada_por | FK → usuarios | Quien la creó | Auto. Distingue catálogo base de añadidas por usuario |

#### proveedor_especialidades

Tabla intermedia. Un proveedor puede tener múltiples especialidades de distintas categorías.

| Campo | Tipo | Descripción | Restricciones |
|---|---|---|---|
| id | integer PK | Identificador | Auto-incremental |
| proveedor_id | FK → proveedores_servicio | Proveedor | Obligatorio |
| categoria_id | FK → categorias_proveedor | Especialidad asignada | Obligatorio |

## 4. Resumen del Modelo

| Dominio | Tablas | Tablas incluidas |
|---|---|---|
| 1. Configuración | 1 | parametros_sistema |
| 2. Activos y Contratos | 6 | edificios, propiedades, inquilinos, contratos, addendas_contrato, servicios_propiedad |
| 3. Transacciones Reales | 5 | registros_pago, gastos, garantias, deudas_municipales, pagos_credito |
| 4. Créditos Hipotecarios | 1 | creditos_hipotecarios |
| 5. Legal | 2 | litigios, acciones_litigio |
| 6. Inversiones Futuras | 5 | oportunidades, oportunidad_financiamiento, oportunidad_proyeccion_renta, oportunidad_comparativa_mercado, oportunidad_visitas |
| 7. Documentos y Reportes | 2 | documentos, reportes_generados |
| 8. Contabilidad Automatizada | 3 | recursos_contables_cola, bot_tareas_pendientes, gastos_recurrentes |
| 9. Comunicación e Inventario | 4 | comunicaciones, inventario_inmueble, inventario_items, recordatorios |
| 10. Fiscal | 1 | declaracion_anual_renta |
| 11. Infraestructura | 2 | notificaciones_enviadas, auditoria |
| 12. Soporte | 4 | usuarios, proveedores_servicio, categorias_proveedor, proveedor_especialidades |
| TOTAL | 36 |  |

| Vistas calculadas (sin tabla) | Descripción |
|---|---|
| Plan vs. Real | Varianza entre proyección y datos reales del período |
| Mes en curso | Pagos confirmados + pendientes del mes activo |
| Gastos por edificio | Consolidado de gastos compartidos y prorrateo |
| Impacto de inversión en cartera | Efecto de una nueva compra sobre el flujo libre mensual actual |
