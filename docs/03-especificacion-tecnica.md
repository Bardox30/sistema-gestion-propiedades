# SISTEMA DE GESTIÓN DE PROPIEDADES

**Documento 3 — Especificación Técnica**

API REST, lógica del bot, estructura de reportes y seguridad en código

v1.0 — Mayo 2026

## 1. Especificación de la API REST

El backend expone una API REST en FastAPI. Todas las rutas requieren autenticación JWT excepto /auth/login. Los errores siguen el formato estándar: {error: string, detail: string, code: string}.

### 1.1 Autenticación

| Método | Ruta | Descripción | Roles | Body / Params |
|---|---|---|---|---|
| POST | /auth/login | Obtener token JWT | Público | email, password → {access_token, refresh_token, expires_in} |
| POST | /auth/refresh | Renovar token | Público con refresh_token | refresh_token → {access_token, expires_in} |
| POST | /auth/logout | Cerrar sesión | Todos | — (invalida el token en servidor) |

### 1.2 Propiedades

| Método | Ruta | Descripción | Roles | Notas |
|---|---|---|---|---|
| GET | /propiedades | Listar propiedades activas | Todos | Params: distrito, estado, edificio_id, page, per_page. Default: todas activas, orden: codigo_registro ASC |
| GET | /propiedades/{id} | Detalle de propiedad | Todos | Incluye: contrato_activo, credito_activo, kpis_mes_actual, alertas_activas |
| POST | /propiedades | Crear propiedad | admin, gestor | Body: todos los campos de propiedades excepto id, codigo_registro, creada_en (auto) |
| PUT | /propiedades/{id} | Editar propiedad | admin, gestor | No permite editar: codigo_registro, creada_en. Genera auditoría. |
| DELETE | /propiedades/{id} | Desactivar propiedad | admin | Valida que no tenga contratos vigentes ni créditos activos. Soft delete. |
| GET | /propiedades/{id}/historial | Historial financiero mensual | Todos | Params: anio. Retorna array de meses con ingresos, gastos, beneficio_neto. |
| GET | /propiedades/{id}/expediente | Documentos del expediente | Todos | Agrupados por categoria. Incluye alertas de documentos faltantes o vencidos. |
| GET | /propiedades/{id}/kpis | KPIs en tiempo real | Todos | Retorna: mora_actual, deuda_acumulada, exposicion_neta, patrimonio_neto, beneficio_ytd |

### 1.3 Contratos

| Método | Ruta | Descripción | Roles | Notas |
|---|---|---|---|---|
| GET | /contratos | Listar contratos | Todos | Params: estado, propiedad_id, inquilino_id, page. Default: vigentes primero |
| GET | /contratos/{id} | Detalle de contrato | Todos | Incluye: pagos del período actual, saldo garantía, mora actual, comunicaciones recientes |
| POST | /contratos | Crear contrato | admin, gestor | Valida: propiedad sin contrato vigente solapado, DNI válido. Genera registros_pago pendientes automáticamente. |
| PUT | /contratos/{id}/rescindir | Rescindir contrato | admin | Body: fecha_rescision, motivo. Cancela registros_pago futuros. |
| PUT | /contratos/{id}/renovar | Registrar renovación | admin, gestor | Body: nueva fecha_vencimiento, nuevo alquiler_pactado. Cierra el contrato actual y crea uno nuevo. |
| GET | /contratos/{id}/liquidacion | Calcular liquidación de salida | Todos | Retorna: deuda_pendiente, valor_daños, garantia_disponible, resultado_neto. Solo lectura. |
| POST | /contratos/{id}/salida | Registrar salida del inquilino | admin, gestor | Body: fecha_salida, valor_daños, tipo_devolucion_garantia. Ejecuta la liquidación. |

### 1.4 Pagos de alquiler

