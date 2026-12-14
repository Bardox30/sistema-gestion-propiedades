# SISTEMA DE GESTIÓN DE PROPIEDADES

**Documento 2 — Especificación Funcional**

Reglas de negocio, flujos detallados, validaciones y casos de borde

v1.0 — Mayo 2026

## 1. Reglas de Negocio Globales

Estas reglas aplican a todo el sistema sin excepción. Son restricciones de integridad que el backend valida antes de guardar cualquier dato.

### 1.1 Eliminación de datos

- Ningún registro se elimina físicamente de la base de datos. Toda baja es lógica mediante el campo activo=false.

- Los registros inactivos no aparecen en vistas normales pero sí en búsquedas históricas y en auditoría.

- Solo el rol admin puede desactivar registros. El rol gestor no puede eliminar ni desactivar.

- La tabla auditoria nunca puede tener registros desactivados — es inmutable por diseño.

### 1.2 Auditoría

- Todo INSERT, UPDATE o DELETE en tablas financieras genera automáticamente un registro en auditoria.

- Las tablas auditadas son: registros_pago, gastos, contratos, garantias, pagos_credito, creditos_hipotecarios, deudas_municipales.

- La auditoría se implementa como trigger en PostgreSQL — no puede ser evadida desde la aplicación.

- Ningún rol puede modificar ni eliminar registros de auditoria, incluido el admin.

### 1.3 Fechas y formatos

- Todas las fechas se almacenan en formato ISO 8601 (YYYY-MM-DD).

- Todos los timestamps incluyen timezone (UTC+5 para Perú).

- Todos los montos en soles peruanos (S/) con dos decimales.

- Los porcentajes se almacenan como decimales (0.05 = 5%, no como 5).

### 1.4 Integridad referencial

- No se puede desactivar una propiedad que tiene contratos vigentes o créditos activos.

- No se puede desactivar un inquilino que tiene contratos vigentes o litigios activos.

- No se puede desactivar un edificio que tiene propiedades activas vinculadas.

- No se puede eliminar (desactivar) un contrato que tiene registros_pago confirmados — solo rescindirlo con fecha.

## 2. Reglas por Módulo

### 2.1 Propiedades

| Regla | Detalle |
|---|---|
| Una propiedad, un contrato vigente | No pueden coexistir dos contratos con estado=Vigente para la misma propiedad en el mismo período. El sistema valida solapamiento de fechas al crear un contrato nuevo. |
| Estado automático | El estado de la propiedad (alquilado/vacio) se calcula desde los contratos — no se edita manualmente. Solo los estados ocupado_propio, ocupado_precario, en_remodelacion y en_oferta se asignan manualmente. |
| Código de registro inmutable | El codigo_registro (A00001...) se genera al crear la propiedad y nunca cambia, aunque se renombre la propiedad. |
| Cuota hipotecaria | No se almacena en propiedades. Se lee siempre de creditos_hipotecarios WHERE estado=activo para esa propiedad. Si no hay crédito activo, la cuota es 0. |
| Prorrateo de edificio | Si edificio_id no es null, el campo porcentaje_participacion_edificio es obligatorio y debe ser > 0 y ≤ 1. La suma de participaciones de todas las propiedades del edificio no necesita ser exactamente 1.00 — puede haber propiedades de otros dueños. |

### 2.2 Contratos

