# SUBSTRATA — handoff completo
## Estado
- Rama operativa: lab/active-theory-initiative.
- Revisión local íntegra: 633a85dea4b5cb57379fb812ec23f3d95217afee.
- Revisión inicial original: 8a04524ae5d3ffe0b054b31b83519ac6a4fbbc0a.
- Prerrequisito de restauración histórica: c830341162de80a5b42e4f03a0d6c03e6d2e98dd.
- Todos los archivos versionados de la revisión local (incluidos masters Blender, GLB, PNG, MP4 y evidencias JSON) se sincronizaron con sus Git blob hashes exactos. No se incorpora el respaldo privado de R08 ni se altera main.
## Continuar
Clonar la rama operativa (sin --depth). Consultar README.md. Para ejecución inmediata, extraer SUBSTRATA-portable.zip y ejecutar ABRIR-SUBSTRATA.cmd (Node en PATH). Para desarrollo, trabajar sobre los módulos runtime/ y worlds/, manteniendo el manifiesto de evidencia como registro de la revisión.
Desde la raíz: node harness/experimental/world-evidence.mjs lab/phase-v/26-Substrata
## Recuperar el historial original
Los dos commits locales exactos no son ancestros de la rama remota, porque la autenticación de escritura Git desde Windows falló. Se preservan en un pack de los 40 objetos faltantes, dividido en cinco archivos. El pack requiere la historia completa de la rama remota. SHA-256 del pack concatenado: 955173be1caf76f256c51f27e5e45a00b1ee1abafd329b864dc89b8f78799a91.
Desde la raíz, ejecutar node lab/phase-v/26-Substrata/continuity/restore-history.mjs. Verifica el pack, importa los objetos y crea la rama local lab/substrata-original-history sin modificar la rama activa. Conserva los hashes originales de ambos commits. Los archivos ignorados (dist, frames intermedios y copias duplicadas de capturas) son regenerables y no constituyen fuentes únicas de trabajo.
## Límites
Continúa siendo investigación experimental sin aprobación artística. No declara un nuevo harness estable ni equivalencia con Active Theory.

## Portabilidad de la evidencia
El lanzador CMD conserva sus bytes originales CRLF, sin conversión automática por Git. La restauración ejecuta index-pack desde la raíz del repositorio, no desde el directorio de continuidad.
