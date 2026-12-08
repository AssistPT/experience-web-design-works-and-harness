# Calidad: evidencia antes de afirmaciones
## Puerta art�stica
Revisar la p�gina completa, no solo el hero. Cada escena debe aportar significado, composici�n y comportamiento propios. Las transiciones deben conectar la narrativa. Identidad consistente, recursos visuales deliberados, tipograf�a legible, profundidad real cuando aporta valor. Rechazar prototipo que parezca una galer�a de demos sin objetivo comercial. Si todas las variantes son mediocres, no declarar ganador.
## R�brica humana (0-10 por criterio, ponderaci�n)
Direcci�n art�stica 25%; originalidad 20%; inmersi�n/narrativa 20%; transiciones 15%; interactividad 10%; refinamiento visual 5%; optimizaci�n 5%. Puntuaci�n ponderada = suma(nota * peso/100). No generar puntuaciones del usuario; separar an�lisis del agente, valoraci�n humana y pruebas autom�ticas.
## Puerta funcional
- Build correcto y navegaci�n directa, enlaces y acciones principales comprobados.
- Probar 1440, 1024 y 390 px como m�nimo; contrastar con capturas representativas, sin desbordamiento ni texto tapado; navegador real cuando sea posible.
- Probar scroll hacia delante/atr�s, cambio de escenas, interacci�n, teclado, foco, men�, di�logos y reduced motion. Pausa real de bucles costosos y recursos fuera de vista. Alternativa sin GPU y p�rdida de contexto si procede.
- Verificar recursos, consola, errores JS, shaders, accesibilidad automatizada y revisi�n manual. No confundir Axe sin avisos con conformidad WCAG completa.
- Medir tiempos de frame, picos de memoria, tama�o transferido, LCP/INP/CLS cuando la instrumentaci�n lo permita. Objetivos orientativos: 60 FPS (16.7 ms), LCP <=2.5s, INP <=200ms, CLS <=0.1 en p75 de visitas reales. No sustituir m�tricas de campo por headless. Registrar hardware, navegador, resoluci�n, modo de calidad y m�todo.
- Optimizar con baking, instancing, LOD, KTX2/Meshopt, precarga selectiva, calidad adaptativa y render bajo demanda seg�n necesidad.
## Evidencia m�nima
Reporte fechado, comandos reproducibles, capturas de momentos clave, versi�n/hash del c�digo si est� disponible, problemas abiertos y decisi�n final. Capturas est�ticas no demuestran fluidez; grabar recorrido o inspeccionar interacci�n real cuando sea viable. No borrar originales ni evidencias finales por ahorrar poco espacio.