| Regla | Detalle |
|---|---|
| Fechas | fecha_vencimiento debe ser posterior a fecha_inicio. El sistema rechaza contratos con fechas solapadas para la misma propiedad. |
| Estado automático | Vigente si fecha_vencimiento > hoy. Vencido si fecha_vencimiento ≤ hoy. Rescindido y Renovado se asignan manualmente. El estado se recalcula en cada consulta — no se almacena como valor fijo. |
| Alquiler pactado | Puede ser diferente al alquiler_base de la propiedad. El alquiler_base es el precio de lista; el alquiler_pactado es lo acordado en ese contrato específico. |
| Generación de registros pendientes | Al crear un contrato, el sistema genera automáticamente registros_pago con estado=pendiente para cada mes desde fecha_inicio hasta fecha_vencimiento. |
| Rescisión anticipada | Al rescindir un contrato, los registros_pago pendientes futuros se marcan como cancelados (no se borran). Los confirmados permanecen intactos. |
| Inquilino con litigio activo | Un inquilino con litigio activo puede firmar un nuevo contrato en otra propiedad — la decisión es del admin. El sistema muestra una advertencia pero no bloquea. |

### 2.3 Pagos de alquiler

| Regla | Detalle |
|---|---|
| Pagos parciales | Pueden existir múltiples registros para el mismo contrato+período. El mes se considera completo cuando SUM(monto_cobrado) ≥ monto_esperado. |
| Pago mayor al esperado | Se acepta. El exceso se registra en observaciones. No se crea crédito automático. El sistema genera una alerta informativa al admin. |
| Pago cero | Si monto_cobrado=0, el sistema pide confirmación explícita antes de guardar ('¿Confirmas que el inquilino no pagó este mes?'). fecha_cobro queda en null. |
| Cálculo de mora | Se cuentan los meses consecutivos más recientes donde SUM(monto_cobrado del período) < monto_esperado. Si el inquilino no pagó enero, pagó febrero, no pagó marzo y abril — su mora es 2 (solo los consecutivos más recientes). |
| Estado del registro | confirmado: pago real verificado. pendiente: mes generado sin pago aún. parcial: hay pago pero incompleto. propuesto: bot lo sugiere, espera aprobación. Solo confirmado cuenta para cálculos de mora y rentabilidad. |
| Mes anterior editable | Los pagos de meses anteriores pueden editarse. Cada edición genera registro en auditoria. |

### 2.4 Garantías

| Regla | Detalle |
|---|---|
| Saldo nunca negativo | El sistema calcula el saldo disponible antes de cada movimiento. Si una aplicación o devolución dejaría el saldo en negativo, se rechaza con mensaje de error. |
| Saldo disponible | SUM(monto de recepciones) - SUM(monto de aplicaciones) - SUM(monto de devoluciones) para ese contrato. |
| Devolucion al cierre | Al registrar la salida del inquilino, el sistema calcula automáticamente la liquidación: deuda pendiente + daños del inventario - garantía disponible. Si el resultado es negativo, se devuelve ese monto. Si es positivo, hay deuda adicional. |

### 2.5 Créditos hipotecarios

| Regla | Detalle |
|---|---|
| Un activo por propiedad | Solo puede existir un crédito con estado=activo por propiedad en cualquier momento. El sistema lo valida al crear. |
| Cálculo automático | Al registrar un pago, el sistema calcula intereses_del_periodo, capital_aplicado y saldo_despues automáticamente usando la TEA del crédito. El usuario solo ingresa fecha y monto_total_pagado. |
| Prepago menor que la cuota | No se permite un pago inferior a la cuota_minima vigente, excepto en el pago_total final. El sistema lo valida. |
| Prepago: reducir plazo | El sistema recalcula cuántas cuotas quedan para llegar a saldo=0 con la cuota_minima actual. |
| Prepago: reducir cuota | El sistema recalcula la nueva cuota_minima con el saldo restante y el plazo original restante. |
| Refinanciamiento | El crédito anterior pasa a estado=refinanciado. El nuevo crédito apunta al anterior con credito_origen_id. La cadena histórica es trazable indefinidamente. |
| Gastos generados | Al registrar cada pago, el sistema crea automáticamente dos registros en gastos: hipoteca_capital e hipoteca_intereses, con los montos calculados y la fecha del pago. |

### 2.6 Gastos

