# Ebbloop Studio

Descargas oficiales y documentación de Ebbloop para Windows y Linux x64. Ebbloop ejecuta programas `.ebb`; puedes usarlo para automatizar informes, procesar datos y crear aplicaciones y gráficos de ejemplo sin instalar Go.

**Versión documentada: [v0.9.0-alpha](https://github.com/MushhX/Ebbloop-Studio-Downloads/releases/tag/v0.9.0-alpha)**. Es una versión preliminar, no estable. Distribución bajo licencia [MIT](LICENSE), con manifiestos firmados Ed25519.

> **[Prueba Ebbloop online](https://mushhx.github.io/Ebbloop-Playground/)**. Ejecuta codigo real en tu navegador, sin instalar nada ni crear una cuenta. Incluye ejemplos interactivos de funciones, colecciones y CSV.

| Si quieres… | Empieza aquí |
|---|---|
| Instalarlo, usar el ZIP o comprobar una descarga | [Instalación y actualizaciones](docs/instalacion.md) |
| Escribir tu primer programa y entender la sintaxis | [Primeros pasos con Ebbloop](docs/primeros-pasos.md) |
| Crear un proyecto, depurarlo, guardar datos y empaquetarlo | [Proyectos y herramientas](docs/proyectos.md) |
| Probar IA, una web local, Discord, 2D o 3D | [Ejemplos guiados](docs/ejemplos.md) |
| Explorar qué paquetes puedo instalar | [Catálogo de paquetes](docs/catalogo-paquetes.md) |
| Novedades, ecosistema modular, vídeo y firma | [Ebbloop 0.9.0 alpha](docs/version-0.9.0.md) |
| Crear y publicar mis propios paquetes | [Guía de autoría](docs/crear-paquetes.md) |

Para las funciones del catálogo de paquetes, usa [Ebbloop Studio v0.6.5-alpha](https://github.com/MushhX/Ebbloop-Studio-Downloads/releases/tag/v0.6.5-alpha) o posterior compatible.

## Novedades de 0.9.0-alpha

- Compilación de tareas y concurrencia nativas, genéricos y transformaciones tipadas, Decimal exacto.
- Mejoras de rendimiento y memoria; nuevas herramientas de compilación, Studio, Cut, IA, backend y gráficos.
- 84 familias y 500 versiones. [Notas, medidas y límites](docs/version-0.9.0.md).

## Historial: novedades de 0.8.0-alpha

- Compilación nativa AOT para el subconjunto estático y ejecución por lotes.
- Backend SQLite concurrente, SQL tipado, colas persistentes, migraciones y planes PostgreSQL.
- IA local ONNX ampliada, ciencia, IoT y juegos 2D/3D.
- Cut, Android, VS Code 0.11.0, Playground, DevOps y herramientas de desarrollo.
- 74 familias de paquetes y 421 versiones. Sigue siendo software experimental. [Notas y límites](docs/version-0.8.0.md).

## Historial: novedades de 0.6.9-alpha

- Lenguaje e intérprete ampliados: tipos, funciones, bytecode, concurrencia acotada, herramientas y compatibilidad.
- 71 familias y 391 versiones de paquetes; el índice v3 está firmado y las 292 versiones anteriores conservan sus bytes.
- SignKit 1.1.0: 39 comandos, 8 funciones del paquete y verificador local en Studio. [Guía de SignKit](docs/signkit.md).
- Ebbloop Mobile 0.1-alpha: primera distribución APK firmada con la identidad permanente del proyecto. Es una vista previa Android sin permiso de Internet.
- Windows, Linux x64, Playground, VS Code y kit opcional para Pterodactyl.

## En un minuto

Abre una terminal en la carpeta del **ZIP extraído**:

~~~powershell
.\ebbloop.exe --version
.\ebbloop.exe .\examples\factorial.ebb
~~~

El segundo comando imprime **720**. En Linux usa `./ebbloop ./examples/factorial.ebb`.

El instalador de Windows permite seleccionar solo el intérprete, el catálogo offline y Ebbloop Cut. Incluye una muestra y puede añadir los comandos al PATH. Para seguir todos los tutoriales, usa el ZIP portátil, que contiene las carpetas `examples` y `docs`.

Este repositorio es el canal de descargas. No contiene el código fuente del motor.
