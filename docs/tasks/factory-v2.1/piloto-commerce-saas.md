# Resultados del piloto de Commerce SaaS

Commerce SaaS ensayó la adopción en la rama `pilot/factory-v2.1` desde `18c7f945ebb53c65ecb684bae45ba80fa890639d`. Tomó el tooling de desarrollo de Factory RC1 `e205e159757b0b04983de026468a2e4ae6eea653` mediante una migración por archivo. Integró las reglas de aprobación, recuperación, seguridad y gates en las instrucciones del producto y copió las políticas de orquestación y Definition of Done, los workflows de creación y mejora, y las plantillas de checkpoint y gates. El producto carecía de `factory/VERSION` de generación y registró la adopción en `docs/maintenance/factory-v2.1-rc1.md`. [Registro de adopción](https://github.com/Wottan/commerce-saas/blob/4b3a9de28a84e7cf50baf356437c8c899bd62c52/docs/maintenance/factory-v2.1-rc1.md)

US-004.1 recorrió las aprobaciones de alcance, diseño y contrato, la implementación y la auditoría diferencial. El primer SHA del PR pasó CI y después recibió NO-GO de auditoría. El delta cerró los ocho hallazgos y reforzó la evidencia de aislamiento, revocación y auditoría, además de corregir el selector de sucursales. La auditoría diferencial informada dio GO técnico para merge del SHA corregido `4b3a9de28a84e7cf50baf356437c8c899bd62c52`. Su CI remota confirmó 66 pruebas: 29 Surefire, 20 Failsafe, 11 Vitest y 6 Playwright. [PR #5](https://github.com/Wottan/commerce-saas/pull/5) · [CI del SHA corregido](https://github.com/Wottan/commerce-saas/actions/runs/46774369879)

## Límites

- La evidencia cubre una adopción selectiva, un repositorio y una historia. El PR sigue abierto en borrador. La CI de Commerce prueba el producto y su fixture aislado. La Factory valida su generador en fixtures propios.
- Las evaluaciones de imágenes se limitan a los digests, los datos sintéticos y la exposición del fixture. Retención de auditoría y recuperación administrativa siguen pendientes para producción. La reversión al binario previo sobre el esquema V6 carece de validación. [Handoff de US-004.1](https://github.com/Wottan/commerce-saas/blob/4b3a9de28a84e7cf50baf356437c8c899bd62c52/docs/tasks/US-004/release-candidate.md)

## Lecciones

- Registrar por separado la versión de generación y la versión adoptada permite reconstruir una migración parcial y preservar las instrucciones propias del producto.
- Una CI verde y una auditoría independiente cubren controles complementarios. Conviene vincular ambas al SHA corregido y conservar la evidencia histórica del primero.
- Documentar el alcance de los fixtures, los digests y las pruebas de recuperación evita extender un GO técnico a una decisión de producción.

## Backlog

- Evaluar una segunda adopción aislada para ampliar la evidencia de portabilidad.
- Refinar la guía manual de adopción y retorno para productos sin metadatos históricos, con ejemplos de inventario y conciliación por archivo.
- Evaluar cobertura adicional de snapshots en entornos con distintas políticas de EOL y una revisión del riesgo de sustitución concurrente de rutas.
- Validar recuperación sobre esquemas actualizados y cerrar retención y recuperación administrativa en Commerce mediante historias separadas del producto.
