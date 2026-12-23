# Cómo presentar stratamap

Guía para explicar stratamap a un equipo en unos 15 minutos. Acompaña a [las láminas](slides.es.html) y al [ejemplo completo](../ejemplos/demo-biblioteca/README.md). In English: [presentation.md](presentation.md).

## Qué es, en una frase

Un método y una herramienta con los que un agente de IA documenta un sistema desde su código, por capas y con evidencia en cada afirmación, para que una persona pueda comprobarlo.

## El problema

Un equipo recibe un sistema sin documentación, o con documentación en la que nadie confía. Escribirla a mano tarda y envejece; pedirle a un modelo de IA «documenta esto» da un texto que suena bien y no se puede comprobar.

## Tres usos

| Uso | Punto de partida | Resultado |
|---|---|---|
| Sistema heredado | Código e infraestructura que nadie explica | Un paquete que dice qué se sabe y qué no |
| Mantenerlo al día | Un paquete y código que sigue cambiando | Comprobaciones que avisan de la evidencia que ya no calza |
| Proyecto nuevo | Un diseño en construcción | Las mismas capas, con `propuesto` en lo que aún no existe |

## Agenda

| Minutos | Láminas | Punto |
|---|---|---|
| 0–3 | 1–3 | El problema y los tres usos |
| 3–7 | 4–5 | Capas y evidencia |
| 7–12 | 6–8 | El ejemplo: diagramas, una afirmación seguida hasta su línea, lo que falta |
| 12–15 | 9–10 | Comprobaciones, límites y cómo empezar |

## Demostración

Solo necesita Python 3.10 o posterior. Desde la raíz del repositorio:

```
python3 -I scripts/verify_package.py ejemplos/demo-biblioteca --source ejemplos/demo-library/source
```

Después abrir `ejemplos/demo-biblioteca/L1-funcion.md`, elegir una fila e ir a la línea que cita en `ejemplos/demo-library/source/`. Para mostrar una comprobación que falla, hacer una copia de la carpeta junto a ella, cambiar el texto entre « » de una evidencia en su `inventory.json` y ejecutar el comando sobre la copia.

## Las láminas

Abrir `docs/slides.es.html` en un navegador desde un clon del repositorio (GitHub muestra su código, no las láminas). Se avanza con la rueda o con Av Pág. Para tener un PDF, imprimir a archivo.

## Preguntas que suelen salir

- **¿Reemplaza a una persona?** No. Una persona revisa el paquete; lo que queda `por confirmar` necesita a alguien que conozca el sistema.
- **Si la comprobación pasa, ¿la documentación está bien?** No. Significa que el paquete está bien formado y que las citas del inventario apuntan a su texto. Un `WARN P06` indica que una línea se movió. Las citas escritas en los documentos no se comprueban.
- **¿Ejecuta el sistema?** No. Solo lo lee.
- **¿El código sale de la organización?** El método prohíbe enviarlo a servicios externos sin autorización del dueño del sistema. El agente de IA que uses es uno de esos servicios, salvo que corra dentro de tu organización: decídelo antes de empezar.

## Cómo empezar

Ver [Quick start](../README.md#quick-start) (en inglés).
