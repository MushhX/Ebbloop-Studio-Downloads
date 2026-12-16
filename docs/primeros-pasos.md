# Primeros pasos con Ebbloop

[Inicio](../README.md) · [Instalación](instalacion.md) · [Proyectos](proyectos.md)

Los ejemplos de estas guías parten de la raíz del ZIP extraído. Los nombres de las funciones del lenguaje se escriben en inglés.

## 1. Prueba la consola

En PowerShell:

~~~powershell
.\ebbloop.exe
~~~

Escribe una expresión como `2 + 3 * 4`. La consola devuelve `14`. Usa `:quit` para salir. En Linux, abre la consola con `./ebbloop`.

## 2. Crea un archivo

Guarda esto como `pedido.ebb` en UTF-8. `#` introduce un comentario.

~~~ebb
# Precios en céntimos para no redondear.
fn subtotal(quantity: Int, unitPrice: Int) -> Int {
    return quantity * unitPrice
}

let amounts = [subtotal(2, 350), subtotal(1, 200)]
let total = sum(amounts)
let message = if total < 900 { "Envío aparte" } else { "Envío incluido" }
print(total)
print(message)
~~~

~~~powershell
.\ebbloop.exe check .\pedido.ebb
.\ebbloop.exe .\pedido.ebb
~~~

Resultado:

~~~text
900
Envío incluido
~~~

En Linux: `./ebbloop check ./pedido.ebb` y `./ebbloop ./pedido.ebb`. `check` analiza sintaxis y tipos sin ejecutar el programa.

## 3. Lee entradas y estructura los datos

| Para… | Usa… | Ejemplo del ZIP |
|---|---|---|
| Declarar un nombre | `let name = "Ada"` | `examples/hello.ebb` |
| Definir una función tipada | `fn doble(n: Int) -> Int { n * 2 }` | `examples/factorial.ebb` |
| Pasar argumentos al script | `args()`; escribe los argumentos después de `--` | `examples/cli_arguments.ebb` |
| Agrupar campos con tipos | `Record{…}` y `record{…}` | `examples/registration_audit.ebb` |
| Trabajar con posibles errores o valores ausentes | `Result` y `Option` | `examples/result_composition`, `examples/optional_lookup.ebb` |
| Separar código en archivos | `import`, `from`, `export` | `examples/modules` |
| Serializar datos | `jsonEncode` y `jsonDecode` | `examples/typed_json.ebb`, `examples/enum_modules` |

Para escribir un resultado a disco, usa `--output` antes de la ruta del programa y elige un nombre nuevo. No sobrescribe archivos. Si quieres leer archivos del proyecto, concede `--allow-read` solo al programa que lo necesita; no es necesario para ejecutar `pedido.ebb`.

## 4. Arregla el primer error

Un error de tipos suele significar que pasaste, por ejemplo, texto donde la función esperaba `Int`. Comprueba la firma y la expresión indicada en el diagnóstico. Usa `ebbloop check --json pedido.ebb` si necesitas ese diagnóstico en otra herramienta.

Si quieres ver qué valores tiene el programa a mitad de una ejecución, sigue la guía de [depuración](proyectos.md#depurar-en-terminal).
