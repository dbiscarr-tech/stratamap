# Estándar de documentación de arquitectura por capas

Borrador. Define **cómo se escribe y dónde se guarda** la documentación de cada capa de `metodologia-por-capas.md`, tanto si el sistema tiene todas las capas como si solo tiene algunas (por ejemplo, solo red). Las reglas de cada diagrama están en `diagramas.md`. Estado: propuesta, sin aprobar por el equipo responsable.

**Fuentes de este estándar.** Las convenciones (pie de trazabilidad, «por confirmar», «No existe», bloques `manual`, sin credenciales) están definidas aquí, con sus propias razones; no dependen de otra skill ni de otro documento.

## 1. Dónde vive y cómo se organiza

El paquete va en `docs/arquitectura-por-capas/` del repositorio del sistema (si el sistema no tiene repositorio, en el repositorio de documentación de la plataforma que lo aloja). **Solo existen los archivos de las capas que aplican.**

```
docs/arquitectura-por-capas/
├── README.md              índice, ficha del sistema y matriz de aplicabilidad (obligatorio)
├── inventario.json        única fuente de hechos: todos los elementos, con ID, estado y evidencia (obligatorio)
├── L1-funcion.md          \
├── L2-aplicacion.md        |
├── L3-integracion.md       |  uno por capa que aplica; los que no aplican no se crean
├── L4-datos.md             |
├── L5-servidores-y-red.md  |
├── L6-nube-e-iac.md       /
└── diagramas/             fuente (.dsl, .drawio, .mmd) y su SVG, juntos
```

La ficha (L0) no es un archivo aparte: es la primera sección del `README.md`.

## 2. Reglas comunes a todos los documentos

1. **Encabezado fijo** al inicio de cada archivo de capa:

   ```
   # L5 · Servidores y red · <sistema>
   Sistema: <nombre y código> · Capa: L5 · Ambiente: <producción | QA | desarrollo | todos>
   Estado del documento: borrador | revisado · Revisado: AAAA-MM-DD por <persona o agente> · Commit: <hash>
   ```
2. **Cuatro estados para cada elemento y cada relación,** siempre visibles en las tablas y en los diagramas (borde punteado para los dos últimos):
   - `verificado`: comprobado contra el sistema en esta revisión, con su evidencia;
   - `inferido`: deducido de otra fuente (por ejemplo, del nombre de una variable); lleva la fuente;
   - `por confirmar`: sin evidencia; lo debe confirmar una persona;
   - `propuesto`: arquitectura objetivo, **no existe todavía**.
3. **«No existe» se escribe.** Lo que un lector esperaría y no está (alta disponibilidad, respaldo, monitoreo, cifrado en tránsito) se nombra con «No existe», no se omite.
4. **Tabla antes que diagrama.** Los atributos (puertos, versiones, volúmenes, retención) van en tablas. Un diagrama solo si hay 4 o más elementos relacionados, con las reglas de `diagramas.md`.
5. **Los juicios del autor** (riesgos, recomendaciones) van dentro de `<!-- manual -->` … `<!-- /manual -->`. Quien actualiza el documento no los reescribe: avisa si quedaron desactualizados.
6. **Los hallazgos de seguridad no van aquí.** Se escriben en un documento aparte fuera del repositorio y el paquete solo dice «ver documento de hallazgos», sin su contenido. Nunca credenciales, claves, ni direcciones internas sensibles.
7. **Pie de trazabilidad** al final de cada archivo:

   ```
   ## Pie de trazabilidad
   - Escrito contra el commit `<hash>` (<fecha>); entorno consultado: <ninguno | solo lectura, fecha>.
   - Fuentes: <archivos, comandos y consultas de los que se derivó>.
   ```
8. **Español** en el texto; los identificadores, comandos y nombres técnicos tal cual. Cada término propio se explica la primera vez.
9. **Identificadores estables.** Cada elemento tiene un ID `<capa>-<nombre-corto>` (por ejemplo `L5-vm-ejemplo-01`) que no cambia aunque el elemento se renombre. Los documentos y los diagramas se refieren a los IDs; así se arma la cadena de trazabilidad entre capas.
10. **Tablas legibles.** Las tablas son el cuerpo de la documentación y se escriben para leerse sin esfuerzo:
    - Hasta **6 columnas**; con más, se divide la tabla o el detalle pasa a un párrafo.
    - Una celda no pasa de **260 caracteres**; si pasa, es un párrafo.
    - Las columnas cortas (ID, tipo, estado) van primero; las de texto largo, después; la evidencia, al final.
    - El ancho debe seguir al contenido: las columnas cortas se ajustan a su texto y las largas se reparten el resto según cuánto texto llevan. El visor lo hace solo; en otro medio (Word, wiki) se fija a mano.
    Detalle y razones en `estilo-visual.md` (reglas T1 a T4).

