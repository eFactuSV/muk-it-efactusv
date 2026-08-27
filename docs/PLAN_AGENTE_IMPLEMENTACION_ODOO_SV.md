# Plan: agente de implementacion Odoo para El Salvador

## Objetivo

Crear un proceso de onboarding para clientes SaaS que convierta una entrevista
funcional guiada en una configuracion verificable de Odoo 18. El agente debe
proponer, simular, pedir aprobacion y ejecutar la configuracion sin exigir que el
usuario final conozca la terminologia tecnica de Odoo.

El primer E2E se ejecutara localmente con OdooClaw Light 1.2B en Ollama. La
creacion de la base limpia comienza solamente despues de aprobar el alcance y la
matriz de modulos de este documento.

## Estado inicial verificado

- Ollama 0.32.15 esta disponible en `127.0.0.1:11434`.
- Modelo instalado: `hf.co/nicolasramos/odooclaw-light-1.2b-ft:latest`.
- Alias local para pruebas: `odooclaw-light`.
- Modelo: LFM2 de 1.17B parametros, Q4_K_M, contexto declarado de 128k y soporte
  de herramientas.
- Prueba oficial `bench_conversacion_real.py`: 18/20 (90%).
- Fallos observados: seleccion incorrecta para facturas pendientes y ausencia de
  herramienta para una consulta ambigua de saldo.
- Conclusion: apto para el E2E controlado; toda escritura sensible debe usar
  vista previa y aprobacion.

## Arquitectura propuesta

1. **Entrevista funcional**: recopila hechos, archivos y decisiones pendientes.
2. **Blueprint versionado**: convierte respuestas en JSON declarativo, sin
   modificar Odoo.
3. **Planificador**: resuelve modulos, dependencias, maestros y orden de carga.
4. **Validador**: detecta inconsistencias fiscales, contables y logisticas.
5. **Ejecutor MCP**: aplica operaciones idempotentes con permisos del usuario.
6. **Reconciliador**: compara blueprint contra la base y reporta diferencias.
7. **Evidencia E2E**: conserva entradas, aprobaciones, resultados y rollback.

Ruta local inicial:

`Usuario -> Odoo/OdooClaw -> Ollama -> OdooClaw Light -> MCP -> ORM de Odoo`

OdooClaw es la ruta recomendada para el primer E2E porque ya soporta Ollama,
seleccion de herramientas y controles de operaciones destructivas. El proveedor
OpenAI incluido actualmente en `muk_ai` usa la URL de OpenAI fijada en el
adaptador; conectarlo directamente a Ollama requiere una mejora separada para
configurar el endpoint y comprobar compatibilidad con Responses API.

## Principios de operacion segura

- No instalar modulos ni escribir maestros mientras la entrevista este
  incompleta.
- Diferenciar siempre `propuesta`, `simulacion`, `aprobado` y `aplicado`.
- Mostrar un resumen de cambios antes de cada lote.
- Exigir aprobacion humana para: plan contable, impuestos, diarios, inventario
  inicial, costos, saldos iniciales, permisos, DTE y activacion de produccion.
- Usar claves externas y operaciones idempotentes para que reintentar no duplique
  contactos, productos, ubicaciones ni cuentas.
- Respetar ACL, reglas de registro, compania activa y companias permitidas.
- No borrar datos para corregir una importacion; revertir el lote o archivar.
- Mantener credenciales de Hacienda, firmador, correo y API fuera del prompt y
  fuera del repositorio.
- Registrar usuario, fecha, blueprint, herramienta, argumentos, resultado y
  aprobacion de cada cambio.
- Ejecutar DTE primero en ambiente de pruebas y pasar a produccion mediante una
  lista de verificacion firmada.

## Entrevista funcional senior

El asistente debe usar lenguaje empresarial, explicar por que pregunta y omitir
ramas que no correspondan. Las respuestas deben admitir `no aplica`, `no lo se`
y carga de archivo. Cuando falte una decision, el agente recomienda una opcion,
pero no la convierte en hecho sin confirmacion.

### 1. Empresa, alcance y salida en vivo

1. ¿Cual es la razon social, nombre comercial, NIT, NRC, giro y actividad
   economica principal de cada empresa que operara en Odoo?
