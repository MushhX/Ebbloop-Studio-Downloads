# Paquetes oficiales de Ebbloop

El catálogo es externo a Ebbloop Studio. Las versiones nuevas de paquetes
existentes se instalan de forma explícita con `ebb i nombre@versión`;
no se han cambiado los valores por defecto anteriores ni los locks de proyectos.

| Paquete | Versión | Qué puedes hacer |
| --- | --- | --- |
| textkit | 1.3.0 | Detectar duplicados con normalización y unir etiquetas limpias. |
| roster | 1.3.0 | Limitar plazas y lista de espera, mostrar desbordamiento y consultar una posición. |
| fees | 1.3.0 | Calcular tarifas por tramos y aplicar un tope. Usa unidades enteras. |
| totals | 2.3.0 | Desglosar descuentos, tarifas y total. El descuento se indica en puntos básicos. |
| mcgrid | 1.3.0 | Detectar si se cruzan dos regiones y saber qué rango de chunks ocupan. |
| modelmetrics | 1.3.0 | Evaluar predicciones con un umbral de 0 a 1000 y localizar errores. |
| mcpack | 1.2.0 | Generar manifiestos Bedrock individuales y detectar identificadores de otro namespace. |
| roundkit | 1.2.0 | Pausar y reanudar cuentas atrás y obtener el ganador de una ronda finalizada. |
| scenekit | 1.2.0 | Desplazar pistas y detectar huecos de cámara en una línea de tiempo. |
| scorekit | 1.0.0 | Generar clasificaciones con empates (1, 1, 3) y extraer ganadores. |
| timekit | 1.0.0 | Descomponer milisegundos, medir solapes y convertir un instante en fotograma. |
| inventorykit | 1.0.0 | Planear reposiciones y calcular diferencias entre el inventario esperado y contado. |
| botkit | 1.3.0 | Crear respuestas y formularios de Discord; [el conector es opcional](https://github.com/MushhX/Ebbloop-Studio-Downloads/releases/tag/botkit-v1.3.0). |

Por ejemplo:

~~~powershell
ebb i scorekit timekit inventorykit
ebb i roundkit@1.2.0 scenekit@1.2.0
ebb packages --catalog --graph totals@2.3.0
ebb packages --verify-installed
~~~

~~~ebb
import leaderboard from "pkg:scorekit@1.0.0"
let players = [record{id: "A", points: 10}, record{id: "B", points: 8},
               record{id: "C", points: 10}]
print(jsonEncode(leaderboard(players, 3)))
~~~

Los módulos de Minecraft generan y validan datos: no arrancan Paper,
no instalan un complemento ni comprueban automáticamente un mundo Bedrock.
Las métricas evalúan valores ya calculados; no entrenan un modelo por sí solas.
Las herramientas de inventario devuelven planes, no modifican existencias.

¿Quieres publicar el tuyo? Sigue la [guía de autoría](crear-paquetes.md).

Consulta también las demos de [utilidades principales](../examples/paquetes/demo.ebb) y [eventos y herramientas](../examples/paquetes/events.ebb).
