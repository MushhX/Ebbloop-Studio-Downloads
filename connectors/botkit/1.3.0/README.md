# BotKit 1.3.0: eventos y soporte

BotKit sigue siendo un paquete Ebbloop sin acceso a red. El conector de este
directorio es opcional, usa Python y SQLite, y no está dentro del binario.
BotKit 1.2.0 y sus imports se conservan.

## Prueba local

1. Desde este directorio instala el paquete del catálogo de desarrollo:
   `ebb i botkit@1.3.0 --offline --registry ../../registry`.
   Si has extraído el ZIP, desde app usa ../registry, la carpeta `registry` incluida.
2. Ejecuta `ebb run demo.ebb` para ver el JSON de un panel y un formulario.
3. Ejecuta `python -B -m unittest -v`. No requiere credenciales ni Discord.
4. Si tienes el Ebbloop de desarrollo, `ebb init --template discord-event Evento`
   o `ebb init --template discord-support Soporte` crean el esqueleto. Con
   la versión publicada puedes partir del archivo `botkit.example.json`.

## Conectar un servidor de pruebas

- Copia `botkit.example.json` a `botkit.json`, rellena los IDs y la clave **pública**.
  Los perfiles son `event`, `support` y `all`. Usa un archivo SQLite por bot/servidor.
- Instala la dependencia de verificación en un entorno virtual con
  `python -m pip install -r requirements.txt`. El token va solo en la variable
  `BOTKIT_DISCORD_TOKEN` de los procesos `sync` y `worker`. No lo guardes en el JSON.
- `python botkit_discord.py manifest` muestra el manifiesto sin red.
  `python botkit_discord.py sync` consulta Discord y compara comandos del servidor
  sin cambiarlos. Solo `sync --apply` crea o actualiza los que gestiona BotKit.
  No borra comandos, ni escribe sobre comandos con traducciones existentes.
- `python botkit_discord.py serve` escucha en loopback. Configura un proxy HTTPS
  en tu infraestructura para exponer **solo** POST /interactions, con el cuerpo
  intacto y límites de tiempo y tamaño. Nunca abras el socket Python directamente.
  Sigue la [guía de interacciones de Discord](https://docs.discord.com/developers/interactions/receiving-and-responding).
- `python botkit_discord.py worker` es un segundo proceso para avisos, tickets
  y promociones por DM (solo si las activas). Dale al bot permisos de envío donde
  anuncie y de gestión de canales en la categoría de tickets; evita Administrador.
  Discord puede requerir que autorices tu rol de staff en la configuración de
  integraciones para los comandos de moderación. El conector vuelve a verificar
  ese rol cuando se pulsa un botón.
- `python botkit_discord.py replay` lee NDJSON sintético por stdin. Usa un
  `--db` distinto al bot real y no inicies el proceso `worker` para ese archivo.

## Qué hace

- Inscripción con formulario, una plaza por cuenta y lista de espera FIFO.
  Al cancelar una plaza, entra la siguiente persona. `/lista` muestra el estado
  privado y, si `notify_promotions` está activado, intenta enviarle un único aviso
  privado. `manual_approval` exige aprobación del personal con botón.
- El staff puede cerrar/reabrir, programar, editar o cancelar avisos. El prefijo
  configurable y `renderBotMessage` permiten reutilizar mensajes. Las menciones
  automáticas se desactivan.
- Tickets privados, asignación al staff y archivo de solo lectura para quien
  lo abrió. No se borra el historial del canal. Se guardan metadatos de acciones
  del staff, no el token ni un duplicado de los mensajes del canal.
- La cola respeta el tiempo de espera que devuelve Discord en un 429.
  Una operación con respuesta ambigua pasa a `uncertain`: revisa el resultado en
  Discord antes de repetirla. `status` muestra cuántas hay en cada estado.
  El conector no borra el estado: aplica una política de retención apropiada
  y protege las copias SQLite como datos privados del evento.

La prueba local usa firmas generadas para los tests, respuestas ficticias y
un sistema de archivos temporal. No registra ni ejecuta nada en Discord real.

## Novedades del conector para eventos y operación

- En Discord, /evento-crear crea un evento separado con identificador, inicio
  Unix (segundos), cupo y minutos opcionales de oferta y check-in. Los comandos
  /evento-inscribir, /evento-estado, /evento-cancelar y /evento-checkin actúan
  solo sobre ese identificador. El flujo clásico /inscribir sigue disponible.
- Al liberarse una plaza se reserva a la siguiente cuenta. /evento-estado
  muestra el botón privado para aceptarla. Si pasa el plazo, la reserva pasa
  al siguiente. El worker hace avanzar estos plazos aunque nadie esté usando
  el bot. Con notify_promotions activado intenta avisar por DM; la oferta existe
  incluso si los mensajes privados están desactivados.
- /estado es privado para staff y muestra plazas, tickets no asignados y cola.
  /resolver-envio solo cierra incidencias después de comprobar el resultado;
  nunca reenvía un aviso. Para una apertura de ticket dudosa, entrega el ID
  del canal privado verificado. Un envío abandonado pasa a revisión aunque
  no queden otros envíos pendientes.
- Configura ticket_categories con un mapa de etiquetas a IDs de categorías y
  reminder_minutes (0 desactiva avisos). /soporte categoria:..., /reasignar
  y /reabrir-ticket son opcionales; las reaperturas conservan el canal y su
  historial. Los avisos de tickets no asignados se envían una sola vez.
- /evento-archivar marca el evento para futuras limpiezas. El comando local
  python botkit_discord.py export-event mi-evento nuevos-datos.csv exporta solo
  nombres, estados y check-in, sin IDs de Discord y sin sobrescribir archivos.
  python botkit_discord.py retain --days 90 muestra lo que se borraría.
  Añade --apply solo después de comprobar el resultado y hacer copia de SQLite.
  No elimina mensajes de Discord, eventos activos ni envíos pendientes.

Este conector se distribuye aparte: no necesitas recompilar Ebbloop para usar
BotKit 1.3.0 con Ebbloop Studio v0.6.5-alpha. Descarga el ZIP del conector y
comienza con la vista previa local. No uses la base de replay para el bot.
