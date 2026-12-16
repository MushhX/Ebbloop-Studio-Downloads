# Ejemplos guiados de la versión 0.6.4-alpha

[Inicio](../README.md) · [Instalación](instalacion.md) · [Proyectos](proyectos.md)

Necesitas el **ZIP portátil completo**. Haz los ejercicios en una copia que puedas modificar. Los comandos se dan para PowerShell; en Linux usa `./ebbloop` y barras `/`. Elige nombres de salida que no existan.

## Datos: cruzar ventas y comparar texto

~~~powershell
.\ebbloop.exe .\examples\ticket_pivot.ebb
.\ebbloop.exe .\examples\normalized_catalog.ebb
~~~

El primer ejemplo usa `pivotSumBy` para agrupar por dos dimensiones y sumar: `{"rows":["North","South"],"columns":["Evening","Morning"],"values":[[8,-1],[0,4]]}`. Las etiquetas de ambos ejes conservan el orden en que aparecieron y el cero representa un cruce sin registros. El segundo compara formas Unicode equivalentes sin cambiar las etiquetas originales.

## IA local: de datos de ejemplo a una predicción

~~~powershell
.\ebbloop.exe ai init .\demo-ia
.\ebbloop.exe ai check .\demo-ia\ai.json
.\ebbloop.exe ai neural train --config .\demo-ia\ai.json
.\ebbloop.exe ai neural evaluate .\demo-ia\model.json .\demo-ia\test.csv --verify-splits .\demo-ia\train.csv .\demo-ia\validation.csv
.\ebbloop.exe ai neural predict .\demo-ia\model.json waiting_minutes=14 affected_users=70
~~~

La plantilla usa datos sintéticos de incidencias. `check` revisa los conjuntos sin entrenar, `train` genera el modelo, `evaluate` mide su comportamiento en el conjunto reservado y `predict` devuelve una clase para una entrada. No ajustes el modelo mirando el conjunto final. Este ejemplo entrena un clasificador tabular local, no un modelo de lenguaje. Para ensayar el reparto por sesiones, ejecuta `examples/session_split.ebb`; las filas de un grupo no se dividen, pero no se garantizan cuotas exactas.

## Web estática y Discord sin cuenta

~~~powershell
.\ebbloop.exe --allow-read --output .\directorio.html .\examples\web_directory\main.ebb
Invoke-Item .\directorio.html
.\ebbloop.exe discord replay .\examples\discord_bot\handler.ebb .\examples\discord_bot\events.ndjson
~~~

El directorio lee un JSON incluido y genera un HTML que puedes abrir sin servidor. `--allow-read` se usa porque ese programa lee sus datos. La demo de Discord reproduce eventos sintéticos y muestra las respuestas; no registra comandos, no necesita un token y no envía mensajes.

## 2D, 3D y montaje

~~~powershell
.\ebbloop.exe render .\examples\signal_beacon.ebb .\baliza.gif
.\ebbloop.exe scene3d .\examples\ascenso3d.ebb .\ascenso.glb
.\ebbloop.exe montage --allow-assets .\examples\montage\cue.ebb .\senal.zip
~~~

La baliza es un GIF. El GLB guarda la escena 3D con su movimiento y puedes importarlo en una herramienta compatible con glTF. El montaje crea un ZIP con fotogramas y audio; **no** genera un MP4 directamente. En este ejemplo el audio se sintetiza a partir de tonos definidos en el archivo `.ebb`.

## Un juego 2D en el navegador

~~~powershell
.\ebbloop.exe play .\examples\platformer\game.ebb
.\ebbloop.exe play-replay .\examples\platformer\game.ebb .\examples\platformer\faro-win.replay.json
~~~

Abre la dirección local indicada en la terminal. Recoge las tres luces y llega al faro. Pulsa **Ctrl+C** para parar el servidor local antes de ejecutar la segunda línea. La repetición muestra el resultado grabado en la terminal; no necesita servidor ni navegador. No expongas este servidor de demostración en Internet.

Si un ejemplo del ZIP hace referencia a un archivo auxiliar que no viene empaquetado (por ejemplo, texturas externas para `compose`), no lo sustituyas por un archivo cualquiera: usa los ejemplos autocontenidos de arriba.