| Regla | Detalle |
|---|---|
| Gastos de edificio | Cuando ambito=edificio, el sistema lee porcentaje_participacion_edificio de propiedades y lo multiplica por monto para calcular monto_proporcional. Este valor se guarda en el momento del registro — si el porcentaje cambia después, los gastos históricos mantienen su valor original. |
| Categoría ir_primera_categoria | Los gastos con esta categoría se suman en declaracion_anual_renta como pagos_a_cuenta_realizados. Nunca deben editarse manualmente — los genera el sistema al calcular el IR del período. |
| Categorías hipoteca | Las categorías hipoteca_capital e hipoteca_intereses solo las crea el sistema al registrar pagos de crédito. No pueden ingresarse manualmente. |
| Gastos recurrentes | El bot genera gastos recurrentes activos al inicio de cada mes. Si confirmacion_automatica=true, se crean directamente en gastos. Si false, van a bot_tareas_pendientes para aprobación del usuario. |

### 2.7 Litigios

| Regla | Detalle |
|---|---|
| Escala de proceso | El tipo_proceso puede avanzar: carta_notarial → conciliacion → demanda_judicial → apelacion. No puede retroceder. |
| Monto recuperado | No puede superar monto_reclamado. Si el juez ordena más, se actualiza monto_reclamado primero. |
| Cierre del litigio | Al cerrar (cerrado_cobrado o cerrado_incobrable), todas las acciones pendientes se marcan como completadas automáticamente. |

### 2.8 Inversiones futuras

| Regla | Detalle |
|---|---|
| Avance de etapa | La etapa avanza en orden: avistada → en_analisis → oferta_realizada → negociando → comprada/descartada. No puede saltar etapas excepto de cualquier estado a descartada. |
| Score | Se calcula solo cuando la oportunidad está en etapa en_analisis o superior y tiene al menos un escenario de financiamiento y una proyección de renta. Antes de eso es null. |
| Al comprar | El sistema crea automáticamente: (1) registro en propiedades, (2) credito_hipotecario si el escenario base es hipotecario, (3) gastos_recurrentes para predial mensual. La oportunidad queda vinculada a la nueva propiedad con propiedad_id. |
| Escenario base | Solo un escenario puede tener es_escenario_base=true por oportunidad. Al marcar uno como base, los demás se actualizan automáticamente a false. |
| Descarte con precio | Si la razón de descarte menciona precio, el sistema sugiere reactivar la oportunidad si en el futuro el precio baja más del 10% según nuevas visitas registradas. |

### 2.9 Recursos contables y bot

| Regla | Detalle |
|---|---|
| Regla de oro | El bot nunca crea registros definitivos sin confirmación humana, excepto gastos_recurrentes con confirmacion_automatica=true. |
| Detección de duplicados | Si un gmail_message_id ya existe en la cola, el bot ignora el correo — evita procesar el mismo correo dos veces. |
| Nivel de confianza | Si confianza_sugerencia ≥ 0.90: el sistema resalta la sugerencia en verde. 0.70-0.89: amarillo. < 0.70: rojo, requiere revisión manual obligatoria. |
| Reintentos | Máximo 3 intentos con 30 minutos entre cada uno. Al tercer fallo, requiere_intervencion=true y aparece alerta de nivel alta en el dashboard. |
| Extracción de extracto BCP | El sistema espera el formato Excel estándar del BCP con columnas: Fecha, Descripción, Cargo, Abono, Saldo. Otros formatos muestran error con instrucciones. |
| Identificación de boletas | El bot cruza el codigo_cliente de servicios_propiedad con el número que aparece en la boleta PDF. Si encuentra coincidencia exacta, confianza = 0.95. |

## 3. Flujos de Trabajo Detallados

### 3.1 Registrar pago de alquiler

#### Pantalla: Contratos → Ficha de contrato → Pestaña Pagos → Registrar pago

