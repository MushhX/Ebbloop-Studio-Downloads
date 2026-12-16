# Proyectos, datos y distribución

[Inicio](../README.md) · [Primer programa](primeros-pasos.md) · [Ejemplos](ejemplos.md)

Los comandos de esta página están escritos para PowerShell desde el ZIP extraído. Si usas Linux, sustituye `.\ebbloop.exe` por `./ebbloop` y escribe las rutas con `/`.

## Crear y comprobar un proyecto

~~~powershell
.\ebbloop.exe init .\MiProyecto
.\ebbloop.exe project check .\MiProyecto\ebbloop.json
.\ebbloop.exe project test .\MiProyecto\ebbloop.json
.\ebbloop.exe project run .\MiProyecto\ebbloop.json -- Ada
~~~

`init` genera un manifiesto, un programa y una prueba en una **carpeta nueva**. `project check` verifica el programa; `project test` ejecuta la prueba declarada; `project run` pasa al programa lo que escribas después de `--`. Comprueba los accesos declarados sin ejecutar el programa con:

~~~powershell
.\ebbloop.exe doctor --project --manifest .\MiProyecto\ebbloop.json
.\ebbloop.exe fmt --diff .\MiProyecto\main.ebb
~~~

El manifiesto declara los accesos que necesita el proyecto; no los concede. Añade permisos a un comando solo cuando sean necesarios. Las pruebas no reciben archivos ni bases de datos del usuario por defecto. El formateo con `--diff` enseña el cambio sin sobrescribir el archivo.

## Depurar en terminal

~~~powershell
.\ebbloop.exe debug .\examples\debugger\main.ebb
~~~

Escribe `break 3`, `continue`, `locals`, `bt` y `continue`, cada uno en una línea. En la pausa verás `quantity = 3`, `price = 5` y `total = 15`; al terminar se imprime `17`. `step` entra en llamadas, `next` avanza en el nivel actual y `quit` cierra la sesión. Los puntos de ruptura deben estar en sentencias ejecutables.

## Guardar un inventario

Usa un nombre de estado nuevo para esta práctica:

~~~powershell
.\ebbloop.exe --state .\demo-inventario.ebbstate .\examples\inventory\main.ebb -- add "Cable USB" 5
.\ebbloop.exe --state .\demo-inventario.ebbstate .\examples\inventory\main.ebb -- add "Cable USB" 2
.\ebbloop.exe --state .\demo-inventario.ebbstate .\examples\inventory\main.ebb -- list
~~~

Resultado: `Cable USB: 7`. Repite `list` más tarde para comprobar que persiste. Para estado en SQLite, consulta `docs/sqlite-state-copy.md` del ZIP. `--sqlite-state` selecciona el almacén de estado del programa; `--db-read` selecciona una base explícita para las funciones SQL de lectura. Son accesos distintos.

## Compartir un programa

~~~powershell
.\ebbloop.exe build .\examples\factorial.ebb .\Factorial.exe
.\Factorial.exe
.\ebbloop.exe bundle .\examples\factorial.ebb .\Factorial-portable.zip
.\ebbloop.exe verify-bundle .\Factorial-portable.zip
~~~

`build` crea un ejecutable para la plataforma de tu intérprete. `bundle` crea un ZIP portátil con el runtime, el programa y sus imports; no añade todo el proyecto ni incluye datos y credenciales externos. `verify-bundle` comprueba su estructura y sus huellas, pero no autentica a quien lo publicó. Usa nombres nuevos: no sobrescribe salidas. En Linux, el ejecutable de este ejemplo podría llamarse `./Factorial`.
