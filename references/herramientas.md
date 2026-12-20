# Herramientas: qué se usa, qué se probó y por qué

Estado: borrador. Resume una comparación hecha en un laboratorio con cinco sistemas (dos de código propio, dos productos instalados y una plataforma de varios servicios). La restricción de partida: **el código y las descripciones de servidores no salen de la red de la organización**; solo valen herramientas autoalojables o modelos alojados por la propia organización.

## Lo que usa el método

| Herramienta | Para qué | Por qué esta |
|---|---|---|
| Structurizr (imagen Docker) | Modelo C4 como código (`workspace.dsl`), validación y exportación a JSON, Mermaid y PlantUML | Un solo modelo produce varias vistas; la fuente es texto versionable y el estándar es abierto. Structurizr Cloud y Lite se cerraron: se usa la imagen de la CLI |
| PlantUML (imagen Docker) | Renderizar el SVG del modelo | Es lo que consume la exportación de Structurizr; corre sin red |
| Mermaid | Diagramas de flujo, secuencia y `architecture-beta` (servidores y red) dentro de los `.md` | Se ve en cualquier visor de Markdown; un verificador (`mermaid-check`) falla si un bloque no parsea |
| draw.io headless (imagen Docker) | Diagramas de nube con íconos oficiales de Azure | Es la vía secundaria: da buen resultado visual, pero no tiene plantilla de estilo propia |
| Python (biblioteca estándar) | Lint, verificación del paquete y de las salidas, exportadores | Sin dependencias que instalar ni mantener |

Todos los contenedores corren con `--network none`. `scripts/doctor.py` registra las versiones con que se probó cada uno.

## Lo que se probó y no entra al método

**Un generador con modelo de lenguaje (Litho 1.6.0).** Genera documentación y diagramas de un repositorio completo a partir del código. En el piloto (6 módulos, unas 2.000 líneas de Java):
- 37 de 49 nombres de clase existían; unos 5 estaban inventados y los roles que asignaba no tenían evidencia.
- No entrega cifras verificables (conteos, versiones, puertos).
- Para un repositorio completo se estimaban unos 12 millones de tokens de entrada, con el código enviado a un modelo.
- Solo analiza código de aplicación: no cubre productos instalados, Compose, Terraform ni red, que son la mayoría de los sistemas heredados.
- El autor lo dio por evolucionado hacia otro proyecto.

**Uso permitido, opcional:** como exploración de un repositorio **propio y muy grande**, para obtener un mapa de dominios. Condiciones: modelo alojado en la organización, todo lo que produzca entra como `por confirmar` y ningún dato pasa a un documento sin verificarse contra el código. No forma parte de los scripts ni de las pruebas. La evidencia es de un piloto pequeño: con un repositorio grande conviene repetir la prueba.

**Comparar el mismo trabajo con varios modelos.** Sirve para decidir el modelo y el costo de una tarea. No cambia el método, así que no se incluye.

## Lo que no se evaluó
- **Excalidraw** y otros editores de pizarra: útiles para bocetos, pero no producen una fuente versionable que se pueda comprobar con el lint.
- Otras herramientas de modelo como código (por ejemplo LikeC4 o D2) y generadores de diagramas desde Terraform: sin prueba propia; si se evalúan, aplica el mismo criterio de arriba (autoalojable, fuente en texto, salida abierta).

## Criterio para incorporar una herramienta
1. Corre dentro de la red de la organización o con un modelo que ella aloja.
2. Su fuente es texto versionable y su salida es abierta.
3. Cada afirmación que produce se puede verificar contra el sistema, o se marca `por confirmar`.
4. Cubre un caso que hoy no cubrimos (no repite lo que ya hace el agente con comandos de verificación).
5. Se puede comprobar de forma automática (lint, verificador o prueba) y su versión queda registrada en `doctor.py`.