## 3. Estructura de un documento de capa

Siempre el mismo orden, para que el lector sepa dónde buscar:

| # | Sección | Contenido |
|---|---|---|
| 1 | Propósito y alcance | De 1 a 3 líneas: qué cubre la capa en este sistema y qué deja fuera |
| 2 | Resumen | Hasta 5 viñetas con lo que un lector con prisa debe saber |
| 3 | Inventario | Tabla: ID, nombre, tipo, tecnología y versión, estado, evidencia |
| 4 | Relaciones y flujos | Tabla: origen, destino, qué hace, protocolo o puerto, estado, evidencia |
| 5 | Diagramas | Enlace a la fuente y al SVG, con una línea de qué muestra y su leyenda en texto (no como imagen). Si no hay diagrama, una línea con la razón |
| 6 | Brechas y por confirmar | Lo que falta, quién lo puede confirmar y qué pasa si se asume mal |
| 7 | Riesgos | Solo con `manual`, y con la referencia al documento de hallazgos |
| 8 | Pie de trazabilidad | Como en la regla 7 |

`inventario.json` (JSON, para que cualquier script lo lea sin instalar nada) guarda los mismos elementos y relaciones en forma de datos; las tablas de los documentos y los diagramas se generan de él, no se escriben a mano dos veces:

```json
{
 "sistema": "mi-sistema",
 "elementos": [
  {"id": "L5-vm-ejemplo-01", "capa": "L5", "tipo": "maquina-virtual", "nombre": "vm-ejemplo-01",
   "tecnologia": "Ubuntu 24.04, 4 vCPU", "estado": "verificado",
   "evidencia": ["infra/azure/main.tf:112", "az vm show, AAAA-MM-DD"]}
 ],
 "relaciones": [
  {"desde": "L5-vm-ejemplo-01", "hacia": "L5-subred-ejemplo", "que": "Interfaz de red en la subred de ejemplo",
   "protocolo": "—", "estado": "verificado", "evidencia": ["infra/azure/main.tf:140"]}
 ]
}
```

## 4. Contenido mínimo de cada capa

| Capa | Secciones propias (además de la estructura común) | Columnas extra del inventario |
|---|---|---|
| **L0 Ficha** (en el `README.md`) | Responsable de negocio, responsable técnico, criticidad, clasificación de la información, SLA, proveedor y contrato, ambientes, repositorio, documentos relacionados. Lo que no se sabe va como `por confirmar` con el nombre de quien lo puede dar | — |
| **L1 Función** | Usuarios y roles; funciones principales (lista corta); sistemas externos con los que se relaciona; límites del sistema | actor, función |
| **L2 Aplicación** | Contenedores (y componentes solo en código propio); mapa de personalización en productos instalados: núcleo del proveedor, plugins, configuración y temas propios de la organización | rol, lenguaje o producto, versión, dueño del código |
| **L3 Integración** | Matriz de integraciones (quién llama a quién, con qué contrato, síncrona o asíncrona); 2 o 3 secuencias de los flujos críticos; dueño del dato maestro por entidad | contrato (WSDL, OpenAPI), autenticación, qué pasa si falla |
| **L4 Datos** | Bases y almacenes; matriz de quién lee y quién escribe cada tabla o almacén; retención y respaldo; ER solo si hay 8 o más tablas relacionadas; clasificación de datos personales (solo metadatos, nunca valores) | motor y versión, tamaño, retención, respaldo, dueño |
| **L5 Servidores y red** | Ver el detalle abajo | sistema operativo, rol, ambiente, ubicación |
| **L6 Nube e IaC** | Recursos de nube por suscripción y grupo de recursos; tabla **declarado frente a real**; costo mensual por recurso; hallazgos de Advisor (referencia al documento privado) | SKU, región, etiqueta de responsable, declarado (sí/no), real (sí/no) |

### Detalle de L5 (servidores y red): pocos diagramas

