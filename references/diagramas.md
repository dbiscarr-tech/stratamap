# Diagramas de arquitectura

Borrador. Origen: prueba en un laboratorio de documentación (revisión contra la guía de diagramas del Azure Well-Architected, el modelo C4 y listas de revisión de C4). Estado: propuesta, sin aprobar por el equipo responsable.

Un diagrama de arquitectura es documentación versionada: vive en el repositorio del sistema, se revisa por PR y se puede regenerar o editar. Una imagen sin su fuente no cuenta como documentación.

## Reglas

1. **La fuente va en el repositorio, el dibujo se deriva.** Formatos permitidos: modelo Structurizr (`.dsl`) para C4, `.drawio` para despliegue y red en Azure, Mermaid para secuencias y relaciones entre entidades. Se exporta a SVG o PNG para leer; nunca se edita solo la imagen.
2. **Un diagrama, un nivel y un propósito.** Niveles: contexto, contenedores, componentes, despliegue (uno por ambiente), secuencia. No mezclar niveles. Máximo 15 elementos por diagrama; si pasa, se divide.
3. **Metadatos dentro del diagrama:** título, propósito, nivel, fuente (repositorio y commit o consulta), fecha de revisión y estado (borrador, revisado). Una fecha de revisión de más de 180 días se trata como desactualizada.
4. **Cada flecha dice qué hace y con qué tecnología.** Prohibidas las etiquetas vagas («usa», «llama», «conecta»). Ejemplo válido: «Consulta datos académicos · SOAP/HTTPS».
5. **Cada elemento muestra el servicio y su instancia** (tipo de recurso y nombre real).
6. **Azure:** íconos oficiales de Azure (catálogo `azure2` de draw.io), sin recortar ni girar, con el nombre del servicio cerca. Se dibujan la suscripción, el grupo de recursos y la red virtual como límites. Si un servicio es de acceso público, se dibuja fuera de la red virtual.
7. **Hecho, por confirmar o juicio.** Lo que no se comprobó contra el código o contra el entorno se dibuja con borde punteado y la palabra «por confirmar». No se dibuja una relación que no se comprobó como si lo estuviera.
8. **Leyenda siempre, en una línea de texto bajo el diagrama** (colores, formas, bordes y línea punteada). No se usa la imagen de leyenda que genera Structurizr: es tan grande como el diagrama y se elimina al exportar.
9. **Elegir las vistas según el tipo de sistema, no por costumbre.** En código propio (Spring Boot, Next.js) sirven contexto, contenedores y componentes. En un **producto instalado** (GLPI, una plataforma Git) el nivel de componentes de código no describe nada: la arquitectura está en el mapa de personalización (núcleo del proveedor frente a plugins, configuración y temas propios de la organización), las integraciones (identidad, correo, agentes, API), los flujos de datos clave, las tareas programadas y el despliegue. Una vista con menos de 4 elementos no se publica: se une a otra o se descarta.
10. **Las salidas se verifican antes de entregarlas:** el SVG lleva los íconos incrustados (sin rutas `file://`, `http` ni `img/`) y todo bloque Mermaid se parsea sin error. Un SVG se exporta con `exportar_drawio.py` (draw.io) o `exportar_structurizr.py` (C4), nunca se edita a mano; si la salida está mal, se corrige el script. En Mermaid no se escribe `;` en un texto (separa instrucciones) y las etiquetas con paréntesis, comas o signos se ponen entre comillas.
11. **Sin secretos ni hallazgos en el repositorio.** Un diagrama no lleva credenciales, claves ni direcciones internas sensibles. Los hallazgos de seguridad van en un documento aparte, fuera del repositorio de documentación, con los secretos reportados sin su valor.

## Cómo se comprueba

`lint_diagramas.py` aplica automáticamente las reglas 2 a 5, 8 y 9 (vistas con menos de 4 elementos) sobre `.drawio` y sobre el JSON exportado de Structurizr (8 y 16 controles; los de Structurizr incluyen: todo elemento del modelo aparece en alguna vista, nombres de hasta 30 y descripciones de hasta 80 caracteres (S12 y S14) flechas continuas por defecto y color de borde en cada persona, sistema, contenedor y componente, S16, que incluye los nodos de despliegue). `verificar_salidas.py` aplica la regla 10: SVG autocontenidos, Mermaid que parsea y proporción de la imagen. La apariencia está en `estilo-visual.md`. Falla ante metadatos incompletos, íconos fuera del catálogo verificado, flechas sin etiqueta o vistas sin descripción; avisa ante etiquetas vagas, diagramas vencidos o con demasiados elementos.

No comprueba que el contenido sea verdadero: eso lo hace la revisión del PR, contrastando cada afirmación con el código o con el entorno (en la prueba, 6 de 17 afirmaciones del primer borrador eran incorrectas).

## Qué queda fuera

- Herramientas de dibujo en línea que no guardan la fuente en el repositorio.
- Diagramas hechos solo con una IA y sin verificación contra el sistema.
- Documentación generada con IA sin revisión: sirve como borrador, no como entrega.

## Pendiente de decidir por el equipo responsable

- Dónde viven los scripts (`lint_diagramas.py`, `drawio_desde_json.py`): sugerido `devops-templates`, y el lint como paso del CI de cada repositorio.
- Si se adopta Structurizr como herramienta oficial de C4. Structurizr Cloud y Lite se cerraron; queda la imagen Docker `structurizr/structurizr`.
- El plazo de 180 días y el máximo de 15 elementos son criterios de guías de terceros; ajustables.
