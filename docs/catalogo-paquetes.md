# Paquetes oficiales de Ebbloop

El catálogo es externo a Ebbloop Studio. Las versiones nuevas de paquetes
existentes se instalan de forma explícita con `ebb i nombre@versión`;
no se han cambiado los valores por defecto anteriores ni los locks de proyectos.

Esta tabla describe el catálogo oficial firmado de 0.8.0-alpha (74 familias, 421 versiones). La firma no acredita capacidades de red ni seguridad del código. Las descripciones son por familia; usa `ebb packages --catalog --search "función" --latest --offline --registry registry` y comprueba la API de la versión que importas.

| Paquete | Última versión local | Predeterminada | Qué puedes hacer |
| --- | --- | --- | --- |
| accessreview | 1.4.0 | 1.0.0 | Comparar permisos observados con accesos aprobados |
| agentkit | 1.5.0 | 1.0.0 | Memoria local de agentes, caducidad, políticas explícitas y planificación, dependencias y presupuesto de herramientas, recuperacion vectorial cuantizada |
| animationkit | 1.7.0 | — | Animación por claves, ciclos, transiciones y contacto plantado Interpolación quíntica suave y curvas de tres ejes. |
| audiometerkit | 1.3.0 | 1.0.0 | Medir picos, RMS y silencios en muestras PCM16, sesgo DC y compatibilidad estéreo/mono |
| audittrail | 1.4.0 | 1.0.0 | Resumir eventos defensivos de auditoría sin conectarse a servidores |
| batchkit | 1.3.0 | 1.0.0 | Rangos, lotes y progreso de procesamiento Paginación de lotes pendientes a gran escala. |
| botkit | 1.29.0 | 1.19.0 | Bots: embeds, menús, tickets, comunidad, economía y revisión de aprobaciones, planificación de flujos dependientes, aforo y recordatorios consentidos Auditoría de precedencia de permisos de canal y cambios propuestos. Revisión de retención de tickets. |
| botops | 1.17.0 | 1.7.0 | Operaciones, fiabilidad, moderación, comunidad y revisión de aprobaciones de bots, planificación de flujos dependientes, aforo y recordatorios consentidos Auditoría de precedencia de permisos de canal y cambios propuestos. Revisión de retención de tickets. |
| bracketkit | 1.3.0 | 1.0.0 | Cruces y pases automáticos de torneos |
| budgetkit | 1.2.0 | 1.0.0 | Consumo, cupos y reparto de unidades con pesos, mínimos y límites |
| captionkit | 1.7.0 | 1.1.0 | Repartir subtítulos y medir su velocidad de lectura |
| chapterkit | 1.2.0 | 1.1.0 | Crear capítulos de vídeo y consultar intervalos |
| cloudguard | 1.1.0 | — | Revisar evidencia de recursos de nube exportados, sin acceso en vivo |
| colorlab | 1.4.0 | 1.0.0 | Paletas, mezclas, color RGB y contraste |
| configaudit | 1.10.0 | 1.0.0 | Comprobar controles declarados de configuración |
| containerguard | 1.2.0 | — | Revisar metadatos de contenedores y configuración exportada; plan escalonado de sustitución y disponibilidad |
| cutkit | 1.5.0 | 1.1.0 | Edición y montaje: proyectos Cut, cortes y posiciones temporales |
| dataquality | 1.12.0 | 1.0.0 | Validar encabezados y diferencias entre datos, relaciones, deriva de esquema y claves compuestas |
| dependencyaudit | 1.2.0 | — | Revisar dependencias declaradas y construir inventarios SBOM, cobertura y antigüedad de evidencia |
| editlistkit | 1.3.0 | 1.0.0 | Validar cortes, pistas y ventanas de edición Extracción y borrado en cadena sincronizado de varios carriles. |
| fees | 1.6.0 | 1.0.0 | Tarifas, topes y comparativas |
| fileguard | 1.2.0 | — | Revisar evidencia e historial de integridad de archivos, huellas canónicas y cobertura de migración |
| incidentkit | 1.1.0 | — | Organizar incidentes, transiciones y planes de respuesta, plazos SLA y cola de revision |
| integritykit | 1.3.0 | 1.0.0 | Verificar huellas SHA-256 de texto |
| inventorykit | 1.8.0 | 1.0.0 | Existencias, reservas y conciliación por SKU |
| iotkit | 1.1.0 | 1.0.0 | Modbus RTU de lectura, filtros y decodificación MQTT, calibración, registros y lotes de sensores. |
| layoutkit | 1.3.0 | 1.0.0 | Calcular encuadre, zonas seguras y distribución adaptable Cuadrículas adaptables con tarjetas de varias filas y columnas. |
| logguard | 1.2.0 | — | Revisar autenticación deslizante, recuperación y señales defensivas locales |
| loglens | 1.2.0 | 1.0.0 | Consultas y resúmenes de registros locales. |
| mcgrid | 1.12.0 | 1.0.0 | Coordenadas, regiones, chunks recortados y revisión de reglas de Minecraft |
| mcpack | 1.9.0 | 1.0.0 | Manifiestos de plugins y addons de Minecraft, dependencias de plugins Java y rutas portables Auditoría de superposición de packs y archivos reemplazados. |
| modelmetrics | 1.15.0 | 1.0.0 | Evaluación de modelos: calibración, AUC, ranking, umbrales y recuperación, recuperacion vectorial cuantizada; predicción conformal y conjuntos de incertidumbre |
| netwatch | 1.7.0 | 1.0.0 | Detectar patrones en registros del firewall sin conectarse a la red |
| physicskit | 1.2.0 | 1.0.0 | Colisiones 3D continuas, planificación de pasos fijos y desplazamiento 2D por ejes sin atravesar obstáculos. |
| policycheck | 1.2.0 | 1.0.0 | Validar que un informe cumple una política de auditoría Comparación de evidencias y regresiones entre auditorías. |
| privacykit | 1.3.0 | 1.0.0 | Privacidad de campos y destinos |
| progresskit | 1.2.0 | 1.0.0 | Hitos, progreso ponderado y cuotas Estimación de avance basada en observaciones reales y detección de datos obsoletos. |
| questkit | 1.3.0 | 1.0.0 | Progreso y requisitos de misiones |
| releaseguard | 1.3.0 | 1.0.0 | Comprobar manifiestos, dependencias y licencias, evidencia por artefacto y reproducibilidad |
| replaykit | 1.3.0 | 1.0.0 | Programar una reproducción local con reloj virtual Paginación de eventos con cursor y detección de datos cambiados. |
| reportkit | 1.2.0 | 1.0.0 | Generar informes HTML autónomos de tablas e indicadores Informes JSON y tablas CSV/TSV con protección de fórmulas. |
| reviewcalendar | 1.3.0 | 1.0.0 | Vencimientos y calendario de revisiones defensivas |
| roster | 1.6.0 | 1.0.0 | Asistencia, cupos, grupos y listas de espera |
| roundkit | 1.7.0 | 1.0.0 | Rondas, eliminaciones y asistencia a eventos |
| routekit | 1.2.0 | 1.0.0 | Validar campos y parámetros de consultas HTTP, rutas seguras y revisión de acceso |
| ruletestkit | 1.2.0 | 1.0.0 | Contrastar reglas defensivas con ejemplos etiquetados |
| scenekit | 1.14.0 | 1.0.0 | Marcadores, líneas de tiempo y planificación audiovisual racional, revisión de encuadre 3D |
| schedulekit | 1.6.0 | 1.0.0 | Horario, reservas y huecos con margen, disponibilidad de grupos y quorum |
| schemakit | 1.2.0 | 1.0.0 | Validar esquemas CSV/JSON y formas de matrices sin exponer los datos |
| scorekit | 1.4.0 | 1.0.0 | Puntuaciones, clasificaciones y empates |
| secretguard | 1.1.0 | — | Revisar metadatos de exposición, rotación y almacenamiento de secretos |
| securityautomation | 1.1.0 | — | Evaluar políticas defensivas y calendarios de revisión Planificación de auditorías autorizadas con exclusión por objetivo y revisión de bloqueos caducados. |
| securitylab | 1.1.0 | — | Practicar controles defensivos con datos ficticios |
| securitysuite | 1.4.0 | — | Combinar informes defensivos, evidencia y controles de aprobación |
| serieskit | 1.4.0 | 1.0.0 | Series temporales, umbrales, huecos y remuestreo con procedencia |
| signalkit | 1.2.0 | 1.0.0 | Espectro, señales, convolución, Cholesky, mínimos cuadrados, rango numérico y autovalores simétricos. |
| signkit | 1.1.0 | 1.1.0 | Firma y verificación de aplicaciones, huellas, vigencia de certificados, consenso y lotes |
| soundkit | 1.4.0 | 1.0.0 | Tempo, compases, muestras, fundidos y sincronía de audio Envolventes de reducción de volumen para diálogos. |
| spawnkit | 1.3.0 | 1.0.0 | Probabilidades y tablas de aparición |
| splitkit | 1.2.0 | 1.0.0 | Repartos, cuotas y porcentajes |
| statskit | 1.11.0 | 1.0.0 | Promedios, resúmenes exactos, cuartiles y comparación de pares, histogramas y cambios de distribución |
| surveykit | 1.1.0 | 1.0.0 | Resumir encuestas anónimas, distribución Likert y NPS |
| tablekit | 1.13.0 | 1.0.0 | Filtrar y transformar tablas de datos |
| testkit | 1.2.0 | 1.0.0 | Fixtures de texto, comparación y pruebas parametrizadas. Pruebas numéricas con tolerancia absoluta. |
| textkit | 1.6.0 | 1.0.0 | Normalización Unicode y etiquetas |
| tilekit | 1.4.0 | 1.0.0 | Rutas y transformación de mapas de casillas, rutas minimas y conectividad |
| timecodekit | 1.3.0 | 1.0.0 | Conversión exacta de fotogramas y códigos de tiempo, incluido drop-frame |
| timekit | 1.5.0 | 1.0.0 | Fotogramas e intervalos temporales |
| totals | 2.6.0 | 2.0.0 | Totales, abonos y pagos pendientes |
| uikit | 1.6.0 | 1.0.0 | Componentes web accesibles, formularios, paneles locales y páginas de trabajo Catálogo de tarjetas adaptable, paginado y accesible. Cronología accesible de hitos. |
| votekit | 1.3.0 | 1.0.0 | Participación, mayorías y desempates |
| vulnerabilitykit | 1.1.0 | — | Priorizar vulnerabilidades según metadatos de evidencia Cola de remediación y revisión de riesgos aceptados con fecha de caducidad. |
| webaudit | 1.2.0 | — | Revisar evidencia de seguridad web y observaciones proporcionadas |
| windowkit | 1.4.0 | 1.0.0 | Ventanas paginadas, huecos, solapamientos y resúmenes de series |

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

## Buscar paquetes sin instalarlos (vista previa)

~~~powershell
ebb packages --catalog --search "csv tablas" --latest
ebb packages --catalog --search "música" --json
ebb packages --catalog --search "tablekit@1.7.0" --registry registry --offline
~~~

El buscador y el panel usan la misma guía de temas en español e inglés.
Los términos se combinan y no necesitan mayúsculas ni tildes. Las
referencias con @ se comparan exactamente. Usa --latest para mostrar la versión
más reciente de cada paquete o --defaults para mostrar la predeterminada.
Sin coincidencias, el JSON
conserva su formato y devuelve una lista vacía. Esto solo consulta el
catálogo; no descarga ni instala los paquetes.
