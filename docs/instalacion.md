# Instalación y actualizaciones

[Inicio](../README.md) · [Primer programa](primeros-pasos.md)

En [v0.9.0-alpha](https://github.com/MushhX/Ebbloop-Studio-Downloads/releases/tag/v0.9.0-alpha), abre **Assets** y elige uno de estos archivos. No uses «Source code (zip)» para instalar: es una copia del repositorio de descargas, no el intérprete.

| Sistema | Archivo | Qué incluye |
|---|---|---|
| Windows x64, instalador | `Ebbloop-Setup.exe` | Intérprete, catálogo y Cut seleccionables; ejemplo y PATH opcionales. |
| Windows x64, portátil | `Ebbloop-Studio-Windows-x64.zip` | Intérprete, módulos separados, guías y ejemplos. |
| Linux x64, portátil | `Ebbloop-Studio-Linux-x64.zip` | Intérprete, módulos separados, guías y ejemplos. |
| Linux x64, instalación gestionada | `Ebbloop-Linux-Managed-x64.zip` | Paquete verificado para instalación por usuario, actualización y rollback. |
| Android | `Ebbloop-Mobile-0.1-alpha-0.9.0-runtime.apk` | App offline con el runtime 0.9.0-alpha; firmado con el certificado permanente. |
| VS Code | `Ebbloop-Language-0.12.0.vsix` | Extensión del lenguaje, diagnósticos y herramientas de editor. |
| Navegador | `Ebbloop-Playground-0.9.0-alpha.zip` | Playground local con WebAssembly. |
| Pterodactyl | `Ebbloop-Pterodactyl-0.9.0-alpha.zip` | Kit opcional para servidor Linux x64. |

No necesitas Go. Desde 0.6.7-alpha las sumas de toda la distribución llevan firma Ed25519 oficial. No es una firma Authenticode de Windows. Comprueba los archivos antes de ejecutarlos; no confundas una suma sin firma con una autenticación del editor.

## Verificar SHA-256

Descarga también `SHA256SUMS.txt`. Desde la carpeta donde están ambos archivos, calcula la huella y coteja los 64 caracteres de la línea que nombra **ese archivo**:

~~~powershell
Get-FileHash -Algorithm SHA256 .\Ebbloop-Setup.exe
Get-Content .\SHA256SUMS.txt
~~~

En Linux, para verificar solo el archivo que descargaste:

~~~bash
grep '  Ebbloop-Studio-Linux-x64.zip$' SHA256SUMS.txt | sha256sum -c -
~~~

Si no coincide, no ejecutes el archivo: vuelve a descargarlo desde la release.

## Verificar la firma oficial y el origen

Descarga también SHA256SUMS.ed25519. La clave pública oficial se conserva en
[release-trust.ed25519.pub](../release-trust.ed25519.pub); consíguela por un
canal de confianza. Con un Ebbloop ya confiable:

~~~powershell
$pub = (Get-Content .\release-trust.ed25519.pub -Raw).Trim()
ebb release verify v0.9.0-alpha SHA256SUMS.txt SHA256SUMS.ed25519 $pub Ebbloop-Setup.exe
ebb release provenance Ebbloop-Studio-Windows-x64.zip
~~~

El segundo comando verifica el inventario exacto, licencias y huellas internas
del ZIP; no sustituye la verificación de la firma del archivo completo.

## Windows

- **Instalador:** ejecútalo tras verificarlo. Se instala para tu cuenta. Para usar `ebb` o `ebbloop` desde cualquier carpeta, deja marcada la opción de PATH y abre una terminal nueva. También puedes abrir **Ebbloop Studio** desde Inicio.
- **ZIP portátil:** extrae todo en una carpeta normal. Abre PowerShell allí y escribe `.\ebbloop.exe --version`. Usa `.\` al llamar a un ejecutable que está en la carpeta actual si no lo instalaste en PATH.
- **Desinstalar el instalador:** usa Aplicaciones instaladas en Windows. Si guardaste algo dentro de su carpeta, cópialo antes. El ZIP portátil no necesita desinstalador.

## Linux

~~~bash
unzip Ebbloop-Studio-Linux-x64.zip -d Ebbloop-Studio
cd Ebbloop-Studio
chmod u+x ./ebbloop
./ebbloop --version
./ebbloop ./examples/factorial.ebb
~~~

El resultado de factorial es `720`. Este ZIP es para equipos **x86_64/amd64**, no ARM.

## Actualizar

~~~text
ebbloop update check
ebbloop update enable
ebbloop update disable
~~~

Si estás en el ZIP, cambia `ebbloop` por `.\ebbloop.exe` (Windows) o `./ebbloop` (Linux). `check` consulta GitHub y muestra un enlace si hay una actualización compatible; no descarga ni ejecuta nada. `enable` activa el aviso al iniciar la consola; `disable` lo desactiva. Para actualizar manualmente, descarga y verifica la nueva versión. Conserva tus proyectos y datos fuera de la carpeta de instalación.

## Si algo falla

- **No se reconoce el comando:** usa la ruta al ejecutable o abre una terminal nueva tras activar PATH.
- **No existe `examples`:** estás en una ruta distinta de la raíz del ZIP o instalaste solo el Setup. Descarga el ZIP para usar todos los ejemplos.
- **Permiso denegado en Linux al arrancar:** comprueba que extrajiste el ZIP en una carpeta propia y aplica `chmod u+x ./ebbloop`.
- **La consulta de actualizaciones falla sin conexión:** el intérprete sigue funcionando. Puedes ver las versiones manualmente en [Releases](https://github.com/MushhX/Ebbloop-Studio-Downloads/releases).