| Método | Ruta | Descripción | Roles | Notas |
|---|---|---|---|---|
| GET | /pagos | Listar pagos | Todos | Params: contrato_id, propiedad_id, anio, mes, estado_registro |
| POST | /pagos | Registrar pago | admin, gestor | Body: contrato_id, periodo_anio, periodo_mes, monto_cobrado, fecha_cobro, metodo_pago, razon_demora, observaciones. Recalcula mora automáticamente. |
| PUT | /pagos/{id} | Editar pago confirmado | admin | Solo admin. Genera auditoría obligatoriamente. No permite cambiar contrato_id ni período. |
| GET | /pagos/mora-cartera | Estado de mora de toda la cartera | Todos | Retorna: array de propiedades con su nivel de mora actual. Para el dashboard. |

### 1.5 Gastos

| Método | Ruta | Descripción | Roles | Notas |
|---|---|---|---|---|
| GET | /gastos | Listar gastos | Todos | Params: propiedad_id, categoria, anio, mes, ambito, page |
| POST | /gastos | Registrar gasto | admin, gestor | Body: propiedad_id, periodo, fecha_gasto, ambito, categoria, concepto, monto. Si ambito=edificio: calcula monto_proporcional automáticamente. |
| PUT | /gastos/{id} | Editar gasto | admin | Genera auditoría. No permite cambiar categoria si es hipoteca_capital, hipoteca_intereses o ir_primera_categoria (solo el sistema las crea). |
| DELETE | /gastos/{id} | Desactivar gasto | admin | Soft delete. Genera auditoría. |
| GET | /gastos/resumen-mes | Resumen por categoría del mes | Todos | Params: anio, mes, propiedad_id (opcional). Para el flujo de caja. |

### 1.6 Créditos hipotecarios

| Método | Ruta | Descripción | Roles | Notas |
|---|---|---|---|---|
| GET | /creditos | Listar créditos activos | Todos | Incluye: saldo_pendiente, cuota_minima, meses_restantes_estimados, ahorro_acumulado_prepagos |
| GET | /creditos/{id} | Detalle del crédito | Todos | Incluye: historial de pagos, proyección de pagos futuros con cuota actual, comparativa vs. plan original |
| POST | /creditos | Crear crédito | admin | Valida que la propiedad no tenga ya un crédito activo. Calcula cuota_minima automáticamente. |
| POST | /creditos/{id}/pagos | Registrar pago al banco | admin, gestor | Body: fecha_pago, monto_total_pagado. Sistema calcula todo lo demás. Crea gastos hipoteca automáticamente. |
| POST | /creditos/{id}/refinanciar | Registrar refinanciamiento | admin | Body: datos del nuevo crédito. Cierra el actual (estado=refinanciado) y crea el nuevo. |

### 1.7 Documentos

| Método | Ruta | Descripción | Roles | Notas |
|---|---|---|---|---|
| GET | /documentos | Listar documentos | Todos | Params: entidad_tipo, entidad_id, tipo_documento, origen |
| POST | /documentos/upload | Subir documento | admin, gestor | Multipart form: archivo + metadatos. Máx 10MB. Formatos: pdf, jpg, png, webp, xlsx. |
| GET | /documentos/{id}/download | Descargar documento | Todos | Sirve el archivo desde el servidor — nunca la ruta directa. Requiere sesión activa. |
| PUT | /documentos/{id} | Editar metadatos | admin, gestor | Solo metadatos (descripcion, fecha_documento, fecha_vencimiento, tipo_documento). No el archivo. |
| DELETE | /documentos/{id} | Desactivar documento | admin | Soft delete. El archivo físico no se elimina del servidor. |

### 1.8 Inversiones — oportunidades

| Método | Ruta | Descripción | Roles | Notas |
|---|---|---|---|---|
| GET | /oportunidades | Listar oportunidades | Todos | Params: etapa, distrito. Default: todas activas excepto descartadas. Ordenadas por score DESC. |
| GET | /oportunidades/{id} | Detalle de oportunidad | Todos | Incluye: todos los escenarios, proyección de renta, análisis mercado, visitas, impacto en cartera |
| POST | /oportunidades | Crear oportunidad | admin, gestor | Mínimo: nombre_referencia, direccion, distrito, etapa=avistada, fecha_avistada |
| PUT | /oportunidades/{id}/avanzar-etapa | Avanzar etapa | admin | Valida requisitos de la siguiente etapa antes de avanzar. No permite saltar etapas. |
| POST | /oportunidades/{id}/descartar | Descartar oportunidad | admin | Body: razon_descarte. Cambia etapa a descartada. |
| POST | /oportunidades/{id}/comprar | Confirmar compra | admin | Crea propiedad, crédito y gastos_recurrentes automáticamente. Vincula oportunidad. |
| POST | /oportunidades/{id}/financiamiento | Agregar escenario de financiamiento | admin, gestor | Calcula cuota, intereses y costo_total automáticamente. |
| GET | /oportunidades/{id}/impacto-cartera | Impacto en flujo libre actual | Todos | Compara flujo libre actual vs. proyectado si se compra con el escenario base. |

