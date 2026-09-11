# Consultor Odoo

Agrega un único **Consultor Odoo** a los agentes General Assistant y Router de
MuK. Las diez sugerencias del chat inician tareas de implementación, preparación,
carga de datos maestros, procesos, contabilidad, localización, DTE, libros de IVA,
informes y saldos iniciales. Un saludo no inicia un cuestionario.

El prompt usa el usuario, empresa activa, idioma, fecha y modo de aprobación del
renderizador de MuK. Los permisos de Odoo y las aprobaciones de MuK siguen vigentes.
Las entradas MCP de negocio faltantes se crean al actualizar; se respetan las
restricciones y dominios configurados. El módulo de libros de IVA
`l10n_sv_edi_tax_book` es una dependencia explícita para que esa sugerencia tenga
su modelo y reportes disponibles también en instalaciones nuevas.

## Actualización

Actualizar `efactusv_ai_onboarding` y reiniciar los procesos Odoo para cargar el
adaptador Python. La migración archiva los tres especialistas anteriores y
redirige sus chats y valores por defecto al consultor sin borrar conversaciones.
Conserva el identificador `agent_implementation_lead` para compatibilidad.

El módulo ya no depende de la aplicación de construcción de personalizaciones.
En bases existentes, actualizar primero este módulo y después desinstalar esa
aplicación desde Apps. Conservar el contenedor de personalizaciones cuando tenga
modelos, vistas o datos que se deseen mantener.

## Ollama

Modelo: `odooclaw-light`, contexto configurado de 16k. Endpoint configurable con
`efactusv_ai_onboarding.ollama_api_base`. Todas las peticiones, incluida la primera,
llegan al modelo: no hay respuestas pregrabadas. Para OdooClaw Light se usa
muestreo determinista y descripciones de herramientas abreviadas, manteniendo
esquemas, validación, resultados y streaming de MuK.

Un modelo de 1.2B puede emitir campos, dominios o llamadas incorrectas. Configurar
un prompt no garantiza ejecución fiable de procesos largos. Verificar respuestas
y resultados reales antes de usar cargas, operaciones contables o DTE.

Pruebas Odoo: `--test-tags /efactusv_ai_onboarding`.
