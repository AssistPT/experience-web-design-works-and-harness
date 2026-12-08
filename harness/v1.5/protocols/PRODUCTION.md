# M�todo de producci�n
## 0. Reconocimiento
Identificar marca, audiencia, prop�sito, contenido verificable, activos reales, restricciones y recorridos principales. Inspeccionar estado real del proyecto. Escribir hip�tesis y criterios antes de implementar.
## 1. Investigaci�n y direcci�n
Consultar casos de estudios distintos, premiados y no premiados; ejemplos de sectores cercanos; documentaci�n t�cnica primaria. Separar estilo, concepto, interacci�n y t�cnica. Preparar al menos dos direcciones distintas cuando se explora, y elegir por objetivo, no por novedad de framework. En una revisi�n no sustituir identidad sin motivo.
## 2. Storyboard y dise�o
Por escena: intenci�n, mensaje, composici�n, paleta, encuadre, activos, entrada/salida, interacci�n, comportamiento m�vil/reducido y fallback. Dibujar la continuidad entre escenas y un mapa de navegaci�n independiente del scroll. Dise�ar estados de carga, error, vac�o y contenido expandido.
## 3. Producci�n de activos
Construir un inventario con fuente/licencia, tipo (real/ilustrativo), archivos fuente, export, tama�o y destino. Usar fotograf�a/v�deo propios si es posible, Blender (Geometry Nodes, Cycles, composici�n, c�maras, baking), ilustraci�n, texturas y sonido con permisos. Considerar profundidad fotogr�fica, proyecci�n sobre geometr�a, secuencias precalculadas, modelos GLB y splats cuando haya material adecuado. Revisar encuadres y luz antes de exportar.
## 4. Arquitectura seg�n proyecto
Contenido comercial sem�ntico independiente del render. Coordinador de escenas/estados y reloj com�n cuando aporte valor; m�dulos mount/update/pause/dispose; carga progresiva y cancelaci�n de trabajos; grafo de composici�n para transiciones entre texturas; sistema de calidad adaptativa; workers y GPU compute donde sean �tiles. Separar activos, dise�o, contenido, l�gica y evidencias. No reescribir una web funcional para imponer un motor gen�rico.
## 5. Implementaci�n y refinamiento
Construir primero un recorrido vertical integrado; probar cada escena aislada y en secuencia. Revisar a resoluci�n real: texto, profundidad, jerarqu�a, ritmo, materiales, coherencia, transiciones y ausencia de zonas muertas. Implementar navegaci�n directa y estados completos. Hacer cr�tica adversarial y corregir problemas antes de agregar efectos.
## 6. Verificaci�n y entrega
Aplicar QUALITY.md. Guardar build, capturas de escenas representativas y reporte de interacciones. Registrar versi�n, t�cnicas efectivamente usadas, pendientes y comandos reproducibles. Mantener variante anterior recuperable. Actualizar HANDOFF y decisiones.

## Arquitectura objetivo, no obligaci�n
Experience Director -> Scene/Timeline/Input/Content -> Render Graph (DOM/SVG/Canvas/WebGL/WebGPU) -> Compute/Physics/Audio/Streaming/Quality. Preferir composici�n h�brida cuando consiga mayor calidad con menor complejidad. Three.js WebGPU/TSL y WebGL, OGL, PlayCanvas, PixiJS son alternativas seg�n escena. Rapier resuelve f�sicas r�gidas, no un solver de fluidos. WebGPU requiere verificaci�n real y fallback. 
