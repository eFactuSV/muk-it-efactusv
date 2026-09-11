# Validación local — 2026-09-10

Base: `db_efactusv`; Odoo 18; Ollama `odooclaw-light` (1.2B Q4_K_M).

- Actualización 18.0.1.1.0 → 18.0.1.2.0 aplicada.
- Agentes activos: Consultor Odoo (7), Router (6), General Assistant (1).
- Tres especialistas anteriores archivados. Diez sugerencias del consultor.
- Aplicación de construcción de personalizaciones desinstalada; contenedor con
  diez referencias a personalizaciones existentes conservado.
- Respaldo anterior: `/tmp/db_efactusv_before_consultant_20260911.dump`.
- Ocho pruebas Odoo: cero fallos y cero errores. Log final:
  `/tmp/consultant-verification.log`.
- Cambio mediante `switch_agent`: Router → Consultor, sesión 56; saludo real
  respondido por Ollama, sin cuestionario. Sesión 49: «hols» respondió
  «Hola, ¿en qué puedo ayudarte hoy?».
- Chats de prueba agrupados en «Validación del Consultor Odoo»; esperas de las
  pruebas anteriores detenidas.
- Lectura MCP real `search_count(res.partner, customer_rank > 0)` correcta.
- Se habilitaron las escrituras de negocio solicitadas en la lista MCP de esta
  base, conservando dominios, ACL y reglas Odoo. El instalador respeta políticas
  existentes en otras bases.
- Odoo reiniciado con su configuración original; `/web/login?db=db_efactusv`
  respondió HTTP 200 en el puerto 8079.

## Límite observado

Las pruebas automatizadas validan configuración, migración, contexto y transporte;
no demuestran que el modelo elija correctamente las herramientas. Con el contexto
completo de MuK, OdooClaw Light todavía inventó campos y dominios, pidió al usuario
el número de clientes en vez de consultarlo y falló al desarrollar una solicitud
de libro de IVA. También se reprodujeron errores con Chat Completions, por lo que
cambiar únicamente el endpoint no los resuelve. No se ejecutaron cargas contables
ni transmisiones DTE como parte de estas pruebas.

La abreviación de descripciones y temperatura cero corrige el saludo observado;
no convierte al modelo en un ejecutor fiable de todos los procesos. Queda pendiente
validar semánticamente esos flujos con ajustes adicionales o con otro modelo local.

El arranque también informa problemas preexistentes de módulos ausentes y una
colisión de trabajos de `queue_job` entre bases. La página web funciona; esos
problemas de infraestructura no fueron modificados en este refactor.

## Comparación controlada de herramientas

Con temperatura cero y la misma pregunta «¿Cuántos clientes tengo?»:

- Una herramienta (`search_count`): dos respuestas iguales con `domain` igual a
  `res.partner`, que no es un dominio Odoo válido.
- Ocho herramientas: dos respuestas iguales escogiendo `search_read` y campos
  inexistentes en contactos (`state`, `partner_id`).
- Las cuatro peticiones devolvieron HTTP 200. No se ejecutaron sus llamadas.

La prueba demuestra errores reproducibles al construir llamadas; no un fallo
intermitente de conexión. Reducir el número de herramientas por sí solo no resolvió
el caso. No permite atribuir la causa únicamente al tamaño del modelo.

## Comprobación del formato del dominio

Al ofrecer `domain` como array, en vez de como JSON dentro de un string, el modelo
produjo un array válido; sin embargo, omitió el filtro de clientes. Con el catálogo
completo siguió eligiendo campos inexistentes. No se incorporó esa transformación
al adaptador: resolver la forma no corrige la semántica y requeriría cambiar el
contrato de transporte de MuK.

La ficha publicada por el autor reporta, para v18, 96.2% en conversación, 61.2% en
creación, 42.4% en negocio y 41.1% en facturas. Son resultados del autor, no una
certificación ni una medición de esta base. Fuente:
https://huggingface.co/nicolasramos/odooclaw-light-1.2b-ft

El script de conversación disponible en el repositorio local de OdooClaw verifica
principalmente el nombre de la herramienta elegida; no valida completamente sus
argumentos ni ejecuta las operaciones. Por tanto, no sustituye estas pruebas en MuK.

## Comparación adicional: Qwen3 4B

Se descargó `qwen3:4b` (aproximadamente 2,5 GB) y se generaron respuestas locales,
sin ejecutar sus herramientas ni sustituir el modelo activo del consultor.

- Responses con contexto completo, herramientas compactas y máximo 600 tokens:
  los tres casos (saludo, contar clientes y explicar contexto) devolvieron HTTP 200,
  consumieron el límite y no entregaron texto final útil. Añadir `/no_think` al
  mensaje no controló el razonamiento en esta configuración.
- Chat Completions con `reasoning_effort=none` también agotó 600 tokens en los
  tres casos. Este diagnóstico usó el prompt base sin el bloque runtime completo;
  no se considera comparación equivalente del contexto.
- API nativa, contexto completo, `think=false`, temperatura cero, contexto 16K
  y salida máxima 2.048: el saludo terminó en 20,02 s y 911 tokens, incluyendo
  contenido de deliberación en la respuesta. Contar clientes agotó 2.048 tokens
  en 33,19 s sin una llamada estructurada utilizable.

No se demostró una mejora utilizable en esta combinación de modelo/plantilla,
Ollama y contrato de herramientas. No implica que Qwen falle con toda plantilla
o motor, ni que aumentar el tamaño por sí solo resuelva el problema. No está
habilitado como reemplazo de producción.

Evidencia local: `/tmp/consultant-qwen-comparison.json`,
`/tmp/consultant-qwen-chat-comparison.json` y
`/tmp/consultant-qwen-native-comparison.json`.

No se ejecutaron solicitudes a modelos de pago para afirmar un ganador de calidad.

## Auditoría adicional de instalación y reportes

- Se verificó nuevamente en la base que solo están activos Consultor Odoo,
  Enrutador y Asistente general. El consultor conserva sus diez sugerencias y
  `efactusv_ai_builder` sigue desinstalado.
- Se añadió la dependencia explícita `l10n_sv_edi_tax_book`: antes estaba
  instalada en esta base, pero no quedaba garantizada al instalar el consultor
  en una base nueva. La actualización y nueve pruebas terminaron con cero
  fallos y cero errores (`/tmp/consultor-tax-book-tests.log`).
- Se ejecutó la herramienta MCP real `print_report` como propietario del chat,
  usando el reporte instalado y el libro existente `LIB-IVA/00001`, ya validado.
  Produjo un PDF de una página A4 horizontal, 17.577 bytes, con sus tres líneas
  y totales. Se comprobó texto y render de la página. No se modificó el libro
  ni sus documentos; la transacción de comprobación se revirtió.
- Esta prueba verifica generación mediante herramientas, no selección autónoma
  del reporte por el modelo. Archivo de comprobación:
  `/tmp/consultor-libro-iva-verificado.pdf`.

La variante experimental `qwen3-odoo`, con bloque de pensamiento cerrado en la
plantilla y temperatura 0,7, tampoco resolvió las respuestas de Qwen3 4B. La
evidencia está en `/tmp/consultant-qwen-template-comparison.json`. No se incorporó
esa plantilla experimental al módulo ni se cambió el agente activo. La descarga
de la variante oficial Instruct 2507 se detuvo por petición del usuario; su
evaluación queda pendiente para cuando se retome el trabajo con Ollama.
