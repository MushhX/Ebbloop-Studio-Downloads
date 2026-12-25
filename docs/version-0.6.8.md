# Ebbloop Studio 0.6.8-alpha

Disponible para Windows y Linux x64; licencia MIT. Esta es una versión experimental, no estable.

## Novedades
- **Studio:** rediseño completo de las 12 secciones del panel, diseño adaptable, navegación por teclado, tema claro/oscuro, editor, consola, catálogo y panel de seguridad.
- **Lenguaje e intérprete:** declaraciones con tipos, inferencia contextual, optimizaciones de bytecode, ejecución paralela acotada y mejoras de diagnóstico, formato y pruebas.
- **Ecosistema:** 69 paquetes y 292 versiones, 108 nuevas respecto al catálogo público de 0.6.7. Índice v3 con firma Ed25519; los índices anteriores permanecen intactos.
- **Security Pro:** revisión defensiva de código/configuración y metadatos, integridad de archivos, dependencias/SBOM, avisos OSV/NVD, informes locales, análisis de evidencias de contenedores y cloud, y laboratorios ficticios. No es una garantía de seguridad ni un escáner ofensivo.
- **Cut:** edición no destructiva, transiciones de audio, recortes enlazados, sincronización, tiempos exactos, subtítulos y mejoras de renderizado.
- **Playground y VS Code:** ejecución WebAssembly, trabajo offline y herramientas del editor 0.9.3.

## Descargas y compatibilidad
Usa el instalador Windows o los ZIP portátiles firmados. Los módulos de Cut y catálogo pueden sustituirse por separado usando los manifiestos compatibles. Para Linux se ofrece un paquete gestionado opcional; requiere Python 3. FFmpeg es una dependencia externa para exportar vídeo. El APK Android sigue siendo una vista de pruebas con clave de QA, no una distribución pública soportada. No se declaran macOS/iOS/ARM como plataformas verificadas.

Comprueba `SHA256SUMS.txt` y `SHA256SUMS.ed25519` antes de ejecutar. La firma de los manifiestos no es Authenticode. Las versiones anteriores siguen disponibles. Consulta [instalación y actualizaciones](instalacion.md).
