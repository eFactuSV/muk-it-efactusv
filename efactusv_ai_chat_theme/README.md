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
| `xml/layout.xml` | Cuatro nodos que cambian de sitio y una clase nueva |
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
Bootstrap (`.gap-2`, `.mt-1`). El comentario de cada línea dice cuál. La excepción es
`overflow-y` en el cuadro de texto: `chat_composer.js` lo fija en línea y, si el cuadro
encoge por falta de altura, tiene que poder desplazarse.

## Columnas estrechas

El lateral se puede ensanchar hasta 520 px y el panel de artefactos ocupa otra parte, así
que la conversación puede quedarse en unos 190 px aunque la ventana sea ancha. Por eso el
compositor y las tarjetas se adaptan al ancho de su columna, con el contenedor `ef-main`,
y no al de la ventana. Ningún control se oculta: los que no caben bajan de fila y, por
debajo de 300 px, la fecha de cada mensaje ocupa su propia línea.

## Poca altura

Un móvil en horizontal o el zoom del 200 % dejan la ventana en 300 o 450 px de alto. La
conversación cede primero y conserva espacio para una línea cuando cabe. La tarjeta de
subagentes y el borrador se reparten el resto. Dentro del borrador se reducen primero los
adjuntos y después el texto.

Cada parte se desplaza por dentro y la barra de acciones no encoge nunca: Enviar, encolar
y detener quedan a la vista. Para eso `layout.xml` saca la barra de `.mk_composer_layout`
y mete ahí los adjuntos, junto al texto. Las reglas están al principio de `composer.scss`.

El JavaScript de `muk_ai` escribe en línea la altura del cuadro de texto según su
contenido. El tema no la cambia: `flex` y `max-height` solo la reducen cuando falta sitio.

Además, `--ef-written` limita lo escrito para que se pueda leer la conversación y decidir
en ella con un borrador a medias, y las listas y paneles que se abren hacia arriba se
quedan en el hueco que hay sobre el compositor. Todo se mide con `100dvh`, que descuenta
las barras del navegador del móvil.

Con 480 px de alto o menos (`ef-chat-short`) las cabeceras tienen un mínimo de 40 px,
la búsqueda se queda en una fila y las píldoras de la flotante conservan el icono y
su nombre para los lectores de pantalla. La barra de espera se compacta desde 560 px: se desplaza su texto y los dos
botones siguen a la vista. Con 320 px de alto y una tarjeta acoplada, el historial
puede quedar sin espacio hasta que se amplíe la ventana o termine la tarea.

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
| `muk_ai.ChatComposer` | `.mk_composer_meta` (se mueve dentro de `.mk_composer_right`, antes de `.mk_send`), `.mk_composer_row` (después de `.mk_composer_layout`), `.mk_attachments` (dentro de `.mk_composer_layout`, antes del texto), `.mk_slash_popover`, las opciones de `pickAgent` y `pickSlashCommand`, el cuadro de texto |
| `muk_ai.ChatWindow` | `.mk_window_actions` (se mueve después de `.mk_window_header`), `.mk_window_header`, los `.mk_window_btn` de `onFullscreen`, `onToggleMinimized` y `onClose`, `.mk_messages` |
| `muk_ai.AskCard` | `.mk_ask_option` y su casilla |
| `muk_ai.ToolCard`, `muk_ai.ToolGroup` | `.mk_tool_head`, `.mk_tool_group_head` |
| `muk_ai.AttachmentCard` | `.mk_att_card` |
| `muk_ai.UsageMeter` | `.mk_usage_meter` |
| `muk_ai.ChatArtifactsPanel` | `.mk_artifacts_tab` |

Los nodos se buscan por su clase y, si varios la comparten, por la función a la que llaman.
Un cambio de icono o de texto no los pierde.

Un cambio de clases en `muk_ai` que no afecte a estos nodos no rompe nada: la pieza
nueva se ve con el estilo original y los colores del tema.

## Teclado

Los controles que el original solo atendía con el ratón también responden al teclado:
abrir un chat (Intro), plegar espacios, abrir adjuntos y usar los botones de la ventana
flotante (Intro o Espacio). Cada atajo es una expresión corta en `accessibility.xml` que
repite el clic del propio elemento, así que la lógica sigue siendo la de `muk_ai`.

## Requisitos

- Navegador con `:has()`, consultas de contenedor y `dvh`: Chrome o Edge 108, Safari 16,
  Firefox 121, o posteriores.
- El modo oscuro se carga con `web.assets_web_dark`. El selector para activarlo es de
  Odoo Enterprise.

## Pruebas

```sh
odoo-bin -d <base> -i efactusv_ai_chat_theme --test-enable \
    --test-tags /efactusv_ai_chat_theme --stop-after-init
```

`tests/test_theme.py` comprueba contraste, compilación, plantillas y alcance: que ningún
selector del CSS compilado salga del chat, tampoco hacia un elemento hermano.

`static/tests/theme.test.js` comprueba con Hoot el teclado y la distribución: que cada
botón del compositor reciba su clic en columnas de 190 a 900 px, que una aprobación
muestre entero el nombre del registro, que el botón de copiar no tape el código y que el
panel del medidor quepa. También reduce el chat y la ventana flotante hasta 256 px de
pantalla, con adjuntos, texto largo, mensajes en cola y el botón de detener, y comprueba
que cada acción recibe su clic, que se llega a cada adjunto y al texto y que un borrador
largo no esconde la conversación.

`tests/test_js.py` lo ejecuta en una ventana de escritorio, en una de 320 px de ancho, en
otra de 320 px de alto, en una de escritorio de 450 px de alto y en una de 320 × 500 px,
justo por encima de la altura baja, porque los estilos dependen del tamaño real.
