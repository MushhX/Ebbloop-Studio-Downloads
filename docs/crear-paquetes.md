# Crea y comparte tu primer paquete Ebbloop

Esta guía está probada con **Ebbloop Studio v0.6.5-alpha**. Si no reconoces
`ebb`, revisa [instalación](instalacion.md) o usa la ruta completa a `ebb.exe`
en PowerShell. Una librería Ebbloop es código reutilizable, no un instalador:
el cliente copia la fuente al proyecto y tus programas la importan.

## 1. Escribe y prueba una función

En una carpeta nueva, guarda como `package.ebb` este archivo UTF-8:

~~~ebb
export fn greet(name: String) -> String {
  "Hello, " + name + "!"
}
~~~

`export fn` hace pública la función; las funciones sin `export` son internas.
Usa un nombre como `greetings`: empieza por letra minúscula, admite letras
minúsculas, dígitos y guiones, máximo 32 caracteres. Evita nombres reservados
de Windows como `con`, `aux` o `nul`. Una versión es numérica
`major.minor.patch`, sin rangos ni sufijos como `-beta`.

Guarda `greet_test.ebb` junto a la fuente:

~~~ebb
import greet from "package.ebb"
require(greet("Ada") == "Hello, Ada!", "expected a greeting")
~~~

~~~powershell
ebb test .\greet_test.ebb
ebb i .\package.ebb --as greetings@1.0.0
ebb packages --verify-installed
~~~

El instalador imprime el import y escribe `ebb-packages.lock.json`, con la
referencia exacta y los bytes esperados. Guarda este consumidor como `main.ebb`:

~~~ebb
import greet from "pkg:greetings@1.0.0"
print(greet("Ada"))
~~~

Ejecuta `ebb run main.ebb`. Debe mostrar `Hello, Ada!`. Para distribuirlo
a otra persona puedes enviarle solo `package.ebb` con su referencia y su hash;
no necesita un catálogo para instalarlo por ruta. En Linux, usa
`ebb test ./greet_test.ebb` y `ebb i ./package.ebb --as greetings@1.0.0`.

## 2. Monta un catálogo propio

Para instalar por nombre desde GitHub, crea un repo con esta estructura:

~~~text
mi-catalogo/
├── .gitattributes
├── registry.json
└── packages/
    └── greetings/
        └── 1.0.0/
            └── package.ebb
~~~

Pon esta regla en `.gitattributes` **antes de registrar los hashes**:

~~~text
packages/**/package.ebb text eol=lf
~~~

Guarda los `.ebb` en UTF-8 con finales LF. La rama debe servir los mismos
bytes que usaste al calcular el hash. En PowerShell, desde la raíz del catálogo:

~~~powershell
$sha = (Get-FileHash .\packages\greetings\1.0.0\package.ebb -Algorithm SHA256).Hash.ToLowerInvariant()
$index = @{
  format = 'ebbloop-registry-v1'
  releases = @(@{
    reference = 'greetings@1.0.0'
    sha256 = $sha
    default = $true
    requires = ''
  })
}
$json = ConvertTo-Json -InputObject $index -Depth 5
[IO.File]::WriteAllText((Join-Path $PWD.Path 'registry.json'), $json + [char]10, [Text.UTF8Encoding]::new($false))
~~~

En Linux, usa `sha256sum packages/greetings/1.0.0/package.ebb` para obtener
el hash y ponlo en el campo `sha256` de un `registry.json` con la misma
estructura. Usa una carpeta de consumidor distinta a la del catálogo:

~~~powershell
ebb packages --catalog --offline --registry ..\mi-catalogo
ebb i greetings@1.0.0 --offline --registry ..\mi-catalogo --dry-run --json
ebb i greetings@1.0.0 --offline --registry ..\mi-catalogo
ebb packages --verify-installed
ebb run main.ebb
~~~

Copia `main.ebb` al consumidor antes de ejecutar la última orden. El plan
con `--dry-run` no escribe nada; comprueba el contenido requerido.

## 3. Dependencias y versiones

Si tu paquete usa otro, importa la versión exacta:

~~~ebb
import greet from "pkg:greetings@1.0.0"
export fn welcome(name: String) -> String { greet(name) + " Ready?" }
~~~

Por ejemplo, publica esa fuente en `packages/welcome/1.0.0/package.ebb`.
En su entrada de `registry.json`, pon `"requires": "greetings@1.0.0"`.
Para varias dependencias, usa una cadena con comas, sin espacios:
`"requires": "greetings@1.0.0,textkit@1.3.0"`. Incluye en el mismo catálogo
las versiones que declaras y sus hashes. `ebb i welcome@1.0.0` las instala
automáticamente; `ebb packages --catalog --graph welcome@1.0.0` enseña el árbol
si estás usando ese mismo catálogo. No hay scripts de instalación.

No reemplaces bytes ya publicados bajo el mismo número. Haz, por ejemplo,
`1.0.1` para una corrección compatible, `1.1.0` para funciones compatibles
nuevas y `2.0.0` si rompes la API. Solo una versión por nombre puede llevar
`default: true`. El valor por defecto afecta a installs **sin versión** en
proyectos nuevos, no cambia los locks que ya existen.

## 4. Publica y prueba desde GitHub

Sube el catálogo a tu repo. Prueba desde una carpeta limpia con la URL
HTTPS de **GitHub Raw** (la raíz, sin `registry.json` al final ni
`/tree/`). Para reproducir la prueba, usa el SHA del commit en vez de
la rama:

~~~powershell
$registry = 'https://raw.githubusercontent.com/TU_USUARIO/TU_REPO/TU_COMMIT'
ebb packages --catalog --registry $registry
ebb i greetings@1.0.0 --registry $registry
ebb packages --verify-installed
~~~

Ebbloop no manda credenciales a ese URL; para un repo privado, clona la
fuente y pasa la carpeta local junto con `--offline`. El SHA-256 verifica
los bytes respecto al catálogo y al lock; no identifica al autor. Usa un
catálogo que controles o revises.

Si recibes `hash_mismatch`, comprueba el archivo servido y sus finales
de línea. Si el archivo descargado no coincide con el contenido publicado,
no cambies un lock a mano. Si ya hay usuarios de esa versión y los bytes
deben cambiar, publica otro número. Para recuperación local, guarda:

~~~powershell
ebb packages --backup paquetes.zip
ebb i --restore greetings@1.0.0 --offline --registry .\copia-extraida
~~~

Antes de compartir tu enlace, prueba una instalación limpia, incluye una
licencia y un README con un ejemplo, y no añadas tokens, configuraciones
privadas ni datos de prueba reales.

Para proponer un paquete en el catálogo oficial, prepara un PR contra la
rama [packages](https://github.com/MushhX/Ebbloop-Studio-Downloads/tree/packages)
con la fuente versionada, su entrada con hash y una prueba útil. Subirlo
a tu repositorio no lo publica automáticamente en el catálogo oficial.
