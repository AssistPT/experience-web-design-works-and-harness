# Calidad: evidencia antes de afirmaciones
## Puerta artística
Revisar la página completa, no solo el hero. Cada escena debe aportar significado, composición y comportamiento propios. Las transiciones deben conectar la narrativa. Identidad consistente, recursos visuales deliberados, tipografía legible, profundidad real cuando aporta valor. Rechazar prototipo que parezca una galería de demos sin objetivo comercial. Si todas las variantes son mediocres, no declarar ganador.
## Rúbrica humana (0–10 por criterio, ponderación)
Dirección artística 25%; originalidad 20%; inmersión/narrativa 20%; transiciones 15%; interactividad 10%; refinamiento visual 5%; optimización 5%. Puntuación ponderada = suma(nota * peso/100). No generar puntuaciones del usuario; separar análisis del agente, valoración humana y pruebas automáticas.
## Puerta funcional
- Build correcto y navegación directa, enlaces y acciones principales comprobados.
- Probar 1440, 1024 y 390 px como mínimo; contrastar con capturas representativas, sin desbordamiento ni texto tapado; navegador real cuando sea posible.
- Probar scroll hacia delante/atrás, cambio de escenas, interacción, teclado, foco, menú, diálogos y reduced motion. Pausa real de bucles costosos y recursos fuera de vista. Alternativa sin GPU y pérdida de contexto si procede.
- Verificar recursos, consola, errores JS, shaders, accesibilidad automatizada y revisión manual. No confundir Axe sin avisos con conformidad WCAG completa.
- Medir tiempos de frame, picos de memoria, tamaño transferido, LCP/INP/CLS cuando la instrumentación lo permita. Objetivos orientativos: 60 FPS (16.7 ms), LCP <=2.5s, INP <=200ms, CLS <=0.1 en p75 de visitas reales. No sustituir métricas de campo por headless. Registrar hardware, navegador, resolución, modo de calidad y método.
- Optimizar con baking, instancing, LOD, KTX2/Meshopt, precarga selectiva, calidad adaptativa y render bajo demanda según necesidad.
## Evidencia mínima
Reporte fechado, comandos reproducibles, capturas de momentos clave, versión/hash del código si está disponible, problemas abiertos y decisión final. Capturas estáticas no demuestran fluidez; grabar recorrido o inspeccionar interacción real cuando sea viable. No borrar originales ni evidencias finales por ahorrar poco espacio.