| Paso | Detalle |
|---|---|
| 1. El usuario abre el mes a registrar | El sistema muestra: monto esperado, suma de cobros anteriores del mes si hay parciales, fecha del último pago, estado actual del mes. |
| 2. Usuario ingresa los datos | Campos: monto_cobrado (obligatorio, ≥ 0), fecha_cobro (obligatorio si monto > 0), metodo_pago (obligatorio si monto > 0), razon_demora (opcional), observaciones (opcional). |
| 3. Validaciones en tiempo real | monto_cobrado = 0: mostrar confirmación '¿El inquilino no pagó este mes?'. monto_cobrado > monto_esperado pendiente: mostrar advertencia de exceso. fecha_cobro > hoy: rechazar con error. |
| 4. Guardar | Sistema guarda en registros_pago. Estado: confirmado si monto_cobrado > 0, pendiente si monto = 0. |
| 5. Recálculo automático | Sistema recalcula: meses_mora del inquilino, deuda_acumulada, exposicion_neta (deuda - garantía). Si mora cambia de umbral, genera alerta. |
| 6. Gastos de IR | Si es el último pago confirmado del mes para esa propiedad y el mes queda completo, el sistema genera automáticamente el gasto de ir_primera_categoria = monto_total_mes × tasa_ir. |

### 3.2 Crear nuevo contrato

#### Pantalla: Contratos → Nuevo contrato (4 pasos)

| Paso | Detalle |
|---|---|
| Paso 1 — Propiedad | Selector de propiedades con estado vacio, en_oferta u ocupado_precario. Muestra nombre, dirección, alquiler_base y fecha en que quedó libre. Si la propiedad tiene contratos históricos, muestra el último inquilino y cuándo salió. |
| Paso 2 — Inquilino | Búsqueda por DNI. Si existe: muestra nombre, historial de contratos anteriores en el sistema, y si tiene litigios activos (con advertencia visible). Si no existe: formulario de alta con nombre, DNI, teléfono, email. |
| Paso 3 — Términos | Campos: fecha_inicio, fecha_vencimiento, alquiler_pactado, garantia_meses. El sistema muestra en tiempo real: monto de garantía calculado, diferencia vs. alquiler_base si hay, duración del contrato en meses. Opción de subir PDF del contrato firmado. |
| Paso 4 — Confirmación | Resumen completo del contrato. Pregunta: '¿Recibiste el depósito de garantía hoy?' Si sí: ingresa monto recibido (sugiere garantia_monto calculado). Botón Confirmar crea el contrato, genera registros_pago pendientes para cada mes, registra la garantía si aplica, y cambia el estado de la propiedad a alquilado. |

### 3.3 Salida de inquilino

#### Pantalla: Contratos → Ficha de contrato → Botón 'Registrar salida'

| Paso | Detalle |
|---|---|
| 1. Fecha de salida | Usuario ingresa la fecha efectiva de salida. Si es antes del vencimiento: el sistema pregunta si es rescisión voluntaria o desalojo y actualiza el estado del contrato. |
| 2. Inventario de salida | Sistema genera automáticamente el formulario de salida con los mismos ítems del inventario de entrada. Para cada ítem: usuario actualiza el estado y sube foto si hay daño. Si no hubo inventario de entrada, permite crear uno de salida desde cero con advertencia. |
| 3. Liquidación automática | Sistema calcula: alquiler pendiente (meses sin pagar) + valor estimado de daños (campo libre) − garantía disponible = resultado. Positivo: el inquilino debe esa diferencia. Negativo: se devuelve ese monto al inquilino. |
| 4. Procesamiento de garantía | Según el resultado: devolucion total, devolucion parcial + aplicacion_deuda, o solo aplicacion_deuda. El sistema crea los registros en tabla garantias. |
| 5. Cierre | Contrato pasa a estado Rescindido o Vencido según corresponda. Propiedad pasa a estado vacio. Se genera alerta informativa 'Propiedad disponible'. |

### 3.4 Registrar pago hipotecario con prepago

#### Pantalla: Propiedades → Ficha → Pestaña Crédito → Registrar pago

