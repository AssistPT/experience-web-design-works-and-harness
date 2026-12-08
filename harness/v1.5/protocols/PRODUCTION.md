# Método de producción
## 0. Reconocimiento
Identificar marca, audiencia, propósito, contenido verificable, activos reales, restricciones y recorridos principales. Inspeccionar estado real del proyecto. Escribir hipótesis y criterios antes de implementar.
## 1. Investigación y dirección
Consultar casos de estudios distintos, premiados y no premiados; ejemplos de sectores cercanos; documentación técnica primaria. Separar estilo, concepto, interacción y técnica. Preparar al menos dos direcciones distintas cuando se explora, y elegir por objetivo, no por novedad de framework. En una revisión no sustituir identidad sin motivo.
## 2. Storyboard y diseño
Por escena: intención, mensaje, composición, paleta, encuadre, activos, entrada/salida, interacción, comportamiento móvil/reducido y fallback. Dibujar la continuidad entre escenas y un mapa de navegación independiente del scroll. Diseñar estados de carga, error, vacío y contenido expandido.
## 3. Producción de activos
Construir un inventario con fuente/licencia, tipo (real/ilustrativo), archivos fuente, export, tamaño y destino. Usar fotografía/vídeo propios si es posible, Blender (Geometry Nodes, Cycles, composición, cámaras, baking), ilustración, texturas y sonido con permisos. Considerar profundidad fotográfica, proyección sobre geometría, secuencias precalculadas, modelos GLB y splats cuando haya material adecuado. Revisar encuadres y luz antes de exportar.
## 4. Arquitectura según proyecto
Contenido comercial semántico independiente del render. Coordinador de escenas/estados y reloj común cuando aporte valor; módulos mount/update/pause/dispose; carga progresiva y cancelación de trabajos; grafo de composición para transiciones entre texturas; sistema de calidad adaptativa; workers y GPU compute donde sean útiles. Separar activos, diseño, contenido, lógica y evidencias. No reescribir una web funcional para imponer un motor genérico.
## 5. Implementación y refinamiento
Construir primero un recorrido vertical integrado; probar cada escena aislada y en secuencia. Revisar a resolución real: texto, profundidad, jerarquía, ritmo, materiales, coherencia, transiciones y ausencia de zonas muertas. Implementar navegación directa y estados completos. Hacer crítica adversarial y corregir problemas antes de agregar efectos.
## 6. Verificación y entrega
Aplicar QUALITY.md. Guardar build, capturas de escenas representativas y reporte de interacciones. Registrar versión, técnicas efectivamente usadas, pendientes y comandos reproducibles. Mantener variante anterior recuperable. Actualizar HANDOFF y decisiones.

## Arquitectura objetivo, no obligación
Experience Director -> Scene/Timeline/Input/Content -> Render Graph (DOM/SVG/Canvas/WebGL/WebGPU) -> Compute/Physics/Audio/Streaming/Quality. Preferir composición híbrida cuando consiga mayor calidad con menor complejidad. Three.js WebGPU/TSL y WebGL, OGL, PlayCanvas, PixiJS son alternativas según escena. Rapier resuelve físicas rígidas, no un solver de fluidos. WebGPU requiere verificación real y fallback. 