### 1.9 Finanzas y reportes

| Método | Ruta | Descripción | Roles | Notas |
|---|---|---|---|---|
| GET | /finanzas/flujo-caja | Flujo de caja del período | Todos | Params: anio, mes (o rango desde-hasta). Retorna: ingresos por categoría, egresos por categoría, resultado_neto, saldo_inicial, saldo_final. |
| GET | /finanzas/plan-vs-real | Comparativa proyección vs. real | Todos | Params: anio, mes. Retorna varianzas por categoría. Filas con varianza > 20% marcadas. |
| GET | /finanzas/cartera-kpis | KPIs consolidados de toda la cartera | Todos | Ingreso bruto total, beneficio neto total, tasa de ocupación, deuda total, patrimonio total. |
| GET | /finanzas/proyeccion | Motor de proyección a 36 meses | Todos | Params: desde (fecha inicio, default: hoy). Retorna array de 36 meses con ingresos, egresos y beneficio por propiedad y total. |
| GET | /declaracion-anual/{anio} | Resumen fiscal del año | admin | Calcula o retorna el resumen existente. Genera si no existe. |
| POST | /reportes/generar | Solicitar generación de PDF | admin, gestor | Body: tipo_reporte, parametros. El PDF se genera en background. Retorna: reporte_id. |
| GET | /reportes/{id}/status | Estado de generación del PDF | Todos | Retorna: generando/listo/error. Cuando listo: incluye URL de descarga. |
| GET | /reportes/{id}/download | Descargar reporte PDF | Todos | Requiere sesión activa. Marca el reporte como descargado. |

### 1.10 Recursos contables y bot

| Método | Ruta | Descripción | Roles | Notas |
|---|---|---|---|---|
| GET | /contabilidad/cola | Ver cola de documentos pendientes | admin, gestor | Params: estado (default: pendiente). Ordenados por creado_en DESC. |
| POST | /contabilidad/subir | Subir documento manualmente a la cola | admin, gestor | Multipart: archivo. Va a recursos_contables_cola con origen=subida_manual. |
| POST | /contabilidad/cola/{id}/confirmar | Confirmar sugerencias del bot | admin, gestor | Ejecuta las acciones de registros_sugeridos. Genera los registros definitivos. |
| POST | /contabilidad/cola/{id}/ajustar | Editar sugerencias antes de confirmar | admin, gestor | Body: registros_modificados. Reemplaza registros_sugeridos y ejecuta. |
| POST | /contabilidad/cola/{id}/descartar | Descartar sin crear registros | admin, gestor | El documento queda archivado. No se crean registros. |
| GET | /contabilidad/tareas | Ver tareas pendientes del bot | admin, gestor | Params: estado (default: pendiente). Para la bandeja del dashboard. |
| POST | /contabilidad/tareas/{id}/confirmar | Confirmar tarea del bot | admin, gestor | Ejecuta la acción de datos_propuestos. |
| GET | /contabilidad/bot/config | Ver configuración del bot | admin | Remitentes en lista blanca, palabras clave, horario. |
| PUT | /contabilidad/bot/config | Actualizar configuración del bot | admin | Body: remitentes, keywords, hora_escaneo. |

### 1.11 Exportación para interoperabilidad