2. ¿Administraremos una sola sociedad o varias companias? ¿Comparten clientes,
   productos, almacenes o contabilidad?
3. ¿Cuales son las sucursales, establecimientos y puntos de venta, con sus
   direcciones, telefonos y responsables?
4. ¿Que procesos deben estar listos en la primera salida: ventas, compras,
   inventario, POS, manufactura, contabilidad, DTE, proyectos o servicios?
5. ¿Cual es la fecha objetivo, quien aprueba cada area y que periodos no se
   pueden interrumpir?
6. ¿Se inicia sin historia, con saldos iniciales o con migracion completa?

### 2. Modelo de negocio y operacion

1. Describa que vende la empresa, a quienes vende y como obtiene ingresos.
2. ¿Vende productos, servicios, suscripciones, proyectos, manufactura o una
   combinacion?
3. ¿Opera B2B, B2C, gobierno, exportacion, sujeto excluido o mercados especiales?
4. ¿Que pasos sigue hoy una venta desde la cotizacion hasta el cobro y una compra
   desde la solicitud hasta el pago?
5. ¿Que excepciones causan mas trabajo: devoluciones, cambios, descuentos,
   entregas parciales, anticipos, notas de credito o anulaciones?
6. ¿Que indicadores espera ver la gerencia en el primer mes?

### 3. Usuarios, roles y aprobaciones

1. ¿Quienes usaran el sistema y cual es su cargo, sucursal, compania y correo?
2. ¿Quien puede ver costos, margenes, bancos, planilla y datos de otras
   sucursales?
3. ¿Que operaciones requieren doble aprobacion y segun que monto o condicion?
4. ¿Quien puede crear o modificar clientes, productos, precios, impuestos y
   cuentas contables?
5. ¿Que tareas puede ejecutar el agente automaticamente, cuales debe proponer y
   cuales estan prohibidas?

### 4. Contactos y catalogos comerciales

1. ¿Existe un archivo maestro de clientes, proveedores y otros contactos? Adjunte
   CSV/XLSX y explique cual columna identifica un registro de forma unica.
2. ¿Los contactos incluyen NIT, NRC, DUI u otro documento, actividad economica,
   tipo de contribuyente, municipio, distrito y direccion completa?
3. ¿Un cliente puede tener varias direcciones de entrega, facturacion o personas
   de contacto?
4. ¿Que listas de precios, condiciones de pago, vendedores, territorios, limites
   de credito y exenciones deben asignarse?
5. ¿Como resolveremos duplicados o documentos fiscales invalidos antes de cargar?

### 5. Productos y servicios

1. ¿Existe catalogo de productos/servicios con codigo unico, nombre, unidad,
   categoria, precio, costo y estado? Adjunte el archivo.
2. ¿Que articulos se compran, venden, almacenan, fabrican, consumen o facturan por
   tiempo?
3. ¿Manejan variantes, lotes, series, fechas de vencimiento, empaques, codigos de
   barra o unidades secundarias?
4. ¿Que impuestos de compra y venta aplican por producto y tipo de cliente?
5. ¿Que metodo de costo y valoracion se utilizara por categoria: estandar, AVCO o
   FIFO; manual o automatica?
6. ¿Hay productos sustitutos, kits, combos, subproductos o servicios recurrentes?

### 6. Inventario, almacenes y rutas

1. ¿Cuantos almacenes, bodegas, tiendas, zonas, estantes y ubicaciones existen?
2. ¿Cada sucursal despacha su inventario o existe un centro de distribucion?
3. ¿Se requieren recepciones, entregas o transferencias en uno, dos o tres pasos?
4. ¿Que rutas aplican: comprar, fabricar, bajo pedido, dropshipping,
   reabastecimiento entre bodegas o cross-docking?
5. ¿Cuales son las reglas min/max, tiempos de entrega, proveedores preferidos y
   calendarios de abastecimiento?
6. ¿Como se realizara el conteo inicial y quien aprobara diferencias de cantidad
   y valor?
7. ¿Se necesitan zonas de cuarentena, dano, devolucion, consignacion o transito?

### 7. Manufactura

1. ¿Que productos se fabrican y cuales son sus listas de materiales vigentes?
2. ¿Que operaciones, centros de trabajo, capacidades, calendarios y eficiencias
   intervienen?
