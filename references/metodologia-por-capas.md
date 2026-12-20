# Metodología de documentación por capas

Borrador. Complementa `diagramas.md` (reglas de cada diagrama) y `estandar-documentacion.md` (formato y estructura de los documentos de cada capa, también cuando solo aplican algunas): aquí se define **qué se documenta, en qué orden y con qué puertas de calidad**. Estado: propuesta, sin aprobar.

## Principios

1. **El objetivo es pulir el proceso, no los documentos.** Una observación sobre un resultado se corrige donde nace (extractor, regla, script, plantilla) y se agrega la comprobación que la habría detenido. Nada se arregla solo en el archivo entregado. Cada observación queda en el registro de defectos del proceso (al final).
2. **Una capa a la vez, con su puerta.** Cada capa es un ciclo corto que termina con una revisión del dueño. No se pasa a la siguiente hasta que la puerta de la capa se cumple o el dueño acepta el hallazgo.
3. **Los hechos primero, el dibujo después.** Cada capa parte de un extractor determinista (comando, parser, consulta de solo lectura). El modelo de lenguaje redacta y propone; no aporta cifras ni nombres de memoria.
4. **Un inventario, varias vistas.** Cada elemento tiene un identificador estable, la evidencia de dónde sale y un estado: `verificado`, `inferido`, `por confirmar` o `propuesto`. Los diagramas se generan del inventario.
5. **No todos los sistemas tienen todas las capas.** Se decide la aplicabilidad al comienzo y se registra («no aplica, porque…»). Una capa que no aplica no se rellena.
6. **Tabla antes que diagrama.** Si la información son atributos (puertos, versiones, volúmenes) o hay menos de 4 elementos, va en una tabla. El diagrama se reserva para relaciones y estructura.
7. **Nada sale de la red de la organización.** Código, esquemas y descripciones de servidores no se envían a servicios externos sin autorización del dueño.

## Las capas

| Capa | Pregunta que responde | Fuente de hechos (determinista) | Entregable |
|---|---|---|---|
| **L0 Ficha** | ¿Quién responde por esto y cuánto importa? | Entrevista y CMDB; no se deriva del código | Ficha: responsable de negocio y técnico, criticidad, clasificación de la información, SLA, proveedor |
| **L1 Función** | ¿Qué hace para sus usuarios y con quién se relaciona? | README, specs, rutas visibles, documentación existente | Diagrama de contexto + lista de funciones |
| **L2 Aplicación** | ¿De qué piezas de software se compone? | `pom`/`package.json`/`requirements`, Compose, estructura del código | Diagrama de contenedores; componentes solo en código propio |
| **L3 Integración y flujos** | ¿Cómo se hablan las piezas y con qué sistemas externos? | Endpoints, clientes HTTP/SOAP, colas, configuración de conexiones, contratos | Matriz de integraciones + 1 diagrama + 2 o 3 secuencias críticas |
| **L4 Datos** | ¿Dónde viven los datos y quién los lee o escribe? | Esquema real (`tbls`, solo lectura), entidades JPA/ORM, volúmenes | Tabla de bases y almacenes + ER por base relevante + matriz de lectores y escritores |
| **L5 Servidores y red** | ¿Dónde se ejecuta y cómo se conecta? | `docker compose config`, foto de solo lectura (`ss`, `docker ps`), reglas de NSG o firewall | Tabla de inventario + 1 diagrama de despliegue por ambiente |
| **L6 Nube e IaC** | ¿Qué recursos de nube existen y difieren de lo declarado? | `tofu show -json` frente a Azure Resource Graph, Advisor, costos | Diagrama Azure (draw.io) + tabla declarado frente a real |

Transversales, que no son capas sino **vistas derivadas** de las anteriores: seguridad (zonas y exposición, desde L3 y L5), observabilidad y continuidad (desde L5 y L6). Se dibujan solo si el sistema es crítico.

**Cadena de trazabilidad:** función (L1) → endpoint o contenedor (L2/L3) → tabla o almacén (L4) → servidor o contenedor de ejecución (L5) → recurso de nube (L6). Cada eslabón guarda la clave del siguiente. Si un elemento no tiene siguiente eslabón, queda marcado como hueco, no se inventa.

## Qué capas aplican según el tipo de sistema

`●` obligatoria · `○` si hay algo que decir · `—` no aplica

