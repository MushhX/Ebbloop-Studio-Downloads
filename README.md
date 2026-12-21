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