| Método | Ruta | Descripción | Roles | Notas |
|---|---|---|---|---|
| GET | /export/ingresos | Exportar ingresos del período | admin | Params: desde, hasta, formato (json/csv). Incluye: categoria_financiera, fuente_patrimonio, codigo_propiedad. |
| GET | /export/egresos | Exportar egresos del período | admin | Params: desde, hasta, formato. Excluye hipoteca_capital (no es gasto real). |
| GET | /export/flujo-caja | Exportar flujo de caja anual | admin | Params: anio, formato. Mensual, solo datos reales. |
| GET | /export/propiedades | Exportar catálogo de propiedades | admin | Incluye: codigo_registro, estado, alquiler_base, valor_mercado, patrimonio_neto. |
| GET | /export/patrimonio-neto | Exportar patrimonio neto | admin | Params: fecha. Valor de mercado menos deuda hipotecaria por propiedad. |
| GET | /schema.json | Esquema de exportación | Público | Describe todas las categorías financieras, campos y formatos para sistemas receptores. |

## 2. Lógica del Bot — Detección de Documentos

### 2.1 Escáner de Gmail

#### Configuración

- El bot escanea la bandeja de la cuenta Gmail configurada cada 60 minutos.

- Solo procesa correos no leídos con adjuntos PDF o Excel.

- Lista blanca de remitentes (configurable desde admin): Enel Distribución Perú, Luz del Sur, Calidda, Sedapal, BCP, Interbank, BBVA Continental, Scotiabank, SUNAT, más los que el admin agregue.

- Si el remitente no está en lista blanca pero el asunto contiene palabras clave (boleta, recibo, voucher, comprobante, estado de cuenta, transferencia), se procesa con confianza reducida.

- El campo gmail_message_id se verifica antes de procesar — si ya existe en la cola, se ignora el correo.

### 2.2 Identificación de tipo de documento

| Tipo detectado | Lógica de detección |
|---|---|
| boleta_servicio | Contiene el texto 'boleta', 'recibo de consumo' o 'factura de servicio' Y tiene un número de suministro o código de cliente. El bot cruza ese código con servicios_propiedad.codigo_cliente. Si hay coincidencia exacta: confianza = 0.95. |
| extracto_bancario | Es un archivo Excel (.xlsx) con las columnas exactas: Fecha, Descripción, Cargo, Abono, Saldo (formato estándar BCP). El bot lee cada fila de Abono y cruza los montos con registros_pago pendientes del período, tolerando diferencia de ±1% por redondeos. |
| voucher_pago | PDF con las palabras 'operación', 'transferencia', 'número de operación' o 'comprobante de pago'. El bot extrae el monto y la fecha e intenta cruzarlos con registros_pago pendientes. |
| factura | Contiene 'RUC', 'factura electrónica' o 'nota de venta'. No se intenta vincular automáticamente a un pago de alquiler — se sugiere como gasto con categoría=otros para que el usuario la categorice. |
| otro | No encaja en ningún patrón anterior. Confianza = 0.20. El usuario debe clasificarlo manualmente. |

### 2.3 Cálculo del nivel de confianza

| Condición | Ajuste de confianza |
|---|---|
| Código de cliente coincide exactamente con servicios_propiedad | Base: 0.95 |
| Monto coincide exactamente con monto_esperado de registros_pago | +0.00 (ya alta) |
| Monto coincide dentro de ±1% | Base: 0.80 |
| Período del documento coincide con mes actual o anterior | +0.05 |
| Remitente está en lista blanca | +0.05 |
| Remitente no está en lista blanca pero asunto tiene palabras clave | -0.20 |
| No se encontró coincidencia con ninguna propiedad | 0.10 (requiere asignación manual) |
| Formato inesperado o documento ilegible | 0.05 (error, requiere intervención) |

### 2.4 Formato del extracto bancario BCP

El bot espera el formato Excel estándar exportado desde la banca por internet del BCP. Si el formato no coincide, el documento va a la cola con tipo=otro y error describiendo el problema.

| Columna esperada | Descripción |
|---|---|
| Fecha | Formato DD/MM/YYYY o DD-MM-YYYY. El bot normaliza ambos. |
| Descripción | Texto libre con descripción de la operación. El bot busca nombres de inquilinos o conceptos de servicios. |
| Cargo | Monto de egreso. Puede estar vacío si es un abono. |
| Abono | Monto de ingreso. El bot cruza estos con registros_pago pendientes. |
| Saldo | Saldo después de la operación. Solo informativo — el bot no lo usa para vincular. |

