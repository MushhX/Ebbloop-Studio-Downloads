# Ebbloop Studio 0.6.9-alpha

Nueva versión preliminar de Ebbloop. Licencia MIT. No es una versión estable.

## Novedades

- **Lenguaje e intérprete:** tipos nominales y genéricos, recursión y bytecode, operaciones numéricas, concurrencia acotada, diagnósticos, depurador y herramientas de editor.
- **Ecosistema:** 71 familias y 391 versiones en el catálogo local y firmado; se añaden 99 versiones respecto a 0.6.8, sin reescribir los paquetes publicados previamente.
- **SignKit 1.1.0:** 39 comandos. Firma Ed25519, claves cifradas, múltiples firmantes, manifiestos exactos, JKS/PKCS12, APK/AAB, Authenticode, inspección de IPA y perfiles. El panel verifica firmas Ed25519 sin subir archivos. [Guía de SignKit](signkit.md).
- **Bots, seguridad, vídeo y diseño:** paquetes ampliados, Componentes V2, revisión defensiva, funciones audiovisuales y editor local.
- **Android:** Ebbloop Mobile 0.1-alpha incluye el motor 0.6.9-alpha y se distribuye con su primera firma Android permanente. APK directo; no se publica en Play Store. Vista previa sin permiso INTERNET; no se ha verificado en un móvil físico.
- **Herramientas:** instalador Windows, ZIP para Windows/Linux x64, módulos, paquete gestionado Linux, VS Code, Playground y kit opcional de Pterodactyl.

## Descarga y comprobación

Los activos se acompañan de SHA256SUMS.txt y SHA256SUMS.ed25519, firmados con la misma identidad Ed25519 de versiones anteriores. El APK ha sido firmado y verificado con SignKit. Su certificado de firma SHA-256 es:

`92e6d6a0be9b6f66f3b2519b60aad1bca5253712ee483531a42c0e6387c260a9`

Se adjunta el certificado público Android. Las compilaciones locales antiguas con firma de QA usan otra identidad; Android no puede actualizarlas directamente con este APK. Haz una copia de los proyectos antes de sustituir una vista previa antigua.

SignKit no emite certificados oficiales de Apple ni elimina las restricciones de firma de iOS. Los instaladores Windows cuentan con manifiestos Ed25519, no con firma Authenticode de un editor certificado. La firma de un archivo no garantiza que el software sea seguro.

[Instalación y actualizaciones](instalacion.md) · [Playground](https://mushhx.github.io/Ebbloop-Playground/) · [Catálogo](https://github.com/MushhX/Ebbloop-Studio-Downloads/tree/packages)