| Paso | Detalle |
|---|---|
| 1. Datos del pago | Usuario ingresa: fecha_pago y monto_total_pagado. El sistema muestra la cuota_minima vigente y el saldo actual para contexto. |
| 2. Clasificación automática | Si monto = cuota_minima: tipo = cuota_regular. Si monto > cuota_minima: tipo = prepago_parcial. Si monto ≥ saldo_pendiente total: tipo = pago_total con confirmación '¿Estás cancelando el crédito completo?' |
| 3. Cálculo automático | Sistema calcula: intereses_del_periodo = saldo_antes × TEM, capital_aplicado = monto - intereses, saldo_despues = saldo_antes - capital_aplicado. Si prepago con modalidad reducir_plazo: calcula nuevo_plazo_restante. Si reducir_cuota: calcula nueva_cuota_minima. |
| 4. Vista previa antes de guardar | Muestra: desglose del pago (capital vs. intereses), nuevo saldo, nuevo plazo o nueva cuota según modalidad, ahorro total acumulado vs. el plan original. |
| 5. Guardar | Registra en pagos_credito, actualiza saldo_pendiente en creditos_hipotecarios, crea dos registros en gastos (hipoteca_capital e hipoteca_intereses). |

### 3.5 Evaluar oportunidad de inversión — flujo completo

| Etapa | Acciones disponibles |
|---|---|
| Avistada | Registrar nombre, dirección, tipo, URL del anuncio, fuente. Solo estos campos son obligatorios en esta etapa. |
| En análisis | Completar datos del inmueble. Crear uno o más escenarios de financiamiento (el sistema calcula cuota, intereses, costo total). Crear proyección de renta (el sistema calcula ROI, yield, payback). Completar análisis de mercado. El sistema calcula el score ponderado. Vista 'Impacto en cartera' disponible: muestra cómo afecta el flujo libre mensual actual. |
| Oferta realizada | Registrar visitas con precio ofertado. Los KPIs se recalculan si cambia el precio negociado. |
| Negociando | Actualizar precio negociado según avance. Comparar escenarios actualizados. |
| Comprada | El sistema crea la propiedad automáticamente, crea el crédito si aplica, genera gastos_recurrentes para predial, vincula el historial de la oportunidad. La oportunidad queda como registro histórico accesible. |
| Descartada | Registrar razón. La oportunidad queda archivada. Si la razón es precio_alto, el sistema la marcará para re-evaluación si aparecen visitas futuras con precio menor. |

### 3.6 Flujo del bot — recursos contables

| Paso | Detalle |
|---|---|
| Escáner Gmail (cada hora) | El bot busca correos no procesados de remitentes en lista blanca (Enel, Calidda, BCP, Interbank, BBVA, Sedapal, Calidda, SUNAT). Si el asunto o el remitente coinciden y hay adjunto PDF o Excel: descarga el adjunto a ruta temporal. |
| Subida manual | El usuario sube cualquier PDF o Excel desde la sección Recursos Contables. El archivo va directamente a la cola con origen=subida_manual. |
| Detección de tipo | El bot lee el contenido del documento. Para boletas: busca el codigo_cliente en servicios_propiedad. Para extractos bancarios: verifica si tiene el formato BCP esperado (columnas Fecha, Descripción, Cargo, Abono, Saldo). Para vouchers: busca montos que coincidan con alquileres esperados del período. |
| Generación de sugerencias | El bot crea registros_sugeridos en JSON con las acciones propuestas: qué tabla, qué campos, qué valores. Calcula confianza_sugerencia según número de coincidencias encontradas. |
| Confirmación del usuario | El usuario ve la cola en Recursos Contables. Para cada item: ve el documento, el tipo detectado, la propiedad sugerida y las acciones propuestas. Puede: Confirmar (ejecuta las acciones), Ajustar (edita los valores antes de confirmar), o Descartar (el documento queda archivado sin crear registros). |
| Error y reintentos | Si el procesamiento falla: registra el error, espera 30 minutos, reintenta. Máximo 3 intentos. Al tercer fallo: requiere_intervencion=true y alerta de nivel alta al admin. |

