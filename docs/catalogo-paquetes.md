# Paquetes oficiales de Ebbloop

El catálogo es externo a Ebbloop Studio. Las versiones nuevas de paquetes
existentes se instalan de forma explícita con `ebb i nombre@versión`;
no se han cambiado los valores por defecto anteriores ni los locks de proyectos.

| Paquete | Versión | Qué puedes hacer |
| --- | --- | --- |
| textkit | 1.5.0 | Etiquetas Unicode, búsqueda, conteo, agrupación y truncado por grafemas. |
| roster | 1.5.0 | Gestionar plazas, ausencias, entradas y bajas; formar grupos y revisar la asistencia. |
| fees | 1.5.0 | Tarifas por lote, puntos base, topes y comparativas. |
| totals | 2.5.0 | Calcular lineas, abonos limitados, pagos pendientes y promedios. |
| mcgrid | 1.6.0 | Calcular distancias, intersecciones, dimensiones, traslados y límites de regiones. |
| modelmetrics | 1.5.0 | Evaluar especificidad, prevalencia, medias equilibradas, errores de regresión y calibración. |
| mcpack | 1.4.0 | Comparar versiones, validar manifiestos, detectar UUID repetidos y preparar referencias de mundos. |
| roundkit | 1.5.0 | Gestionar incorporaciones, estados en lote, eliminaciones y consultas de asistencia. |
| scenekit | 1.5.0 | Consultar marcadores, medir pistas, mover escenas y detectar solapes o huecos. |
| scorekit | 1.3.0 | Gestionar puntuaciones, clasificaciones densas, cortes, empates y evolución. |
| timekit | 1.4.0 | Fotogramas, alineacion y ajuste de intervalos con margenes y origen relativo. |
| inventorykit | 1.3.0 | Disponibilidad, reservas, faltantes, caducidad y conciliacion por SKU. |
| statskit | 1.3.0 | Resumen, promedios, desviación absoluta y comparación de pares. |
| dataquality | 1.4.0 | Auditar columnas con cabeceras repetidas, espacios y diferencias entre listas. |
| bracketkit | 1.2.0 | Avanzar cuadros de torneo, comprobar resultados y mostrar cruces o pases automáticos. |
| tilekit | 1.2.0 | Analizar mapas de casillas, medir rutas y transformar tableros transitables. |
| splitkit | 1.1.0 | Repartos iguales, cuotas, porcentajes y comprobaciones de conciliacion. |
| tablekit | 1.5.0 | Seleccionar filas por intervalos numéricos y calcular totales de una columna. |
| botkit | 1.6.0 | Comandos, moderación local y filtrado explícito de campos antes de registrar eventos. |
| schedulekit | 1.2.0 | Disponibilidad, huecos con margen, reservas consecutivas y mayor hueco libre. |
| votekit | 1.1.0 | Calcular participación, mayorías, desempates, segunda vuelta y resultados por opción. |
| colorlab | 1.1.0 | Mezcla, paletas, composión alfa, empaquetado RGB e indicadores de luminosidad. |
| questkit | 1.1.0 | Editar progreso, localizar objetivos, calcular pendientes y desbloquear objetivos por requisitos. |
| soundkit | 1.1.0 | Tempo, compases, subdivisiones, retardos, frecuencias de muestreo y ventanas de audio. |
| spawnkit | 1.1.0 | Validar pesos, consultar probabilidades, excluir entradas y preparar tablas de aparición. |
| budgetkit | 1.0.0 | Comparar consumo y cupos, detectar excesos y repartir unidades sin sobrantes ocultos. |
| windowkit | 1.0.0 | Preparar ventanas de datos completas o parciales para informes y series. |
| configaudit | 1.0.0 | Revisar controles declarados: cifrado, MFA, copias, registros y privilegios. |
| integritykit | 1.0.0 | Comparar huellas SHA-256 publicadas y comprobar contenido de texto sin ejecutar archivos. |
| progresskit | 1.0.0 | Medir avance ponderado, cuotas cumplidas, hitos y trabajo pendiente. |
| batchkit | 1.0.0 | Planificar rangos, lotes y progreso de procesamiento sin ejecutar tareas. |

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
- [Audio, Minecraft y eventos](../examples/paquetes/audio-minecraft-y-eventos.ebb).
- [API de colorlab 1.1.0](../examples/paquetes/api-ampliada-1/colorlab.ebb).
- [API de questkit 1.1.0](../examples/paquetes/api-ampliada-1/questkit.ebb).
- [API de schedulekit 1.1.0](../examples/paquetes/api-ampliada-1/schedulekit.ebb).
- [API de soundkit 1.1.0](../examples/paquetes/api-ampliada-1/soundkit.ebb).
- [API de spawnkit 1.1.0](../examples/paquetes/api-ampliada-1/spawnkit.ebb).
- [API de botkit-routing](../examples/paquetes/api-ampliada-2/botkit-routing.ebb).
- [API de botkit](../examples/paquetes/api-ampliada-2/botkit.ebb).
- [API de mcgrid](../examples/paquetes/api-ampliada-2/mcgrid.ebb).
- [API de mcpack](../examples/paquetes/api-ampliada-2/mcpack.ebb).
- [API de roundkit-match](../examples/paquetes/api-ampliada-2/roundkit-match.ebb).
- [API de roundkit](../examples/paquetes/api-ampliada-2/roundkit.ebb).
- [API de scenekit](../examples/paquetes/api-ampliada-2/scenekit.ebb).
- [API de bracketkit](../examples/paquetes/api-ampliada-3/bracketkit.ebb).
- [API de roster](../examples/paquetes/api-ampliada-3/roster.ebb).
- [API de scorekit](../examples/paquetes/api-ampliada-3/scorekit.ebb).
- [API de tilekit](../examples/paquetes/api-ampliada-3/tilekit.ebb).
- [API de votekit](../examples/paquetes/api-ampliada-3/votekit.ebb).
- [API de dataquality](../examples/paquetes/api-ampliada-4/dataquality.ebb).
- [API de modelmetrics](../examples/paquetes/api-ampliada-4/modelmetrics.ebb).
- [API de statskit](../examples/paquetes/api-ampliada-4/statskit.ebb).
- [API de tablekit](../examples/paquetes/api-ampliada-4/tablekit.ebb).
- [API de textkit](../examples/paquetes/api-ampliada-4/textkit.ebb).
- [API de fees-part](../examples/paquetes/api-ampliada-5/fees-part.ebb).
- [API de fees](../examples/paquetes/api-ampliada-5/fees.ebb).
- [API de inventorykit-part](../examples/paquetes/api-ampliada-5/inventorykit-part.ebb).
- [API de inventorykit](../examples/paquetes/api-ampliada-5/inventorykit.ebb).
- [API de splitkit-part](../examples/paquetes/api-ampliada-5/splitkit-part.ebb).
- [API de splitkit](../examples/paquetes/api-ampliada-5/splitkit.ebb).
- [API de timekit-part](../examples/paquetes/api-ampliada-5/timekit-part.ebb).
- [API de timekit](../examples/paquetes/api-ampliada-5/timekit.ebb).
- [API de totals-part](../examples/paquetes/api-ampliada-5/totals-part.ebb).
- [API de totals](../examples/paquetes/api-ampliada-5/totals.ebb).

