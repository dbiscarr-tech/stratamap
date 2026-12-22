# Estilo visual de los diagramas de arquitectura

Borrador. Complementa `diagramas.md` (qué debe tener un diagrama) con **cómo se ve**. Sale de la revisión del dueño («las imágenes son grandes, sin bordes y con mucho texto») y de tres referencias que se miraron y se ajustaron en un laboratorio. Estado: propuesta, sin aprobar por el equipo responsable.

## Referencias de las que sale el estilo

| Referencia | Qué se toma de ella |
|---|---|
| [Diagrama de contenedores de c4model.com](https://c4model.com/diagrams/container) (licencia CC BY 4.0) | Cajas **blancas con borde de color grueso** y texto del mismo color; forma según el tipo (persona, cilindro para bases de datos); el sistema como un marco rotulado; descripciones de 1 a 3 líneas; título y fuente al pie |
| [Arquitectura base de App Service, Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/web-apps/app-service/architectures/basic-web-app) | **Casi nada de texto dentro del diagrama:** nombre de 2 o 3 palabras con su ícono; **grupos en marcos grises** rotulados; el detalle del flujo va en una lista numerada fuera de la imagen |
| [Documentación de Mermaid: C4 y `architecture-beta`](https://mermaid.js.org/syntax/c4.html) | Cada elemento se declara con nombre corto y una sola línea de descripción; límites (`Boundary`) para agrupar; en `architecture-beta` cada pieza es solo un ícono y un título, con la posición fijada a mano. Se descartó como formato: sus diagramas C4 son experimentales y no admiten etiquetas en las relaciones |

No se copian las imágenes de terceros: se enlazan.

## Reglas medibles

| # | Regla | Cómo se comprueba |
|---|---|---|
| E1 | **Cajas blancas con borde de color de 3 px y texto del mismo color.** Sin relleno oscuro | Plantilla `estilos-structurizr.dsl` |
| E2 | **Un color por tipo:** persona, verde; sistema o contenedor propio, azul; externo, gris; propuesto, ámbar; nodos de despliegue e infraestructura, gris azulado | Plantilla |
| E3 | **Texto corto:** nombre de hasta 30 caracteres, descripción de hasta 80, rótulo de relación de hasta 40 más la tecnología (umbrales por calibrar con más ejemplos: se fijaron mirando el piloto). El resto va en las tablas del documento | Lint S12 y S14 |
| E4 | **Forma por tipo** (etiqueta del elemento): persona; cilindro para bases de datos, cachés, series y trazas (`Database`); carpeta para archivos, objetos y registros de imágenes (`Archivos`); cilindro acostado para colas (`Cola`); caja redondeada para lo demás. El color dice de quién es; la forma, qué es | Plantilla |
| E5 | **Agrupar en marcos grises rotulados** cuando hay 6 o más elementos (`group` de Structurizr): quién lo usa, qué aporta, con qué se integra. Los marcos de personas y sistemas solo se ven en la vista de contexto; en contenedores se agrupan los contenedores, dentro del sistema | Revisión |
| E6 | **Líneas continuas por defecto;** punteadas solo para «por confirmar» y «propuesto» | Lint S13 |
| E7 | **Proporción casi cuadrada:** entre 0,6 y 2 de ancho sobre alto, y hasta 2200 px de ancho. Un diagrama más ancho se reduce a la mitad en pantalla y el texto se vuelve ilegible | `verificar_salidas.py` (V03) |
| E8 | **Título corto** con el nivel y el sistema; la leyenda va como una línea de texto bajo el diagrama, no como imagen | Revisión |
| E9 | **Las imágenes se muestran con borde y se abren a tamaño completo** con un clic | Visor |

## Dentro de la imagen

El exportador agrega a cada diagrama de Structurizr (la salida PlantUML y SVG, no Mermaid ni draw.io) un pie con el nivel, la fuente (rama y commit), la fecha de revisión y el estado (`estado` en las propiedades del modelo; sin ella, «borrador»), y escribe «por confirmar» o «propuesto» en las cajas y flechas que llevan esa etiqueta. El propósito es la descripción de la vista, que va en el título. El pie repite lo que declara el modelo, sin comprobarlo, y viaja con la imagen: antes de compartirla, revisar que la rama no nombre clientes ni casos.

La orientación por defecto es vertical (`autolayout tb`), que se acerca más a la proporción de E7.

## Tamaño de letra

La letra de cajas, flechas y marcos es de 20 (`fontSize` en la plantilla). Con 24, el valor por defecto de Structurizr, se ve grande respecto de las formas y las descripciones largas se cortan en dos líneas.

## Separación

El exportador deja al menos 55 px entre niveles y 25 entre elementos en los diagramas de izquierda a derecha, y 40 entre niveles y 35 entre elementos en los de arriba abajo (los mínimos son menores en vertical; un valor mayor que fije el modelo se conserva): con lo que Structurizr deriva de `autolayout`, las cajas y los rótulos quedan apretados.

## Tablas

Las tablas son la parte principal de la documentación y se leen mal cuando el ancho no sigue al contenido.

| # | Regla | Cómo se comprueba |
|---|---|---|
| T1 | **Hasta 6 columnas.** Con más, se divide la tabla o el detalle pasa a un párrafo | `verificar_paquete.py` P07 (aviso) |
| T2 | **Una celda no pasa de 260 caracteres.** Si pasa, es un párrafo | P07 |
| T3 | **Columnas cortas primero** (ID, tipo, estado) y las de texto largo después; la evidencia va al final | Revisión |
| T4 | **El ancho sigue al contenido:** las columnas cortas se ajustan a su texto y las largas se reparten el resto según cuánto texto llevan. Lo hace el visor; en otro medio se fija a mano | Visor |

## Ejemplo de referencia

`ejemplos/demo-biblioteca/` del paquete: un sistema ficticio con su modelo de Structurizr y su documentación. Es el ejemplo que se imita; si el estilo cambia, se actualiza.

