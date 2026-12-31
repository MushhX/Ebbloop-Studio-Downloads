# Ebbloop 0.8.0-alpha

[Descargas oficiales](https://github.com/MushhX/Ebbloop-Studio-Downloads/releases/tag/v0.8.0-alpha) · [Playground](https://mushhx.github.io/Ebbloop-Playground/)

Versión preliminar del lenguaje y ecosistema.

- Compilación AOT y bytecode estático para programas con colecciones, llamadas estáticas, genéricos, módulos declarativos y recursión de cola; `ebb batch-run` con presupuesto de ejecución. No cubre todas las formas dinámicas.
- SQL SQLite parametrizado, escrituras concurrentes, idempotencia acotada, colas durables y migraciones aditivas. PostgreSQL solo genera planes; RESP2 local probado contra fixture de protocolo.
- 19 operaciones ONNX nuevas, constantes cuantizadas convertidas a float, recuperación BM25 local y adaptador NVIDIA con consentimiento explícito; proveedor probado de forma simulada.
- Gráficos: rutas ponderadas, colisiones 2D, transformaciones de sprites, rig jerárquico 3D, luces y GLB.
- Cinco operaciones científicas Float32/64; Modbus RTU de lectura y decodificación MQTT PUBLISH. No se afirma prueba con hardware.
- Observación local de procesos/cgroups, SBOM, tendencias, revisión de configuración y planes de reversión. Windows Job Objects limitan recursos de adaptadores; no son un sandbox de red/archivos.
- Cut: FLAC/M4A, normalización EBU R128 en dos pasadas y comprobación del render. Android: biblioteca de proyectos con importación/exportación explícitas; VS Code 0.11.0 con selección estructural y acciones de código.

**Verificación:** regresión completa Windows y go vet; 56 pruebas dirigidas en Linux WSL; 421/421 versiones de paquetes verificadas en ambos sistemas; 147 ejemplos automatizados; prueba de ejecutable nativo Linux y WebAssembly; siete suites Android API 35. No se afirma validación en iOS/macOS, hardware físico ni proveedores externos reales.

Los archivos de distribución llevan manifiesto Ed25519 y SHA-256; no equivale a firma Authenticode. El APK mantiene su identidad de firma oficial.