## Ejemplo: informe de asistencia con tres paquetes

[Descarga el ejemplo de asistencia](../examples/paquetes/asistencia-integrada.ebb).
Usa BotKit para resolver un alias, Roster para comparar confirmados con llegadas
y TableKit para exportar CSV. No conecta con Discord ni necesita credenciales.

~~~powershell
ebb i botkit@1.5.0 roster@1.5.0 tablekit@1.2.0
ebb packages --verify-installed
ebb run asistencia-integrada.ebb
~~~

El instalador fija en el mismo archivo de bloqueo las versiones 1.2.0, 1.3.0
y 1.4.0 de TextKit que requiere cada dependencia. Cada paquete usa su versión
fijada. Instalar sin @version conserva la versión por defecto del catálogo;
no implica instalar la versión más nueva de la tabla anterior.

### Lotes, progreso y utilidades de agenda

- [API de batchkit](../examples/paquetes/api-ampliada-6/batchkit.ebb).
- [API de progresskit](../examples/paquetes/api-ampliada-6/progresskit.ebb).
- [API de schedulekit](../examples/paquetes/api-ampliada-6/schedulekit.ebb).
- [API de tablekit](../examples/paquetes/api-ampliada-6/tablekit.ebb).
- [API de timekit](../examples/paquetes/api-ampliada-6/timekit.ebb).

### Integridad, auditoria y campos privados

- [API de botkit](../examples/paquetes/api-ampliada-7/botkit.ebb).
- [API de configaudit](../examples/paquetes/api-ampliada-7/configaudit.ebb).
- [API de dataquality](../examples/paquetes/api-ampliada-7/dataquality.ebb).
- [API de integritykit](../examples/paquetes/api-ampliada-7/integritykit.ebb).
- [API de tablekit](../examples/paquetes/api-ampliada-7/tablekit.ebb).

### Ventanas de datos, cupos y operaciones de tablas

- [API de budgetkit](../examples/paquetes/api-ampliada-8/budgetkit.ebb).
- [API de dataquality](../examples/paquetes/api-ampliada-8/dataquality.ebb).
- [API de statskit](../examples/paquetes/api-ampliada-8/statskit.ebb).
- [API de tablekit](../examples/paquetes/api-ampliada-8/tablekit.ebb).
- [API de windowkit](../examples/paquetes/api-ampliada-8/windowkit.ebb).