L5 es sobre todo tablas. Se escriben, en este orden:
1. **Hosts**: ID, nombre, rol, sistema operativo y versión, ambiente, ubicación, responsable, estado.
2. **Segmentos de red**: ID, nombre, rango, propósito, qué hosts contiene, si tiene salida a Internet.
3. **Flujos permitidos**: origen, destino, puerto y protocolo, para qué sirve, **de dónde sale la regla** (firewall, NSG, configuración del servicio), estado. No se copia cada regla de firewall: se documenta el flujo y se enlaza la regla.
4. **Servicios en cada host**: puerto, proceso, versión; salen de la foto de solo lectura (`ss`, `docker ps`), con fecha.
5. **Puntos de entrada** desde fuera de la red de la organización y cómo se protegen (o «No existe»).

Diagrama: **uno por ambiente, como máximo dos**, y solo si hay 4 o más elementos; muestra segmentos y flujos, no cada puerto.

## 5. Paquetes completos y parciales

La matriz de aplicabilidad del `README.md` lista las seis capas, con `sí` o `no` y la razón; una capa «no» no tiene archivo.

```
| Capa | Aplica | Razón o archivo |
| L1 Función | no | Es infraestructura compartida, sin funciones de usuario |
| L2 Aplicación | no | No hay software propio |
| L5 Servidores y red | sí | L5-servidores-y-red.md |
| L6 Nube e IaC | sí | L6-nube-e-iac.md |
```

Ejemplos de paquete:

| Caso | Archivos |
|---|---|
| **Solo red** (por ejemplo, la red de un laboratorio o un segmento) | `README.md` (con ficha), `inventario.json`, `L5-servidores-y-red.md`, y `L6-nube-e-iac.md` si hay recursos de nube. Diagramas: de 0 a 2 |
| **Producto instalado** (GLPI, plataforma Git) | `README.md`, `inventario.json`, L1, L2 (mapa de personalización), L3, L5; L4 y L6 si hay bases o recursos de nube propios |
| **Código propio** | Todas las capas; L5 y L6 si el despliegue lo justifica |
| **Plataforma de varios servicios** (Compose, Kubernetes) | L1, L2 (servicios y su rol), L3 (flujos de señales y de alertas), L4 (almacenes), L5, L6 si hay nube |

## 6. Comprobación

Automática, antes de revisar el contenido (`scripts/verificar_paquete.py <paquete> --fuente <repositorio del sistema>`):
1. Existen `README.md` e `inventario.json`; cada capa marcada «sí» tiene su archivo y ninguna «no» lo tiene.
2. Cada archivo tiene encabezado, las 8 secciones en orden y pie con commit.
3. Todo elemento del inventario tiene ID único, estado válido y, si es `verificado`, al menos una evidencia.
4. Todo ID citado en un documento o diagrama existe en el inventario, y todo elemento del inventario aparece en alguna tabla.
5. Los enlaces entre documentos resuelven; no hay rutas fuera del repositorio (salvo el campo «Repositorio» de la ficha, que puede dar la ruta local de un sistema sin remoto) ni patrones de credenciales.
6. Cada evidencia `archivo:línea` existe en el sistema y, si lleva un ancla `«texto»`, el texto aparece en esas líneas (P06); si está en otra línea del mismo archivo, y solo en una, es un aviso que `--reparar` corrige. Los diagramas pasan `lint_diagramas.py` y `verificar_salidas.py`.
7. Las tablas cumplen la regla 10: hasta 6 columnas y celdas de hasta 260 caracteres (P07, aviso).
8. Los conteos del texto coinciden con el inventario: los totales del README (P08, falla) y las filas de la tabla de cada capa frente a los elementos de esa capa en `inventario.json` (P08, aviso).
9. Si la ficha dice que es una **plataforma**, L3 tiene la sección «Cómo integrar una aplicación externa» (P09, falla).
10. Cada elemento de tipo `contenedor` lleva en el inventario el campo `donde` (dónde corre: VM, servicio administrado, contenedor) y la tabla de contenedores de L2 muestra la columna «Dónde corre» en lugar del tipo (P10, aviso).

Luego, a mano o con una pasada de verificación aparte: cada afirmación contra el sistema, con la tabla de correcciones.

## 7. Actualización

- Se revisa cada vez que cambia el commit de las fuentes del pie, o cada 180 días si no cambió nada (queda anotado «sin cambios»).
- Cambia solo lo afectado; se actualiza el pie de todo lo revisado.
- Un `por confirmar` se cierra únicamente con evidencia nueva.
- Los bloques `manual` no se tocan: si quedaron desactualizados, se avisa al responsable.
