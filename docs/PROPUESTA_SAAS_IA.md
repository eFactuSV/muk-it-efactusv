# Propuesta separada: IA para el SaaS de Odoo desde USD 50/mes

Fecha de consulta: 10 de septiembre de 2026, El Salvador. Estado: propuesta para decidir; no despliega infraestructura ni activa cobros. Escenarios solicitados: 10, 50 y 100 clientes. Los USD 50 se interpretan como precio del SaaS completo por cliente, antes de impuestos. Consumo agregado de todos sus usuarios.

## Decisión recomendada

Vender la IA integrada y administrada por ti, con una bolsa pequeña incluida y recargas; ofrecer BYOK (clave API del cliente) como alternativa. Mantener Odoo en el VPS de cada cliente y ejecutar la inferencia en un proveedor externo mediante un gateway tuyo. El cliente no necesita instalar modelos ni tener GPU. No incluir IA ilimitada en USD 50.

Para el alcance completo del consultor, **GPT-5.4 Mini es mi candidato inicial de equilibrio entre capacidad, integración y precio**. **GPT-5.6 Luna es el candidato de ahorro para consultas delimitadas**, sujeto a superar las pruebas de herramientas. Compararía Mini con Gemini 3.8 Flash y reservaría Sonnet 5 para casos complejos con presupuesto aparte. Esta es una selección de candidatos basada en documentación, precio e integración existente, no un ranking de calidad medido en nuestra base. No se han ejecutado pruebas de nube ni contratado servicios.

El criterio final debe ser costo por tarea correctamente completada: incluye rondas, errores, latencia y revisión humana. Un modelo barato que inventa campos no sale barato. Publicar, importar, conciliar y generar libros requieren herramientas verificables y controles en código, independientemente del modelo.

## Modelos y tarifas comparables

USD por millón de tokens de texto, entrada sin caché / salida, procesamiento estándar. La salida presupuestada incluye razonamiento facturable. No son precios Batch, Flex ni suscripciones personales.

| Candidato | Entrada | Salida | Costo por 1.000 solicitudes de referencia | Papel propuesto |
|---|---:|---:|---:|---|
| GPT-5.6 Luna | 0,20 | 1,20 | 5,25 | Consultas acotadas y candidato de ahorro |
| Gemini 3.1 Flash-Lite | 0,25 | 1,50 | 6,56 | Clasificación/extracción; evaluar herramientas |
| Gemini 3.8 Flash | 0,75 | 3,75 | 18,28 | Competidor de Mini; tarifa promocional |
| GPT-5.4 Mini | 0,75 | 4,50 | 19,69 | Candidato principal para el consultor |
| Claude Haiku 4.5 | 1,00 | 5,00 | 24,38 | Alternativa rápida a evaluar |
| Claude Sonnet 5 | 2,00 | 10,00 | 48,75 | Escalamiento complejo |
| GPT-5.6 Terra | 2,00 | 12,00 | 52,50 | Alternativa de mayor capacidad |
| Luna en Bedrock, servicio equivalente | 0,20 | 1,20 | 5,25 | Facturación AWS; validar endpoint/región |

