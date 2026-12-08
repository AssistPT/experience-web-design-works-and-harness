# Creative Design Harness v1.0.0
Fecha de corte: 2026-12-06. Idioma de trabajo: espa�ol.
Sistema reutilizable de direcci�n art�stica, investigaci�n, producci�n creativa, ingenier�a gr�fica y evaluaci�n. No es un framework de UI ni una obligaci�n de instalar todas las tecnolog�as. Nace de Creative Web Arena, Creative Studio Lab y Pan Trillizos Experience.

## Entrada para cualquier agente
1. Leer AGENTS.md, el AGENTS.md del proyecto y su design-context/PROJECT.md y HANDOFF.md.
2. Inspeccionar el c�digo, manifest, recursos y evidencias actuales; no asumir que un resumen prueba su estado.
3. Leer los protocolos pertinentes y research/REFERENCES.md. Investigar fuentes nuevas seg�n el objetivo, no limitarse al registro.
4. Proponer una hip�tesis visual y arquitectura; trabajar en una variante aislada cuando el cambio sea experimental.
5. Ejecutar las verificaciones, guardar evidencias y actualizar HANDOFF.md y decisiones. No declarar calidad art�stica por una prueba t�cnica.

## �ndice
- AGENTS.md: instrucciones permanentes, precedencia y antipatrones.
- protocols/PRODUCTION.md: m�todo por etapas, direcci�n art�stica y decisiones de arquitectura.
- protocols/QUALITY.md: puertas t�cnicas y art�sticas, r�brica y revisi�n adversarial.
- research/REFERENCES.md: biblioteca inicial de referencias y mapa tecnol�gico.
- research/LESSONS.md: aprendizajes de las rondas y retroalimentaci�n.
- templates/PROJECT.md, HANDOFF.md, EXPERIMENT.md: contratos de continuidad.
- scripts/check-harness.mjs: verifica estructura, versi�n y presencia de contexto.
- manifest.json: versi�n y archivos requeridos.

## Uso y mantenimiento
La copia can�nica vive en Documents/Creative-Design-Harness. Los proyectos contienen un snapshot portable en design-context/harness, adem�s de su contexto espec�fico. La actualizaci�n de snapshots debe ser expl�cita, conservar cambios locales y registrar la versi�n. Si no est� disponible la copia can�nica, usar el snapshot. No ejecutar scripts remotos ni instalar dependencias por el mero hecho de leer referencias.
El arn�s no almacena credenciales, datos privados de clientes ni im�genes pesadas. No altera el sitio oficial ni los proyectos del trabajo. No hay actualizaci�n autom�tica entre equipos.

Experimental 1.1.0: see protocols/GATES.md and scripts/gate.mjs. Original 1.0 remains separate.

1.3 experimental: curated assets, licensed implementation reuse, full-page motion, perceived performance. No mandatory original models.

## 1.4.0 experimental
Refactors evidence-to-design translation, complete art directions, calibration, actual human direction gate, and non-compensatory visual blocking. Run node scripts/check-harness.mjs and node tests/creative-gate.test.mjs. Gate checks structure/integrity only. See protocols/CREATIVE-TRANSFER.md.

## 1.5 experimental
Audiovisual evidence pipeline: see research/audiovisual/README.md and protocol. Shared local tool environment; run tests/check-av-evidence.py using that environment. No changes to V7 or hosted site.