| Capa | Código propio (Spring, Next.js) | Producto instalado (GLPI, Forgejo) | Plataforma de varios servicios (Compose, Kubernetes) | Solo infraestructura (VM, red) |
|---|---|---|---|---|
| L0 Ficha | ● | ● | ● | ● |
| L1 Función | ● | ● (qué hace la organización con él) | ● | ○ |
| L2 Aplicación | ● (contenedores y componentes) | ○ (mapa de personalización: núcleo, plugins, configuración) | ● (servicios y su rol) | — |
| L3 Integración | ● | ● (identidad, correo, agentes, API) | ● (flujos de señales y de alertas) | ○ |
| L4 Datos | ● | ○ (bases y respaldos) | ○ (almacenes y retención) | — |
| L5 Servidores y red | ○ (despliegue por ambiente) | ● | ● | ● |
| L6 Nube e IaC | ○ | ○ | ○ | ● |

## Presupuesto de diagramas por capa

El presupuesto es un máximo, no una meta. Servidores y red llevan **menos diagramas**: la mayor parte es tabla.

| Capa | Máximo | Regla |
|---|---|---|
| L0 | 0 | Solo la ficha |
| L1 | 1 | Contexto |
| L2 | 1 + hasta 3 | Contenedores; un diagrama de componentes por contenedor relevante, solo en código propio |
| L3 | 1 + 3 | Un diagrama de integración y hasta 3 secuencias |
| L4 | 1 por base | Solo si la base tiene 8 o más tablas relacionadas; si no, tabla |
| L5 | 1 por ambiente (máx. 2) | Si hay un solo servidor o menos de 4 elementos, solo tabla. Se muestra segmento de red y puertos, no cada regla de firewall |
| L6 | 1 por suscripción relevante | Íconos oficiales de Azure; el detalle va en la tabla declarado frente a real |

## El ciclo de cada capa

**Siempre se parte proponiendo.** El agente no pregunta «qué quieres documentar» ni extrae a ciegas: lee lo que ya hay (código, configuración, documentos del sistema) y llega con una propuesta concreta que el dueño corrige. Corregir una propuesta es más rápido y más preciso que responder preguntas abiertas, y deja explícitos los supuestos.

1. **Propuesta.** En una página: si la capa aplica y por qué, qué elementos cree que tiene, qué documentos y diagramas producirá (dentro del presupuesto), qué fuentes usará y qué datos solo el dueño puede dar. Solo se pregunta lo que cambia el resultado y no se puede leer. El dueño aprueba, corrige o descarta; lo que decide queda registrado.
2. **Hechos.** Se corre el extractor; la salida se guarda como inventario con evidencia (archivo y línea, comando y fecha). Se anota qué no se pudo extraer.
3. **Modelo.** El agente completa el inventario: nombres, relaciones y estados. Todo elemento sin evidencia nace `por confirmar`.
4. **Verificación.** Cada afirmación se contrasta con el sistema, en una pasada distinta de la de redacción. Se deja la tabla de correcciones.
5. **Render y puertas.** Se genera, se exporta con los scripts oficiales y se pasan las comprobaciones de la tabla siguiente.
6. **Revisión del dueño y registro.** Se muestran los resultados de la capa. Toda observación se anota en el registro de defectos con su corrección en el proceso y su comprobación. Si la propuesta del paso 1 y el resultado difieren, también se anota: indica un supuesto mal hecho.

## Puertas de calidad por capa

| Puerta | Criterio medible | Herramienta |
|---|---|---|
| Cobertura | Todo elemento extraído aparece en el inventario; lo que no aparece está listado como excluido con su razón | Comparación inventario frente a extracción (por construir) |
| Evidencia | 100 % de los elementos con estado y fuente | Lint del inventario (por construir) |
| Forma | 0 FAIL y 0 WARN del lint; ninguna vista con más de 15 o menos de 4 elementos | `lint_diagramas.py` |
| Salidas | SVG autocontenidos; todo Mermaid parsea | `verificar_salidas.py` |
| Legibilidad | Cruces de líneas por debajo de un umbral y ninguna etiqueta de más de 40 caracteres (umbral por calibrar en el piloto) | Por construir |
| Fidelidad | Tabla de correcciones; 0 afirmaciones falsas en la pasada de verificación | Revisión contra el sistema |
| Dueño | Revisión de la capa sin observaciones abiertas | Registro de defectos |

## Registro de defectos del proceso

Formato: observación → capa → dónde nace → corrección en el proceso → comprobación que la detiene.

| # | Observación | Capa | Dónde nace | Corrección en el proceso | Comprobación |
|---|---|---|---|---|---|