3. ¿Se controla consumo real, merma, scrap, retrabajo, subproductos, lotes o
   trazabilidad completa?
4. ¿La planificacion es contra inventario, pedido, pronostico o un esquema mixto?
5. ¿Se subcontratan operaciones o se envia material a terceros?
6. ¿Como se calcula y revisa el costo de fabricacion?

### 8. Ventas, compras y logistica

1. ¿Que etapas, equipos, territorios y probabilidades usa el proceso comercial?
2. ¿Como funcionan cotizaciones, descuentos, comisiones, promociones y listas de
   precios?
3. ¿Que documentos o aprobaciones requiere una venta antes de confirmar,
   entregar y facturar?
4. ¿Se factura por pedido, entrega, hitos, tiempo, anticipo o recurrencia?
5. ¿Como se seleccionan y evaluan proveedores, y que reglas de compra existen?
6. ¿Se planifican rutas de reparto, vehiculos, motoristas, ventanas horarias,
   secuencia de visitas o prueba de entrega?
7. ¿Como se gestionan devoluciones de cliente y a proveedor?

### 9. Contabilidad y fiscalidad de El Salvador

1. ¿Cual es el ejercicio fiscal, moneda, politica de redondeo y fecha de bloqueo
   inicial?
2. ¿Usaremos el plan contable propuesto o existe uno corporativo que debemos
   mapear? Adjunte catalogo y saldos.
3. ¿Que diarios y cuentas bancarias/cajas existen, con sus secuencias y
   responsables?
4. ¿Cuales son las condiciones y metodos de pago, creditos, anticipos y politicas
   de cobro?
5. ¿Que escenarios de IVA, exento, no sujeto, retencion, percepcion y renta
   aplican a compras y ventas?
6. ¿Que tipos DTE emitira la empresa: factura, CCF, notas de credito/debito,
   exportacion, sujeto excluido u otros?
7. ¿Cuenta con credenciales de ambiente de pruebas de Hacienda, certificado de
   firma y codigos de establecimiento/punto de venta?
8. ¿Quien puede transmitir, invalidar, operar contingencia y pasar el emisor a
   produccion?
9. ¿Que libros de IVA y reportes regulatorios deben validarse, y contra que
   reportes actuales se conciliaran?
10. ¿Que fecha y documentos compondran los saldos iniciales de clientes,
    proveedores, bancos, inventario, activos, impuestos y patrimonio?

### 10. Integraciones, datos y aceptacion

1. ¿Que sistemas intercambiaran datos con Odoo: ecommerce, bancos, POS,
   firmador, Hacienda, planilla, CRM externo, APIs o archivos?
2. ¿Cual sistema es la fuente oficial para cada catalogo y con que frecuencia se
   sincroniza?
3. ¿Cuantos registros hay por catalogo y que calidad tienen los datos?
4. ¿Que casos completos deben aprobar los usuarios por area antes de salir?
5. ¿Quien firma la conciliacion de contactos, inventario, cuentas, impuestos y
   saldos?
6. ¿Cual es el plan de corte, respaldo, reversa y soporte de la primera semana?

## Blueprint minimo producido por la entrevista

El agente debe producir, como minimo:

- Identidad fiscal y estructura multiempresa/sucursal.
- Procesos dentro y fuera de alcance.
- Usuarios, roles y matriz de aprobaciones.
- Mapeo de archivos fuente, claves unicas y reglas de calidad.
- Catalogos normalizados de contactos, productos, cuentas, impuestos y pagos.
- Almacenes, ubicaciones, rutas y reglas de reabastecimiento.
- Manufactura, si aplica: BOM, operaciones, capacidades y costos.
- Contabilidad: plan, diarios, impuestos, posiciones fiscales y saldos iniciales.
- DTE: tipos documentales, ambientes, puntos de venta y responsables.
- Integraciones, pruebas de aceptacion, corte y rollback.
- Lista de supuestos, preguntas pendientes y riesgos bloqueantes.

## Matriz inicial de modulos

### Nucleo obligatorio del piloto

- Odoo: `base`, `contacts`, `mail`.
- AI/MCP: `muk_ai`, `muk_ai_skills`, `muk_mcp`, `muk_mcp_access`.
- Constructor controlado: `ai_builder_customization`,
  `efactusv_ai_builder`.