Tarifas: [OpenAI](https://developers.openai.com/api/docs/pricing), [Mini](https://developers.openai.com/api/docs/models/gpt-5.4-mini), [Google](https://ai.google.dev/gemini-api/docs/pricing), [Anthropic](https://platform.claude.com/docs/en/about-claude/pricing). Las capacidades de llamadas a funciones y salidas estructuradas están documentadas para [Mini](https://developers.openai.com/api/docs/models/gpt-5.4-mini) y [Luna](https://developers.openai.com/api/docs/models/gpt-5.6-luna); no garantizan acierto semántico en Odoo.

Google anuncia que Flash 3.8 pasará a USD 1,50/7,50 el 1 de enero de 2027: el escenario sube a USD 36,56/1.000 solicitudes. Anthropic confirma que Sonnet 5 mantiene USD 2/10 como precio estándar; canceló el aumento anunciado para septiembre. Los tokenizadores difieren: Anthropic señala aproximadamente 30% más tokens en sus modelos desde 4.7. Igualar cantidades de tokens permite comparar tarifas, pero no garantiza igual costo para el mismo texto. Una sensibilidad de +30% para Sonnet da USD 63,38/1.000 solicitudes; debe sustituirse por medición real.

## Supuestos de consumo y costos

Una solicitud es un objetivo del usuario, no una única llamada HTTP. Escenario central: suma de todas las rondas = 12.000 tokens de entrada + 1.500 de salida; multiplicador de previsión 1,25 por variación/reintentos. Una ronda observada del consultor ya ronda 4.000 tokens de entrada. No inferimos que todas las tareas reales consuman 12.000/1.500.

`costo = solicitudes × (entrada × precio_entrada + salida × precio_salida) / 1.000.000 × 1,25`

Sensibilidades por 1.000 solicitudes: con Mini, ligera 5.000/500 = USD 7,50; central 12.000/1.500 = USD 19,69; pesada 40.000/4.000 = USD 60,00. Un historial largo puede superar estos valores. No se aplicó descuento de caché; si se usa, hay que incluir lecturas, escrituras y almacenamiento correspondientes. El 25% es un supuesto de previsión, **no un cargo que se agrega artificialmente al uso registrado del cliente**.

Infraestructura de referencia: [Lightsail Linux dual-stack, 2 vCPU, 4 GB y 80 GB](https://aws.amazon.com/lightsail/pricing/) a USD 24/mes por cliente. Es un punto de comparación, no tu proveedor confirmado. Añadimos supuestos editables de USD 3/cliente para backups/monitorización, USD 30/mes compartidos para gateway/registro y cobro del 3% + USD 0,30 por factura mensual. No son cotizaciones de esos servicios. El gateway de USD 30 es presupuesto inicial, sin garantía de capacidad/alta disponibilidad para 100 clientes.

No incluidos: soporte humano, implementación, licencias Enterprise o comerciales, comisiones de DTE, impuestos, adquisición de clientes y desarrollo. Los resultados son contribución antes de esos gastos, **no utilidad neta**. Si USD 50 incluye impuestos, usar el ingreso neto disponible antes de recalcular. Cada USD 5 adicional de VPS reduce USD 5 por cliente el resultado; cada hora de soporte se resta a su costo real.

## Modalidades comerciales

**A — recomendada: USD 50 con USD 5 de saldo IA a tarifa de venta.** Tarifa de venta propuesta = 2,5 veces costo API (recargo de 150%, margen de 60% sobre IA antes de otros gastos). Esos USD 5 de saldo equivalen a USD 2 de costo proveedor. Todos los usuarios comparten bolsa. Con los supuestos centrales alcanza aproximadamente 101 solicitudes Mini o 380 Luna; son orientaciones, no cantidades garantizadas. Al agotarse, se pausa la IA hasta recargar o habilitar excedentes con un límite explícito.

**B — USD 50 + toda la IA por uso.** Sin saldo incluido; misma tarifa por modelo. Más fácil de proteger financieramente, pero más fricción para probar el producto. Cobrar en una factura mensual o con recargas mínimas, no cada mensaje.

**C — USD 50 + BYOK.** Cliente paga la API directamente; tú mantienes integración y límites técnicos. No aplicas recargo API. Menor exposición financiera para ti y más configuración/soporte de credenciales para él. No reducir automáticamente el precio del SaaS: estás vendiendo operación e integración.

Ejemplos por cliente con Mini, sin impuestos:

| Solicitudes/mes | Costo API previsto | Factura A | Factura B |
|---:|---:|---:|---:|
| 100 | 1,97 | 50,00 | 54,92 |
| 300 | 5,91 | 59,77 | 64,77 |
| 1.000 | 19,69 | 94,22 | 99,22 |

Con Luna y 1.000 solicitudes: costo USD 5,25; factura A USD 58,13 y B USD 63,13. Debe pasar la evaluación antes de ofrecerlo como equivalente al consultor completo. No anunciar un millón de tokens genéricos: entrada, salida, razonamiento y modelos cuestan distinto. Mostrar saldo, consumo y tarifa vigente comprensibles, con detalle técnico descargable.

## Escenarios de 10, 50 y 100 clientes

Primero, plan A a USD 50 y agotando exactamente la bolsa incluida: costo API USD 2 por cliente, sin excedentes. Estos importes dejan margen limitado para soporte si asignas un VPS dedicado a cada cliente.

| Clientes | Ingreso mensual | VPS | Backups/monitorización supuestos | Gateway supuesto | API | Cobro supuesto | Contribución antes de soporte/licencias/impuestos |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 10 | 500 | 240 | 30 | 30 | 20 | 18 | 162 |
| 50 | 2.500 | 1.200 | 150 | 30 | 100 | 90 | 930 |
| 100 | 5.000 | 2.400 | 300 | 30 | 200 | 180 | 1.890 |

Segundo, 1.000 solicitudes centrales Mini por cliente y mes, con excedentes habilitados. El ingreso crece porque la factura supera USD 50, no por una mejora gratuita del margen.

| Clientes | API total | Ingreso A | Contribución A | Ingreso B | Contribución B |
|---:|---:|---:|---:|---:|---:|
| 10 | 196,88 | 942,19 | 414,05 | 992,19 | 462,55 |
| 50 | 984,38 | 4.710,94 | 2.190,23 | 4.960,94 | 2.432,73 |
| 100 | 1.968,75 | 9.421,88 | 4.410,47 | 9.921,88 | 4.895,47 |

Si absorbes esas 1.000 solicitudes Mini dentro de USD 50 sin excedentes, la contribución baja a **−14,88 / 45,63 / 121,25** para 10/50/100 clientes, incluso antes del soporte. Con un proveedor de VPS más barato mejora, pero el consumo sigue necesitando límite.

## Arquitectura propuesta

```mermaid
flowchart LR
  U[Usuario del cliente] --> O[Odoo y MuK en VPS del cliente]
  O --> G[Gateway IA administrado por ti]
  G --> P[API directa o Amazon Bedrock]
  P --> G
  G --> O
  O --> T[Herramientas Odoo: ORM, ACL, empresa y aprobación]
  T --> D[(Base del cliente)]
  G --> L[(Registro de consumo y saldo por cliente)]
  L --> F[Facturación SaaS]
```

Odoo conserva sesión, identidad, empresa activa y ejecución de herramientas. El modelo propone llamadas; el servidor valida argumentos, modelos, campos, ACL y aprobaciones. El proveedor no recibe acceso SQL ni claves fiscales. Catálogos e informes se procesan con funciones deterministas por lotes; el modelo mapea, explica y decide pasos. PDF/Excel/libros se generan con reportes instalados, no inventando documentos en texto.

El gateway recibe credencial propia por tenant, valida su identidad y presupuesto, elige modelo permitido y transmite por TLS. Guardar secretos del proveedor en servidor, cifrados y rotables; jamás en navegador. BYOK conserva credenciales separadas y la misma política de datos. Enviar solo registros/campos necesarios, definir retención y región; aislar también cachés, archivos y trazas por tenant. No confiar en un `tenant_id` libre enviado por el cliente.

Antes de cada llamada reservar saldo de manera atómica según contexto y salida máxima; al terminar reconciliar uso real con el proveedor. Ledger idempotente por request/attempt, modelo/versionado de precios, entrada normal, caché leída/escrita, salida/razonamiento y cargos extra. Un timeout puede estar facturado: registrar estado pendiente de conciliación. No reejecutar una escritura automáticamente al cambiar de proveedor. Límites duros de presupuesto, rondas, salida y concurrencia; el límite del proveedor compartido no sustituye el límite por cliente.

Con 10 clientes: gateway sencillo y ledger PostgreSQL; ejecución de herramientas en cada Odoo. Con 50/100: medir concurrencia y p95, añadir cola, réplicas y almacenamiento gestionado si la carga lo requiere. El número de clientes no basta para dimensionar: importan usuarios simultáneos y tokens por segundo. No hace falta Kubernetes para comenzar.

El VPS de 2 vCPU/4 GB debe presupuestarse para Odoo/PostgreSQL y trabajos de informes, con prueba de carga propia. Cargar además un modelo consume RAM y CPU compartidas y no asegura latencia interactiva. [Lightsail es burstable](https://docs.aws.amazon.com/lightsail/latest/userguide/baseline-cpu-performance.html). Una GPU central solo tendría sentido tras medir calidad, capacidad y utilización; no se presupone que un modelo local pequeño sustituya a Mini. Fórmula de comparación: costo GPU mensual completo / costo API por solicitud; el umbral económico solo vale si alcanza calidad y concurrencia. No se cotiza GPU sin SKU y región definidos.

## Amazon Bedrock y suscripciones personales

Bedrock es otra vía de inferencia administrada, no un modelo. En Standard ofrece acceso por tokens sin compromiso de capacidad. Para Luna, AWS documenta `openai.gpt-5.6-luna` y Mantle en `us-east-1`, `us-east-2`, `us-west-2`, con endpoint compatible OpenAI. [Ficha AWS](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-openai-gpt-56-luna.html).

OpenAI indica paridad de precios con Bedrock comercial para servicios equivalentes. Por tanto, el escenario de Luna es **USD 52,50 / 262,50 / 525,00 de inferencia mensual** para 10/50/100 clientes a 1.000 solicitudes cada uno. No presupone descuentos ni incluye Guardrails, Knowledge Bases, búsquedas, almacenamiento, red u otros servicios AWS. Verificar precio efectivo y región al contratar. [Precios OpenAI](https://developers.openai.com/api/docs/pricing), [precios AWS](https://aws.amazon.com/bedrock/pricing/), [compatibilidad Bedrock](https://developers.openai.com/api/docs/guides/amazon-bedrock).

Empezaría con API directa para reducir configuración. Elegiría Bedrock si ya operas en AWS y necesitas IAM, regiones, facturación centralizada o varios proveedores bajo AWS. No lo elegiría suponiendo que siempre es más barato. El gateway permite cambiar después sin mover las bases Odoo.

ChatGPT y Claude de pago tienen facturación separada de sus APIs: una suscripción personal no se transforma en una bolsa para tu SaaS. [OpenAI](https://help.openai.com/en/articles/9039756-managing-billing-settings-on-the-chatgpt-web-and-api-platform), [Anthropic](https://support.claude.com/en/articles/9876003-i-have-a-paid-claude-subscription-pro-max-team-or-enterprise-plans-why-do-i-have-to-pay-separately-to-use-the-claude-api-and-console). Gemini API utiliza facturación Cloud propia; comprobar beneficios/créditos concretos del plan, sin presupuestar la suscripción de la app como API ilimitada. [Google](https://ai.google.dev/gemini-api/docs/billing).

Usar un asistente externo con un conector autorizado a Odoo sería una oferta distinta: conversación fuera de tu interfaz, dependiente del plan y permisos del proveedor. No reutilizar sesiones web ni credenciales de suscripción como backend del SaaS.

## Tarea técnica separada y aceptación

1. Banco de 100 casos reproducibles en español: saludos/contexto (10), lecturas y filtros (25), maestros/duplicados (20), procesos (15), contabilidad/libros/DTE (20), permisos/empresa/instrucciones en documentos (10). Repetir semillas/ejecuciones relevantes, puntuar argumentos y resultado completo, no solo nombre de herramienta. Ninguna prueba envía DTE real.
2. Evaluar Mini, Luna y Flash 3.8; Sonnet como referencia compleja. Registrar acierto, costo total por caso correcto, p50/p95, rondas y fallos. Puerta propuesta: cero escrituras no autorizadas o cruces de empresa observados y ≥95% de éxito en el conjunto acotado. No constituye garantía estadística de seguridad universal.
3. Adaptador/gateway y contabilidad de uso. Hallazgo de lectura actual: `muk_ai/providers/google.py` usa `candidatesTokenCount` pero no incorpora explícitamente `thoughtsTokenCount`; verificar y corregir antes de facturar razonamiento. Conservar payload de uso, probar streaming/no-streaming y contrastar factura. OpenAI ya recoge entrada/salida/cache_read, pero revisar categorías nuevas de cache_write antes de venderlas. [Metadatos Gemini](https://ai.google.dev/api/generate-content#UsageMetadata).
4. Implementar ledger, tarifas versionadas, bolsa compartida, límites, recargas y BYOK. Pruebas necesarias: carreras de saldo, timeouts, reintentos, doble cobro, cambios de mes/precio y rechazo de escritura al cambiar proveedor.
5. Piloto con 2–3 clientes, medir 2 semanas y ajustar bolsa/tarifas antes de extender a 10/50/100. No crear infraestructura ni publicar tarifas de forma automática con esta propuesta.

Estimación de esfuerzo orientativa, no cotización: banco/evaluación 2–4 días; gateway y medición 3–5; saldo/facturación/BYOK 4–7; endurecimiento y pruebas 3–5. Total 12–21 días de ingeniería más piloto, según reutilización y cobros existentes. El documento y el simulador son la entrega de esta tarea de propuesta; esos desarrollos quedan como trabajo posterior.
