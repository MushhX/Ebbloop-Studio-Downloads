# Paquetes oficiales de Ebbloop

El catálogo es externo a Ebbloop Studio. Las versiones nuevas de paquetes
existentes se instalan de forma explícita con `ebb i nombre@versión`;
no se han cambiado los valores por defecto anteriores ni los locks de proyectos.

| Paquete | Versión | Qué puedes hacer |
| --- | --- | --- |
| textkit | 1.4.0 | Detectar duplicados normalizados, unir etiquetas limpias y sugerir etiquetas por prefijo. |
| roster | 1.4.0 | Comparar altas y bajas entre listas, limitar plazas y consultar la posición de espera. |
| fees | 1.4.0 | Calcular tarifas con hasta 32 tramos ordenados y un tope en unidades enteras. |
| totals | 2.4.0 | Desglosar descuentos, tarifas, impuestos con el tipo que indiques y total. |
| mcgrid | 1.4.0 | Comprobar regiones y enumerar los chunks que cubren con un límite explícito. |
| modelmetrics | 1.4.0 | Comparar varios umbrales de 0 a 1000 con precisión, recuperación y F1; localizar errores. |
| mcpack | 1.3.0 | Generar manifiestos Bedrock y distinguir dependencias que faltan de dependencias con versión incorrecta. |
| roundkit | 1.3.0 | Pausar y reanudar cuentas atrás, gestionar bajas entre rondas y obtener el ganador. |
| scenekit | 1.3.0 | Consultar qué pistas están activas, detectar huecos de cámara y obtener el final de una pista. |
| scorekit | 1.2.0 | Comparar posiciones entre dos clasificaciones y separar nuevas altas de mejoras. |
| timekit | 1.2.0 | Calcular fotogramas a velocidad entera o fraccionaria, como 30000/1001. |
| inventorykit | 1.2.0 | Planear reposiciones, valorar existencias y calcular compras en cajas completas. |
| statskit | 1.1.0 | Resumir series, calcular percentiles y contar muestras por intervalos discretos con desbordes. |
| dataquality | 1.1.0 | Detectar duplicados normalizados, filas irregulares y celdas obligatorias que faltan. |
| bracketkit | 1.1.0 | Preparar cruces con pases y comprobar que el ganador pertenece al cruce. |
| tilekit | 1.1.0 | Consultar rutas y comprobar si un objeto rectangular cabe en casillas transitables. |
| splitkit | 1.0.0 | Repartir unidades enteras por pesos sin perder el total; los empates conservan el orden. |
| tablekit | 1.1.0 | Proyectar columnas y localizar filas por su texto normalizado. |
| botkit | 1.3.0 | Crear respuestas y formularios de Discord; [el conector es opcional](https://github.com/MushhX/Ebbloop-Studio-Downloads/releases/tag/botkit-v1.3.0). |
| schedulekit | 1.0.0 | Buscar el primer hueco de un horario diario a partir de intervalos ocupados. |
| votekit | 1.0.0 | Contar votos válidos, rechazar votos dobles y devolver todos los empates. |
| colorlab | 1.0.0 | Mezclar colores RGB en unidades enteras y exportarlos como hexadecimal. |
| questkit | 1.0.0 | Medir objetivos completados, ponderar su avance y listar los que faltan. |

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

## Ejemplos

Consulta también las demos de [utilidades principales](../examples/paquetes/demo.ebb) y [eventos y herramientas](../examples/paquetes/events.ebb).
Ejemplo de este lote: [estadística, datos y eventos](../examples/paquetes/datos-y-metricas.ebb).
Ejemplo de Minecraft y torneos: [mapas y eventos](../examples/paquetes/mapas-y-eventos.ebb).
Ejemplo de repartos y tablas: [tablas y facturas](../examples/paquetes/tablas-y-facturas.ebb).
- [Horarios, votos y mapas](../examples/paquetes/horarios-votos-y-mapas.ebb).
- [Colores, progreso y recursos](../examples/paquetes/colores-progreso-y-recursos.ebb).