## 4. Estados Automáticos del Sistema

Ninguno de estos estados se almacena como texto fijo en la base de datos. Se calculan en tiempo real en cada consulta para garantizar que nunca queden desactualizados.

| Entidad | Estado | Condición de cálculo | Acción recomendada |
|---|---|---|---|
| Contrato | Vigente | fecha_vencimiento > hoy | Ninguna |
| Contrato | Vence pronto | 0 < (fecha_vencimiento - hoy) ≤ 90 días | Contactar inquilino para decidir renovación |
| Contrato | Vencido | fecha_vencimiento ≤ hoy | Regularizar: renovar o registrar salida |
| Inquilino | Al día | meses_mora = 0 | Ninguna |
| Inquilino | 1 mes mora | meses_mora = 1 | Contactar inmediatamente |
| Inquilino | 2 meses mora | meses_mora = 2 | Enviar carta notarial |
| Inquilino | 3+ meses mora | meses_mora ≥ 3 | Iniciar conciliación o demanda |
| Propiedad | Alquilado | Tiene contrato vigente | Ninguna |
| Propiedad | Vacío | Sin contrato activo | Activar publicidad |
| Acción litigio | Próxima | 0 < (fecha_limite - hoy) ≤ 3 días | Preparar con urgencia |
| Acción litigio | Vence hoy | fecha_limite = hoy y no completada | Ejecutar hoy |
| Acción litigio | Vencida | fecha_limite < hoy y no completada | Atención crítica |
| Documento | Por vencer | 0 < (fecha_vencimiento - hoy) ≤ 30 días | Renovar el documento |
| Documento | Vencido | fecha_vencimiento < hoy | Obtener versión actualizada |
| Recordatorio | Hoy | fecha_recordatorio = hoy y no completado | Atender |
| Bot tarea | En espera larga | pendiente y creado hace más de 24h | Revisar la cola |
| Crédito | Activo | estado = activo | Seguimiento mensual |
| Crédito | Por cancelar | saldo_pendiente ≤ 3 cuotas de valor | Evaluar cancelación anticipada |

## 5. Sistema de Alertas

### 5.1 Tabla de alertas

| Nivel | Condición | Canal | Frecuencia |
|---|---|---|---|
| Crítica | Mora 3+ meses Y exposicion_neta > 0 (deuda supera garantía) | WhatsApp + Push | Una vez al día mientras persista |
| Crítica | Acción de litigio vencida sin completar | WhatsApp + Push | Diaria |
| Crítica | Cuota hipotecaria del mes sin pagar después del día 10 | WhatsApp + Push | Diaria desde el día 11 |
| Crítica | Documento crítico con vencimiento en ≤ 7 días | WhatsApp + Push | Diaria |
| Crítica | Bot: documento con requiere_intervencion=true | WhatsApp + Push | Una vez al detectarse |
| Alta | Inquilino con 2 meses de mora | WhatsApp + Push | Una vez al detectarse |
| Alta | Contrato vence en ≤ 30 días sin renovación registrada | WhatsApp + Push | Semanal |
| Alta | Acción de litigio vence en ≤ 3 días | WhatsApp + Push | Diaria |
| Alta | Garantía disponible = 0 con deuda pendiente | WhatsApp + Push | Una vez al detectarse |
| Media | Inquilino con 1 mes de mora | Push | Una vez al detectarse |
| Media | Contrato vence en ≤ 90 días | Push | Mensual |
| Media | Propiedad vacía más de 30 días | Push | Semanal |
| Media | Backup no ejecutado en más de 2 días | Push | Diaria |
| Media | Bot tiene ≥ 5 tareas pendientes de confirmación | Push | Una vez al día |
| Media | Documento con vencimiento en ≤ 30 días | Push | Semanal |
| Informativa | Nuevo mes iniciado — recordatorio de registrar pagos | Dashboard | El día 1 de cada mes |
| Informativa | Oportunidad sin actividad por 30 días | Dashboard | Mensual |
| Informativa | Promesa de pago de inquilino vence hoy | Dashboard + Push | El día del compromiso |
| Informativa | Pago mayor al esperado registrado | Dashboard | Al ocurrir |