## 3. Estructura de los Reportes PDF

Los reportes se generan con WeasyPrint desde plantillas HTML+CSS. Todos incluyen: encabezado con fecha de generación, nombre del propietario, número de página, y pie de página con marca de confidencialidad.

### 3.1 Resumen mensual

#### Uso: consulta propia rápida — imprimir o leer en PDF sin abrir el sistema

| Sección | Contenido |
|---|---|
| 1. Encabezado | Mes y año, fecha de generación, total de propiedades activas |
| 2. KPIs del mes | Ingreso bruto total, total gastos, beneficio neto, margen promedio, tasa de ocupación. En recuadros destacados. |
| 3. Estado por propiedad | Tabla: propiedad, inquilino, alquiler cobrado, gastos del mes, beneficio neto, estado de mora. Semáforo de color por fila. |
| 4. Alertas activas | Lista de alertas del sistema ordenadas por nivel. Solo las que requieren acción. |
| 5. Flujo de caja | Tabla de ingresos y egresos del mes por categoría. Saldo inicial, resultado neto, saldo final. |
| 6. Próximas acciones | Los 5 eventos más importantes del mes siguiente: vencimientos, audiencias, pagos. |

### 3.2 Estado de cuenta por inquilino

#### Uso: enviar al inquilino o conservar en el expediente

| Sección | Contenido |
|---|---|
| 1. Datos del contrato | Propiedad, período del contrato, alquiler pactado, garantía |
| 2. Historial de pagos | Tabla mes a mes: monto esperado, monto cobrado, fecha de pago, método, estado. 12 meses o duración del contrato si es menor. |
| 3. Resumen de garantía | Monto recibido, aplicaciones realizadas, saldo disponible |
| 4. Situación actual | Meses en mora (si aplica), deuda acumulada, exposición neta |
| 5. Comunicaciones relevantes | Últimas 3 comunicaciones registradas con fecha y resumen |

### 3.3 Informe de cartera completa

#### Uso: presentar a asesor financiero o banco — visión patrimonial total

| Sección | Contenido |
|---|---|
| 1. Resumen ejecutivo | Total propiedades, valor de cartera, deuda hipotecaria total, patrimonio neto total, ingreso bruto anual, beneficio neto anual |
| 2. Detalle por propiedad | Para cada propiedad: valor de mercado, deuda hipotecaria, patrimonio neto, alquiler mensual, ROI bruto, ROI neto, estado actual |
| 3. Análisis de rentabilidad | Ranking de propiedades por ROI neto. Gráfico de barras comparativo. |
| 4. Proyección patrimonial | Evolución estimada del patrimonio neto total a 5 años (con revalorización 0% y con estimación de mercado) |
| 5. Deudas pendientes | Hipotecas: saldo, plazo restante, cuota. Deudas municipales: saldo, estado fraccionamiento. |
| 6. Flujo de caja anual | Los últimos 12 meses con gráfico de línea de beneficio neto mensual |

### 3.4 Proyección de inversión

#### Uso: presentar al banco para solicitar hipoteca o a un asesor para evaluar la compra

| Sección | Contenido |
|---|---|
| 1. Resumen de la oportunidad | Dirección, tipo, área, precio de venta, precio negociado, precio/m² vs. mercado |
| 2. Comparativa de escenarios | Tabla comparativa de todos los escenarios: modalidad, cuota inicial, cuota mensual, total intereses, costo total. El escenario base resaltado. |
| 3. Proyección de rentabilidad | Para el escenario base: alquiler estimado, vacancia, costos, beneficio neto mensual/anual, ROI bruto, ROI neto, payback en años |
| 4. Análisis de mercado | Precio/m² de la propiedad vs. rango de mercado de la zona. Fuente y fecha. Potencial de revalorización. |
| 5. Proyección de valor a 5 y 10 años | Valor estimado de la propiedad vs. deuda hipotecaria restante vs. patrimonio neto en cada año |
| 6. Impacto en cartera actual | Flujo libre actual vs. flujo libre proyectado si se compra. Indica si la compra es financieramente sostenible. |
| 7. Score de decisión | Score 1-10 con desglose por criterio y ponderación |

