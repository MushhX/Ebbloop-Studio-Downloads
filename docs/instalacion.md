# Instalación y actualizaciones

[Inicio](../README.md) · [Primer programa](primeros-pasos.md)

En [v0.6.4-alpha](https://github.com/MushhX/Ebbloop-Studio-Downloads/releases/tag/v0.6.4-alpha), abre **Assets** y elige uno de estos archivos. No uses «Source code (zip)» para instalar: es una copia del repositorio de descargas, no el intérprete.

| Sistema | Archivo | Qué incluye |
|---|---|---|
| Windows x64, instalador | `Ebbloop-Setup.exe` | Intérprete, atajo de Inicio y ejemplo factorial; PATH opcional. |
| Windows x64, portátil | `Ebbloop-Studio-Windows-x64.zip` | Intérprete y colección de guías y ejemplos. |
| Linux x64, portátil | `Ebbloop-Studio-Linux-x64.zip` | Intérprete y colección de guías y ejemplos. |

No necesitas Go. El instalador de esta alfa no tiene firma digital. Descárgalo solo de la página indicada y comprueba su huella antes de abrirlo. Una huella confirma que el archivo coincide con la descarga publicada; no equivale a una firma.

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
