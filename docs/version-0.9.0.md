# Ebbloop 0.9.0-alpha

[Descargas oficiales](https://github.com/MushhX/Ebbloop-Studio-Downloads/releases/tag/v0.9.0-alpha) · [Playground](https://mushhx.github.io/Ebbloop-Playground/)

Esta versión preliminar amplía el lenguaje, compilador y ecosistema, con el foco en ejecutar más código como binario nativo y reducir el consumo sin relajar los límites de seguridad.

## Lenguaje y compilador

- Genéricos, recursión no terminal y mutua, funciones estáticas con capturas independientes, valores nominales y nuevas transformaciones tipadas de listas: List::map, List::mapIndexed, List::tryMap y List::tryMapIndexed.
- Task[T] nativo con deferTask, delayTask, awaitTask y awaitTasks; grupos await heterogéneos. Once operaciones paralelas compiladas directamente, con concurrencia acotada, cancelación y resultados en orden.
- Aritmética Decimal exacta, agregaciones especializadas y optimización de rangos, secuencias, diccionarios, reducción de asignaciones y arranque.
- Compilación directa Go AOT para el subconjunto estático soportado, artefactos Windows/Linux y WebAssembly/WASI. No todas las formas dinámicas están cubiertas. El modo AOT requiere un Go local y las fuentes coincidentes del motor; el intérprete distribuido se ejecuta sin instalar Go.

## Ecosistema

- 84 familias y 500 versiones registradas, 79 versiones adicionales conservando los 421 paquetes publicados de 0.8.0.
- IA local: operaciones ONNX adicionales, CNN acotadas, LayerNormalization y búsqueda híbrida local.
- Backend: colas durables, caché/eventos persistentes SQLite, contratos y exportación OpenAPI 3.1, validación de API local.
- Datos y ciencia: TOML, YAML, XML, JSON Patch/Merge, FFT, álgebra lineal y nuevos paquetes científicos.
- Studio: constructor visual de aplicaciones offline, revisión de código, pruebas y perfilador; LSP y herramientas de editor ampliadas.
- Cut: proxies, stems de audio, transiciones y edición temporal; Scene3D: mallas, luces animadas, materiales, atlas y análisis de escena.
- Android: flujo offline de proyectos, reemplazo supervisado, diferencias y casos de regresión.

## Rendimiento medido

En cuatro pruebas locales de consola con las mismas entradas y resultados, los ejecutables nativos superaron a PHP 8.3.36 con y sin tracing JIT. Ejemplo de tareas: mediana 30,7 ms en Ebbloop nativo frente a 111,3 ms en PHP sin JIT, 127,2 ms con JIT. Memoria de trabajo muestreada: 6,5 MiB frente a 11,8 MiB en PHP sin JIT. Son mediciones locales, no una comparación global de lenguajes; el benchmark HTTP con JIT no pasó todos los criterios estrictos de estabilidad y no se evalúa HTTP nativo.

## Verificación del candidato

Regresión completa de Windows: 4.952 pruebas aprobadas, 33 omitidas y 0 fallos, 29 paquetes de Go aprobados. Pruebas dirigidas del compilador, ejecución nativa Windows/Linux y race detector Linux. 40 contratos de compatibilidad con versiones anteriores, 500 versiones del catálogo verificadas y tres ejecutables nativos de ejemplo comparados con el intérprete. Instalación Windows mínima y actualización completa desde 0.8.0, actualización/rollback Linux y actualización Android en emulador con el mismo certificado y versionCode 2, verificadas. Extensión VS Code 0.12.0 probada en editor real. Playground con WebAssembly 0.9 validado en Chrome real: diez ejecuciones a 390 y 1440 píxeles, sin solicitudes externas. La validación no equivale a una certificación de producción.

## Distribución y límites

Alpha experimental. Las distribuciones oficiales se verifican con SHA-256 y firma Ed25519; no es Authenticode de Windows. No se afirma uso físico iOS/macOS, hardware real, firma Apple ni seguridad certificada en producción. Mantén una copia de tus proyectos y consulta la guía de instalación antes de actualizar.