### 5.2 Comportamiento de las alertas

- Las alertas críticas y altas se envían por WhatsApp solo una vez por evento (no se repiten cada hora). Si el problema persiste al día siguiente, se reenvía al inicio del día.

- El usuario puede silenciar una alerta específica por 7 días desde el dashboard. Pasado ese tiempo, se reactiva si el problema persiste.

- Las alertas no se generan entre las 10 PM y las 7 AM — se acumulan y envían a las 7 AM del día siguiente.

- Si hay más de 3 alertas críticas simultáneas, se envía un WhatsApp consolidado en lugar de mensajes separados.

## 6. Fórmulas de Cálculo

### 6.1 Amortización hipotecaria — sistema francés

| Concepto | Fórmula |
|---|---|
| Tasa Efectiva Mensual | TEM = (1 + TEA)^(1/12) − 1 |
| Cuota mensual fija | C = Monto × [TEM × (1+TEM)^n] / [(1+TEM)^n − 1] |
| Intereses del mes k | I_k = Saldo_{k-1} × TEM |
| Capital del mes k | K_k = C − I_k |
| Saldo tras el mes k | S_k = S_{k-1} − K_k |
| Nuevo plazo tras prepago (reducir_plazo) | n' = ceil(log(C / (C − S_nuevo × TEM)) / log(1 + TEM)) |
| Nueva cuota tras prepago (reducir_cuota) | C' = S_nuevo × [TEM × (1+TEM)^n_restante] / [(1+TEM)^n_restante − 1] |

### 6.2 Estado de mora

| Concepto | Lógica |
|---|---|
| meses_mora | Contar meses consecutivos más recientes donde SUM(monto_cobrado del período) < monto_esperado, contando hacia atrás desde el mes actual. |
| Ejemplo | Ene: no pagó, Feb: pagó, Mar: no pagó, Abr: no pagó. Mora = 2 (solo Mar y Abr, que son los consecutivos más recientes). Ene no cuenta porque Feb interrumpió la racha. |
| Mes actual | Si estamos a día 5 del mes y aún no hay pago: no cuenta como mora todavía. Empieza a contar desde el día 11. |

### 6.3 Rentabilidad mensual por propiedad

| Concepto | Fórmula |
|---|---|
| Ingreso bruto | SUM(monto_cobrado confirmado) del mes para esa propiedad |
| Total gastos | SUM(monto_proporcional) de gastos del mes donde propiedad_id = X |
| IR del mes | ingreso_bruto × tasa_ir (del parámetro vigente ese mes) |
| Beneficio neto | ingreso_bruto − total_gastos − ir_mes |
| Margen neto | beneficio_neto / ingreso_bruto (null si ingreso_bruto = 0) |
| Exposición neta | MAX(0, deuda_acumulada − garantia_disponible) |

### 6.4 Proyección a 36 meses

| Condición | Cálculo |
|---|---|
| Si propiedad ocupada ese mes | ingreso = alquiler_base × (1 + reajuste_anual_pct)^floor(mes_proyeccion/12) |
| Si propiedad vacía ese mes | ingreso = 0, gasto_extra = publicidad_dpto_vacio |
| Costos fijos (siempre) | cuota_activa_credito + predial_mensual |
| Costos variables (si ocupada) | mantenimiento_estimado + (ingreso × tasa_ir) |
| Beneficio del mes | ingreso − costos_fijos − costos_variables − gasto_extra |
| Beneficio total cartera | SUM(beneficio de todas las propiedades del mes) − gastos_admin_fijos |
| Reajuste anual | Default: 0%. Fiel al mercado peruano. Editable por propiedad si se desea. |

