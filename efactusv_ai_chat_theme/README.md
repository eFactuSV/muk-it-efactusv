# Tema eFactuSV del chat de IA

Cambia el aspecto del chat de `muk_ai`: la acción `/odoo/ai`, la ventana flotante,
el menú del systray y lo que insertan ahí `muk_ai_skills`, `muk_ai_schedule` y
`muk_ai_subagents`. No toca Discuss, el chatter ni el resto de Odoo.

Está hecho solo con SCSS y herencia de plantillas. No tiene archivos JavaScript, Python,
datos ni dependencias nuevas, y no añade textos visibles. Al desinstalarlo vuelve el
chat original.

## Idea

El chat es una herramienta de trabajo que se usa durante horas, así que la
conversación se lee como un expediente:

- La respuesta es texto corrido, sin burbuja. Herramientas, aprobaciones resueltas y
  fuentes ocupan una línea y se abren si hacen falta.
- El relleno azul se reserva para la acción que compromete: crear, enviar o aprobar.
- Cada color tiene un significado: azul, selección y enlaces; cian, actividad en
  curso; ámbar, la conversación le espera a usted; rojo, error o acción destructiva.
- Los anillos de la marca firman cada respuesta en el margen, cuando la columna deja
  sitio, y la ventana flotante lleva la cabecera en el azul profundo de eFactuSV.
- Las acciones del último turno están siempre a la vista. Las de los anteriores
  aparecen al pasar el cursor o al enfocarlas y, en pantallas táctiles, siempre.

## Archivos

| Archivo | Contenido |
| --- | --- |
| `scss/tokens.scss` | Colores claros y oscuros, escala, radios y tiempos |
| `scss/foundation.scss` | Botones, foco, avisos, movimiento reducido |
| `scss/header.scss`, `sidebar.scss`, `messages.scss`, `composer.scss`, `window.scss`, `systray.scss` | Una zona del chat cada uno |
| `scss/markdown.scss`, `tools.scss`, `decisions.scss`, `panels.scss` | Contenido de los mensajes, paneles y adjuntos |
| `scss/menus.scss` | Menús y diálogos que Odoo dibuja fuera de `.mk_chat` |
| `scss/modules.scss` | Piezas de habilidades, tareas programadas y subagentes |
| `scss/theme.dark.scss` | Vuelve a emitir los tokens con los colores oscuros |
| `xml/layout.xml` | Dos nodos que cambian de sitio y una clase nueva |
| `xml/accessibility.xml` | Atributos ARIA y teclado |

## Cambiar un color

Los colores están en dos mapas de `tokens.scss`, `$ef-chat-light` y `$ef-chat-dark`.
Se emiten como variables CSS en `.mk_chat`, `.mk_window` y `.mk_systray_menu`, nunca
en `:root`. Las variables `--mk-*` son las que ya usa `muk_ai`; las `--ef-*` son
papeles que el original no distingue.

Después de cambiar uno, ejecute las pruebas: leen esos mapas y fallan si algún texto
baja de 4.5:1 o algún borde de control o anillo de foco baja de 3:1.

## Orden de carga y especificidad

`muk_ai_skills` carga sus estilos después de este tema, y `chat.dark.scss` va al final
del paquete oscuro. Por eso los selectores empiezan por `$ef-chat`, que repite la clase
raíz (`.mk_chat.mk_chat`) y sube un escalón la especificidad.

`!important` aparece solo donde el original ya lo usa, casi siempre por una utilidad de
Bootstrap (`.gap-2`, `.mt-1`). El comentario de cada línea dice cuál.

## Al actualizar `muk_ai`

Si una actualización renombra o quita un nodo heredado, Odoo no puede montar esa
plantilla y falla la pantalla que la usa. `test_templates_keep_everything_of_the_original`
lo detecta antes: aplica la herencia sobre las plantillas de `muk_ai` y comprueba que no
se pierde ningún atributo ni ninguna clase.

| Plantilla | Nodos heredados |
| --- | --- |
| `muk_ai.Chat` | `.mk_messages` |
| `muk_ai.ChatMainHeader` | `.mk_sidebar_toggle`, `.mk_main_title`, `.mk_search_toggle`, `.mk_artifacts_toggle`, el menú de `.mk_header_more` |
| `muk_ai.ChatSidebar` | `.mk_space_auto_label` |
| `muk_ai.ChatSidebarItem` | `.mk_sidebar_name`, `.mk_sidebar_label` |
| `muk_ai.ChatSidebarSpace` | `.mk_space_name` |
| `muk_ai.ChatComposer` | `.mk_composer_meta` (se mueve antes de `.mk_composer_right`), `.mk_slash_popover`, sus opciones, el cuadro de texto |
| `muk_ai.ChatWindow` | `.mk_window_actions` (se mueve después de `.mk_window_header`), `.mk_window_header`, `.mk_window_btn`, `.mk_messages` |
| `muk_ai.AskCard` | `.mk_ask_option` y su casilla |
| `muk_ai.ToolCard`, `muk_ai.ToolGroup` | `.mk_tool_head`, `.mk_tool_group_head` |
| `muk_ai.AttachmentCard` | `.mk_att_card` |
| `muk_ai.UsageMeter` | `.mk_usage_meter` |
| `muk_ai.ChatArtifactsPanel` | `.mk_artifacts_tab` |

Un cambio de clases en `muk_ai` que no afecte a estos nodos no rompe nada: la pieza
nueva se ve con el estilo original y los colores del tema.

## Teclado

Los controles que el original solo atendía con el ratón también responden al teclado:
abrir un chat (Intro), plegar espacios, abrir adjuntos y usar los botones de la ventana
flotante (Intro o Espacio). Cada atajo es una expresión corta en `accessibility.xml` que
repite el clic del propio elemento, así que la lógica sigue siendo la de `muk_ai`.

## Requisitos

- Navegador con `:has()` y consultas de contenedor: Chrome o Edge 105, Safari 16,
  Firefox 121, o posteriores.
- El modo oscuro se carga con `web.assets_web_dark`. El selector para activarlo es de
  Odoo Enterprise.

## Pruebas

```sh
odoo-bin -d <base> -i efactusv_ai_chat_theme --test-enable \
    --test-tags /efactusv_ai_chat_theme --stop-after-init
```

`tests/test_theme.py` comprueba contraste, alcance, compilación y plantillas.
`static/tests/theme.test.js` comprueba el teclado con Hoot.
