# Biblioteca (sistema ficticio) · Documentación de arquitectura

Estado del paquete: **iteración 1 (L0 a L2)**. Ejemplo **inventado** para mostrar el formato: el sistema no existe y su evidencia apunta a archivos imaginarios. Revisado: 2026-12-19 · Commit del sistema: `a1b2c3d` (rama `main`).

## L0 · Ficha del sistema

| Campo | Valor | Estado |
|---|---|---|
| Nombre | Biblioteca | verificado |
| Qué es | Aplicación web con la que una biblioteca presta libros y avisa de las devoluciones | verificado |
| Responsable técnico | Equipo de plataforma (ficticio) | por confirmar |
| Criticidad | Media: sin ella los préstamos se anotan a mano | por confirmar |
| SLA y disponibilidad | No existe | por confirmar |
| Respaldo y recuperación | No existe | por confirmar |
| Repositorio | `ejemplo/biblioteca` (ficticio) | por confirmar |

## Matriz de aplicabilidad

Tipo de sistema: **código propio**.

| Capa | Aplica | Razón o archivo | Estado |
|---|---|---|---|
| L1 Función | sí | `L1-funcion.md` | hecha |
| L2 Aplicación | sí | `L2-aplicacion.md` | hecha |
| L3 Integración | sí | Correo e inicio de sesión | pendiente |
| L4 Datos | sí | Una base relacional | pendiente |
| L5 Servidores y red | no | Lo opera otro equipo | — |
| L6 Nube e IaC | no | Sin recursos propios | — |

## Archivos
- `inventario.json`: fuente de hechos (8 elementos, 10 relaciones).
- `L1-funcion.md`: función y relaciones.
- `L2-aplicacion.md`: contenedores.
- `workspace.dsl`, `workspace.json`, `contexto.svg` y `contenedores.svg`: modelo de Structurizr con el estilo estándar, su exportación y los diagramas (para probar `lint_diagramas.py`).