- Localizacion: `account`, `l10n_sv_efactusv`.
- Agente externo del piloto: `mail_bot_odooclaw`.

### Segun respuestas funcionales

- Comercial: `crm`, `sale_management`, `purchase`.
- Inventario: `stock`, `purchase_stock`, `sale_stock`, `barcodes` si esta
  disponible en la edicion elegida.
- Manufactura: `mrp`, `mrp_workorder` y calidad/mantenimiento segun alcance.
- Fiscal DTE: `l10n_sv_edi`, luego `l10n_sv_edi_dte_send`.
- Compras DTE: `l10n_sv_edi_purchase`.
- POS: `point_of_sale`, `l10n_sv_edi_pos`.
- Libros IVA: seleccionar y homologar `l10n_sv_edi_libro_iva` o
  `l10n_sv_edi_tax_book`; no instalar ambos hasta revisar solapamientos.
- API: `l10n_sv_edi_api_core`, `l10n_sv_edi_api_fastapi` y logging solo si el
  cliente necesita integracion externa.

No se deben instalar todos los modulos por defecto: cada aplicacion agrega
configuracion, permisos, datos maestros y superficie de soporte.

## Fases y criterios de salida

### Fase 0 - Modelo local y arquitectura

- [x] Verificar Ollama y hardware.
- [x] Verificar OdooClaw Light con herramientas.
- [x] Crear configuracion local de referencia.
- [ ] Levantar OdooClaw con esa configuracion y validar su health check.

Salida: inferencia y tool calling reproducibles sin tocar una base de cliente.

### Fase 1 - Base limpia de laboratorio

- Crear una base dedicada, sin datos demo y con pais El Salvador.
- Instalar solamente el nucleo obligatorio.
- Crear usuario tecnico de minimo privilegio y usuario funcional de prueba.
- Conectar OdooClaw, Ollama y MCP.
- Tomar snapshot recuperable de la base.

Salida: chat autenticado que puede leer Odoo, pero no escribir sin aprobacion.

### Fase 2 - Blueprint y entrevista

- Implementar el cuestionario adaptativo y persistir respuestas estructuradas.
- Permitir adjuntar CSV/XLSX y generar reporte de calidad sin importar.
- Generar alcance, matriz de modulos, mapeos y pendientes.
- Exigir aprobacion funcional del blueprint.

Salida: blueprint aprobado y repetible para una empresa piloto.

### Fase 3 - Configuracion base idempotente

- Instalar modulos aprobados en orden de dependencias.
- Configurar empresa, usuarios, secuencias, almacenes y maestros.
- Ejecutar cada lote primero en `dry-run`.
- Reconciliar conteos, duplicados y diferencias.

Salida: ejecutar dos veces produce cero duplicados y cero cambios inesperados.

### Fase 4 - Contabilidad y DTE SV

- Configurar plan, impuestos, posiciones fiscales, diarios y pagos.
- Cargar saldos en una fecha de corte aprobada.
- Configurar DTE exclusivamente en pruebas.
- Validar emision, recepcion, notas, invalidacion, contingencia y libros
  aplicables.

Salida: conciliacion contable firmada y casos DTE de prueba aceptados.

### Fase 5 - E2E y promocion

- Ejecutar escenarios por rol y por sucursal.
- Probar permisos negativos, reintentos, fallas de Ollama/MH y rollback.
- Medir exactitud de tool selection y argumentos con un set propio de El
  Salvador.
- Fijar umbral de salida: 100% en operaciones criticas y al menos 95% global;
  los casos no cubiertos deben escalar a humano.
- Promover la configuracion aprobada, nunca copiar una base experimental a
  produccion sin saneamiento.

Salida: acta UAT, runbook, respaldo y plan de soporte.

## Proximo paso autorizado

Crear la base limpia de laboratorio y levantar el circuito completo
OdooClaw/Ollama/MCP. Antes de hacerlo se deben confirmar:

1. nombre de la base de laboratorio;
2. instancia/puerto de PostgreSQL y Odoo que se usaran;
3. Community o Enterprise;
4. si el primer piloto incluira solo nucleo + AI + localizacion, o tambien DTE.