### 3.5 Declaración anual SUNAT

#### Uso: entregar al contador con toda la información preparada

| Sección | Contenido |
|---|---|
| 1. Resumen del año fiscal | Año, total de propiedades que generaron renta, período de declaración |
| 2. Detalle de ingresos por propiedad | Tabla: propiedad, meses alquilados, total cobrado en el año |
| 3. Cálculo del IR | Total alquileres, deducción ficta 20%, renta neta, IR anual calculado (6.25% de renta neta) |
| 4. Pagos a cuenta realizados | Mes a mes: monto pagado como IR. Total anual. |
| 5. Resultado | Diferencia: IR anual calculado menos pagos a cuenta. Si positivo: monto a pagar. Si negativo: devolución. |
| 6. Nota legal | Texto estándar: 'Este documento es un resumen informativo. La declaración oficial debe ser presentada por un contador habilitado a través del portal de SUNAT.' |

## 4. Especificación de Pantallas

### 4.1 Dashboard

| Elemento | Especificación |
|---|---|
| KPIs superiores | 4 tarjetas: Ingreso bruto del mes actual (suma registros_pago confirmados), Beneficio neto del mes (ingresos - gastos - IR), Ocupación (propiedades alquiladas / total activas × 100), Deuda total cartera (suma exposicion_neta de todas las propiedades). Se actualizan en tiempo real. |
| Zona de alertas | Ordenadas: críticas → altas → medias → informativas. Cada alerta tiene: ícono de nivel, descripción, nombre de la propiedad/entidad afectada, días desde que se generó, y botón 'Ver' que navega directamente a la entidad. El admin puede silenciar por 7 días desde aquí. |
| Mis recordatorios de hoy | Lista separada visualmente de las alertas. Solo los recordatorios con fecha_recordatorio = hoy y completado = false. Botón 'Marcar como hecho' en cada uno. |
| Estado de propiedades | Una fila por propiedad activa. Color: verde (al día), amarillo (mora 1-2 meses o contrato por vencer), rojo (mora 3+ meses o litigio activo), gris (vacía). Click navega a la ficha de la propiedad. |
| Próximas acciones | Las 5 más urgentes del sistema considerando: acciones de litigio, vencimientos de contratos, pagos hipotecarios pendientes, recordatorios. Con fecha límite y días restantes. |
| Gráfico de flujo de caja | Barras agrupadas por mes. Últimos 6 meses: barras sólidas (datos reales). Mes actual: barra partida (confirmado en color sólido, pendiente en rayado). Próximos 6 meses: barras translúcidas (proyección). Línea de beneficio neto superpuesta. |
| Bandeja del bot | Solo visible si hay tareas en bot_tareas_pendientes con estado=pendiente. Muestra un contador y botón 'Revisar' que navega a Recursos Contables. |

### 4.2 Ficha de propiedad — 5 pestañas

| Pestaña | Contenido y comportamiento |
|---|---|
| Resumen | Datos del inmueble (nombre, tipo, dirección, metraje, año construcción, legalización). Estado actual con semáforo. Inquilino activo: nombre, DNI, teléfono, meses en mora, fecha de vencimiento del contrato, días restantes. KPIs del mes: ingreso bruto, gastos, beneficio neto, margen. Si hay crédito activo: saldo pendiente y próxima cuota. |
| Historial | Selector de año. Tabla mensual: mes, alquiler cobrado, gastos totales, beneficio neto, margen, estado de pago (ícono). Fila del mes actual con barra de progreso si hay pagos parciales. Totales anuales al pie. Exportar a CSV disponible. |
| Crédito | Solo si tiene credito con estado=activo. Sección superior: saldo pendiente, cuota mínima actual, meses restantes estimados, plazo original vs. actual, ahorro total generado por prepagos (en meses y en S/). Botón 'Registrar pago'. Historial de pagos: tabla con fecha, monto, desglose capital/intereses, saldo resultante, tipo (regular/prepago). |
| Expediente | Archivador organizado por categorías: Titularidad, Crédito hipotecario, Contrato actual, Servicios básicos, Mantenimiento, Municipalidad, Litigios. En cada categoría: lista de documentos con nombre, fecha, versión, y estado (ícono de alerta si por vencer o faltante crítico). Botón 'Subir documento' en cada categoría. Documentos críticos faltantes resaltados en rojo. |
| Servicios | Tabla de servicios registrados: tipo, proveedor, código de cliente, titular, quién paga, tope del inquilino. Botón 'Agregar servicio'. Si el bot ha procesado boletas de este servicio: muestra la última boleta procesada con fecha y monto. |

