# Ebbloop Studio

Descargas oficiales y documentación de Ebbloop para Windows y Linux x64. Ebbloop ejecuta programas `.ebb`; puedes usarlo para automatizar informes, procesar datos y crear aplicaciones y gráficos de ejemplo sin instalar Go.

**Versión documentada: [v0.6.8-alpha](https://github.com/MushhX/Ebbloop-Studio-Downloads/releases/tag/v0.6.8-alpha)**. Es una versión preliminar, no estable. Distribución bajo licencia [MIT](LICENSE), con manifiestos firmados Ed25519.

> **[Prueba Ebbloop online](https://mushhx.github.io/Ebbloop-Playground/)**. Ejecuta codigo real en tu navegador, sin instalar nada ni crear una cuenta. Incluye ejemplos interactivos de funciones, colecciones y CSV.

| Si quieres… | Empieza aquí |
|---|---|
| Instalarlo, usar el ZIP o comprobar una descarga | [Instalación y actualizaciones](docs/instalacion.md) |
| Escribir tu primer programa y entender la sintaxis | [Primeros pasos con Ebbloop](docs/primeros-pasos.md) |
| Crear un proyecto, depurarlo, guardar datos y empaquetarlo | [Proyectos y herramientas](docs/proyectos.md) |
| Probar IA, una web local, Discord, 2D o 3D | [Ejemplos guiados](docs/ejemplos.md) |
| Explorar qué paquetes puedo instalar | [Catálogo de paquetes](docs/catalogo-paquetes.md) |
| Novedades, ecosistema modular, vídeo y firma | [Ebbloop 0.6.8 alpha](docs/version-0.6.8.md) |
| Crear y publicar mis propios paquetes | [Guía de autoría](docs/crear-paquetes.md) |

Para las funciones del catálogo de paquetes, usa [Ebbloop Studio v0.6.5-alpha](https://github.com/MushhX/Ebbloop-Studio-Downloads/releases/tag/v0.6.5-alpha) o posterior compatible.

## Novedades de 0.6.8-alpha

- Panel rediseñado en sus 12 secciones; modo claro/oscuro y navegación móvil.
- 69 paquetes, 292 versiones en el catálogo firmado v3; se conserva el catálogo anterior.
- Security Pro, cambios del lenguaje, intérprete, herramientas y Ebbloop Cut.
- Extensión VS Code 0.9.3 y Playground sin instalación.

## En un minuto

Abre una terminal en la carpeta del **ZIP extraído**:

~~~powershell
.\ebbloop.exe --version
.\ebbloop.exe .\examples\factorial.ebb
~~~

El segundo comando imprime **720**. En Linux usa `./ebbloop ./examples/factorial.ebb`.

El instalador de Windows permite seleccionar solo el intérprete, el catálogo offline y Ebbloop Cut. Incluye una muestra y puede añadir los comandos al PATH. Para seguir todos los tutoriales, usa el ZIP portátil, que contiene las carpetas `examples` y `docs`.

Este repositorio es el canal de descargas. No contiene el código fuente del motor.
