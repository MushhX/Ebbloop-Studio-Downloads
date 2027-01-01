# Catálogo de paquetes de Ebbloop
Índice y paquetes de ejemplo para instalar desde Ebbloop. Los ejecutables no
contienen estos paquetes. En una versión compatible, desde tu proyecto:

    ebb packages --catalog
    ebb install totals
    ebb i fees@1.0.0

El registro fija versiones, hashes SHA-256 y dependencias. El código de los
paquetes no se ejecuta al instalarlo. Las versiones publicadas no deben
reescribirse: publica una versión nueva si cambia cualquier byte.
## Ebbloop 0.6.7 alpha

184 versiones en 51 paquetes. Las 117 versiones anteriores conservan sus bytes y hashes; las nuevas requieren el intérprete 0.6.7. Los paquetes de este repositorio se distribuyen bajo la licencia [MIT](LICENSE). Las etiquetas pertenecen únicamente al intérprete, no a cada paquete.

El índice histórico registry.json permanece intacto para 0.6.6 y anteriores. Ebbloop 0.6.7 usa registry-v2.json y comprueba su firma registry-v2.ed25519 con la clave oficial fijada.

## Ebbloop 0.6.8-alpha

69 paquetes y 292 versiones. El nuevo indice firmado registry-v3.json usa registry-v3.ed25519. Se conservan sin cambios los indices anteriores y sus paquetes.

## Ebbloop 0.6.9-alpha

71 familias y 391 versiones; se conserva el contenido de las 292 versiones anteriores. SignKit 1.1.0 y el nuevo índice v3 requieren un motor compatible. Los índices antiguos se mantienen.

## Ebbloop 0.8.0-alpha

74 familias y 421 versiones; se preservan exactamente las 411 entradas anteriores, los índices v1/v2 y sus firmas. Las diez nuevas versiones requieren el motor 0.8.0. Índice v3 firmado Ed25519.

## Ebbloop 0.9.0-alpha

84 familias y 500 versiones. Las 421 versiones anteriores conservan sus bytes y hashes; 79 versiones adicionales. El indice v3 se firma con la clave oficial Ed25519. Los indices historicos no se modifican.