### 4.3 Módulo de Recursos Contables

| Sub-vista | Contenido |
|---|---|
| Bandeja de entrada | Lista de documentos en cola con estado=pendiente. Por cada item: miniatura o ícono del tipo de archivo, nombre del archivo, origen (Gmail/Manual), tipo detectado (boleta/extracto/voucher/otro), propiedad sugerida, nivel de confianza (verde/amarillo/rojo), fecha de llegada. Botones: Ver documento (abre en modal), Confirmar, Ajustar, Descartar. Si requiere_intervencion=true: banner rojo 'Requiere revisión manual'. |
| Modal de confirmación | Al hacer clic en 'Ver documento': panel izquierdo con el PDF o Excel visualizado. Panel derecho con las acciones sugeridas en detalle (qué campos se crearían, con qué valores). El usuario puede editar los valores antes de confirmar. Selector de propiedad si la sugerencia tiene baja confianza. |
| Documentos procesados | Historial de todos los documentos con estado=confirmado o descartado. Filtros por origen, tipo, propiedad, mes. Cada item muestra la acción que se ejecutó. |
| Configuración del bot | Lista blanca de remitentes: agregar/quitar emails. Palabras clave en asunto: agregar/quitar. Horario de escaneo de Gmail (default: cada 60 minutos). Botón 'Ejecutar escaneo ahora' para pruebas. |

### 4.4 Vista Plan vs. Real

Accesible desde Finanzas → Plan vs. Real. Selector de período: mes específico o acumulado del año.

| Sección | Contenido |
|---|---|
| Tabla de varianzas | Filas: categorías de ingreso y egreso. Columnas: Proyectado, Real, Varianza (S/), Varianza (%). Filas con varianza > 20% resaltadas en amarillo. Si varianza > 50%: rojo. Separador visual entre ingresos y egresos. Total de beneficio neto al final. |
| Detalle por propiedad | Tabla secundaria expandible. Para cada propiedad: ingreso proyectado vs. real, diferencia. Permite identificar qué propiedad está causando la varianza. |
| Nota sobre proyección | El sistema muestra la fecha en que se generó la proyección que se está comparando, para contexto. |

### 4.5 Comparador de oportunidades

Accesible desde Inversiones → Comparador. El usuario selecciona 2 o 3 oportunidades en análisis o negociando.

| Fila comparativa | Dato mostrado |
|---|---|
| Precio negociado | S/ por propiedad |
| Precio/m² | S/ y comparativa vs. mercado de la zona |
| Cuota mensual (escenario base) | S/ |
| Alquiler estimado | S/ |
| ROI bruto | % anual |
| ROI neto | % anual |
| Payback | Años |
| Valor estimado 5 años | S/ |
| Score de decisión | 1 – 10 con barra visual |
| Impacto en flujo libre | S/ de variación mensual si se compra |
| Recomendación | El sistema resalta la propiedad con mayor score y menor impacto negativo en el flujo |

## 5. Seguridad a Nivel de Código

### 5.1 Autenticación y sesiones

- JWT con algoritmo HS256. Payload: user_id, rol, tipo_acceso, iat, exp.

- Access token: expiración 1 hora. Refresh token: 7 días. Los refresh tokens se almacenan en la base de datos con hash SHA-256 — si se filtra uno, no es usable directamente.

- Al revocar sesión (logout): el refresh token se elimina de la base de datos. El access token sigue siendo válido hasta que expire (máximo 1 hora).

- El token del bot (token_api) es un UUID v4 almacenado con hash bcrypt. Solo se muestra en texto plano una vez al crearlo.

