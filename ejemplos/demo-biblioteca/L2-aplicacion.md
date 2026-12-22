# L2 · Aplicación · Biblioteca
Sistema: Biblioteca · Capa: L2 · Ambiente: todos
Estado del documento: borrador · Revisado: 2026-12-19 por agente, sin revisión del dueño · Commit: `a1b2c3d`

## 1. Propósito y alcance
De qué piezas de software se compone la biblioteca.

## 2. Resumen
- Una aplicación web, una API y una base de datos.

## 3. Inventario

| ID | Nombre | Tipo | Dónde corre | Estado | Evidencia |
|---|---|---|---|---|---|
| L2-web | Aplicación web | contenedor | Servicio web | verificado | `web/app.tsx:1` |
| L2-api | API | contenedor | Servicio web | verificado | `src/app.py:1` |
| L2-base | Base de datos | base de datos | Base administrada | verificado | `db/esquema.sql:1` |

## 4. Relaciones y flujos

| Desde | Hacia | Qué hace | Protocolo | Estado | Evidencia |
|---|---|---|---|---|---|
| L2-web | L2-api | Envía las operaciones | JSON, HTTPS | verificado | `web/app.tsx:20` |
| L2-api | L2-base | Lee y escribe préstamos | SQL | verificado | `src/datos.py:4` |

## 5. Diagramas
Contenedores ([fuente](workspace.dsl), [imagen](contenedores.svg)). Línea continua: comprobado; punteada: por confirmar.

![Contenedores de la biblioteca](contenedores.svg)

## 6. Brechas y por confirmar
- **Despliegue:** lo opera otro equipo.

## 7. Riesgos
<!-- manual -->
La base no tiene respaldo documentado.
<!-- /manual -->

## Pie de trazabilidad
- Escrito contra el commit `a1b2c3d` (2026-12-19); entorno consultado: ninguno.
- Fuentes: ficticias; este ejemplo existe solo para mostrar el formato.