### 6.5 Score de oportunidad de inversión

| Criterio | Peso y cálculo |
|---|---|
| ROI neto | 30% — roi_neto de oportunidad_proyeccion_renta, normalizado al rango 0-10 |
| Potencial de revalorización | 25% — potencial_revalorizacion_pct, normalizado |
| Precio vs. mercado | 20% — (precio_m2_zona_promedio - precio_m2_propiedad) / precio_m2_zona_promedio, normalizado |
| Payback inverso | 15% — 1/payback_anios, normalizado (menor payback = mejor score) |
| Asequibilidad de cuota | 10% — 1 - (cuota_mensual / flujo_libre_mensual_actual), normalizado |
| Score final | Suma ponderada normalizada al rango 1.0 – 10.0. Null si falta algún dato necesario. |

### 6.6 Declaración anual IR 1ra categoría

| Concepto | Fórmula |
|---|---|
| Total alquileres cobrados | SUM(monto_cobrado) de registros_pago con estado=confirmado del año fiscal |
| Deducción ficta 20% | total_cobrado × 0.20 (SUNAT permite esta deducción automática) |
| Renta neta de 1ra categoría | total_cobrado − deduccion_ficta |
| IR anual calculado | renta_neta × 0.0625 (equivale exactamente al 5% sobre el bruto) |
| Pagos a cuenta realizados | SUM(monto) de gastos con categoria=ir_primera_categoria del año |
| Diferencia a pagar o devolver | ir_anual_calculado − pagos_a_cuenta_realizados |

## 7. Casos de Borde

| Caso | Comportamiento del sistema |
|---|---|
| Pago mayor al esperado | Se acepta. El exceso se anota en observaciones. No se crea crédito. Alerta informativa al admin. |
| Propiedad sin precio de compra conocido (herencia) | El ROI histórico no se calcula. El valor_mercado_actual sirve como base. El sistema muestra N/A para métricas que requieren precio de compra. |
| Inquilino que paga exactamente la garantía en mora | exposicion_neta = MAX(0, deuda - garantia) = 0. No genera alerta crítica aunque tenga mora. Sí genera la alerta de mora por nivel (1, 2 o 3 meses). |
| Contrato vencido con inquilino que sigue pagando | El sistema acepta pagos en contratos vencidos. El estado es Vencido pero los pagos se registran normalmente. Se mantiene la alerta de contrato vencido para regularizar. |
| Edificio que cambia de administrador | Se actualiza el nombre y teléfono en la tabla edificios. No afecta gastos históricos — el administrador es solo un contacto. |
| Prepago que cancela exactamente el saldo | tipo = pago_total. El crédito pasa a estado=cancelado. El sistema genera alerta informativa 'Crédito cancelado — verificar levantamiento de hipoteca en Registros Públicos'. |
| Bot detecta un correo ambiguo (confianza < 0.70) | Entra a la cola con estado pendiente, confianza en rojo y sin propiedad_sugerida. El usuario debe asignar manualmente la propiedad y el tipo de documento. |
| Dos pagos parciales que juntos superan el monto esperado | El segundo pago se acepta aunque genere exceso. El sistema calcula el exceso = (suma total del período) - monto_esperado y lo muestra en el resumen del mes. |
| Propiedad vendida | El admin desactiva la propiedad (activa=false). Los contratos, pagos y documentos históricos quedan intactos y consultables. Si había crédito activo, el admin debe registrar manualmente el pago_total del crédito antes de desactivar. |
| Mes sin actividad (propietario no registró nada) | Los registros pendientes del mes quedan en estado=pendiente. El sistema genera alerta informativa el día 1 del mes siguiente. El propietario puede registrar el pago con fecha pasada cuando lo haga. |