### 5.2 Autorización por endpoint

- Cada endpoint declara explícitamente qué roles pueden accederlo (decorador en FastAPI).

- El middleware verifica el rol del token antes de ejecutar cualquier lógica de negocio.

- Los endpoints de exportación solo están disponibles para el rol admin — nunca para gestor, lectura ni bot.

- Los endpoints de auditoría son de solo lectura y solo accesibles para admin.

- El bot solo puede acceder a: POST /contabilidad/cola (crear items), GET /contabilidad/tareas (ver sus propias tareas), POST /notificaciones/enviar (enviar alertas configuradas).

### 5.3 Protección de datos en tránsito y reposo

- Toda comunicación entre cliente y servidor usa HTTPS (TLS 1.2 mínimo, preferido TLS 1.3).

- Las contraseñas de usuarios se almacenan con bcrypt (factor de coste 12).

- Los archivos físicos del expediente nunca se sirven directamente por Nginx — siempre pasan por el backend que verifica la sesión antes de servir el archivo.

- Los backups se cifran con GPG (AES-256) antes de salir del servidor.

### 5.4 Límites y protección contra abuso

- Rate limiting en /auth/login: máximo 5 intentos por IP en 15 minutos. El sexto intento bloquea la IP por 15 minutos adicionales.

- Rate limiting general: 200 requests por minuto por usuario autenticado.

- Tamaño máximo de archivos: 10 MB por documento. El backend lo valida antes de procesarlo.

- Validación de tipos de archivo: solo pdf, jpg, png, webp, xlsx. Verificado por magic bytes, no por extensión.

### 5.5 Seguridad de los reportes PDF

- Cada reporte PDF incluye en el pie de página: usuario que lo generó, fecha y hora de generación.

- Los reportes generados quedan registrados en reportes_generados con el usuario y timestamp.

- El rol lectura puede descargar reportes generados por otros usuarios — pero no generar nuevos.

- No hay marca de agua dinámica en los PDFs (sería excesivo para uso personal), pero el pie de página identifica el origen.

## 6. Infraestructura de Notificaciones

### 6.1 WhatsApp Business API

- Se usa la API oficial de Meta (WhatsApp Business Platform) o Twilio como alternativa más simple.

- El número de WhatsApp del sistema es diferente al personal del propietario — es un número de negocio registrado.

- Las alertas críticas y altas se envían como mensajes de texto plano con formato: [NIVEL] Propiedad: X — Descripción de la alerta — Ver en: URL_del_sistema.

- Si el envío falla (número no disponible, límite de API): el error se registra en notificaciones_enviadas.error y se reintenta en 30 minutos.

- Límite de la API gratuita de Meta: 1000 conversaciones por mes. Para uso personal con 2-3 usuarios es más que suficiente.

### 6.2 Push PWA

- Se usa la Web Push API estándar con la librería pywebpush en el backend.

- El usuario debe aceptar las notificaciones la primera vez que abre la app (prompt del navegador).

- Las notificaciones push funcionan en Android (Chrome) e iOS (Safari 16.4+) y en desktop.

- Si el dispositivo no tiene conexión cuando llega la notificación, el navegador la entrega cuando recupere conectividad.

- Los service workers manejan las notificaciones push — parte del código React de la PWA.

### 6.3 Resumen de horarios del sistema

| Tarea automática | Horario |
|---|---|
| Escaneo de Gmail | Cada 60 minutos, las 24 horas |
| Generación de gastos recurrentes | Día 1 de cada mes a las 6:00 AM |
| Cálculo de estados automáticos | En tiempo real en cada consulta — no hay tarea programada |
| Evaluación de alertas | Cada 30 minutos |
| Envío de notificaciones | Inmediato al detectar la alerta, excepto entre 10 PM y 7 AM |
| Resumen diario de alertas | 7:00 AM todos los días (incluye alertas acumuladas de la noche) |
| Backup de base de datos | 2:00 AM todos los días |
| Verificación de integridad del backup | Domingos a las 3:00 AM — descarga, descifra y verifica el último backup |
| Renovación automática SSL | Cada 60 días (Let's Encrypt caduca a los 90) |
