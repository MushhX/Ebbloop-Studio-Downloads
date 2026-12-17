# Catálogo de paquetes de Ebbloop
Índice y paquetes de ejemplo para instalar desde Ebbloop. Los ejecutables no
contienen estos paquetes. En una versión compatible, desde tu proyecto:

    ebb packages --catalog
    ebb install totals
    ebb i fees@1.0.0

El registro fija versiones, hashes SHA-256 y dependencias. El código de los
paquetes no se ejecuta al instalarlo. Las versiones publicadas no deben
reescribirse: publica una versión nueva si cambia cualquier byte.