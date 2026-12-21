# Ebbloop Studio 0.6.7 alpha

[Descargar la versión](https://github.com/MushhX/Ebbloop-Studio-Downloads/releases/tag/v0.6.7-alpha)

## Lenguaje

- Tuplas heterogéneas tipadas, desestructuración anidada y patrones.
- Decimal exacto con redondeos explícitos: decimal, decimalRound, decimalMul y decimalDiv.
- Secuencias perezosas con sequenceRange, sequenceMap, sequenceFilter, sequenceTake y sequenceFold.
- Motor experimental escalar con `ebb bytecode --profile scalar archivo.ebb`.
- Ejecuciones independientes en paralelo: `ebb parallel --jobs 2 a.ebb b.ebb`.
- Límites de pasos, filas y memoria lógica en `ebb run --json`; no equivale a un límite de memoria del proceso.
- Compilación incremental de módulos, renombrado semántico entre entradas y perfilador `ebb bench functions --heap`.

## Ecosistema modular

Abre `ebb panel`. El intérprete permanece separado del catálogo de paquetes y del editor.
En Windows el instalador ofrece perfiles Solo intérprete, Recomendado y Completo.
En Linux el ZIP contiene binarios independientes y `linux-install/` con un instalador
offline por usuario. FFmpeg se instala aparte para exportar vídeos.

`ebb video` abre Cut 0.3.0-alpha: pistas adicionales, recortes y proxies,
fotogramas clave, disoluciones, fundidos, mezcla de audio, subtítulos,
exportación MP4 y proyectos editables `.ebbcut`.

En Ecosistema puedes comprobar un módulo, instalar una versión compatible con
su manifiesto firmado y regresar a la versión anterior sin reinstalar el
intérprete. Los ZIP de módulos incluyen archivos y manifiestos firmados.

## Paquetes y seguridad

184 versiones en 51 nombres de paquete. Los paquetes viven en la [rama packages](https://github.com/MushhX/Ebbloop-Studio-Downloads/tree/packages);
no tienen etiquetas de publicación individuales. El índice legacy se mantiene para versiones anteriores; 0.6.7 consulta registry-v2.json y verifica su firma Ed25519. Los nuevos requieren 0.6.7;
las versiones anteriores y sus hashes permanecen intactos.

~~~powershell
ebb packages --catalog
ebb i captionkit@1.1.0
ebb i cutkit@1.1.0
~~~

La licencia principal es MIT. Las licencias de dependencias y el inventario
de procedencia están incluidos en los ZIP. La firma Ed25519 oficial protege
las sumas de descarga. Consulta [instalación y verificación](instalacion.md).
