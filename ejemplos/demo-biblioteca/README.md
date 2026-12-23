# Biblioteca (sistema ficticio) · Documentación de arquitectura

Estado del paquete: **completo en las capas que aplican (L0 a L4)**. Ejemplo **inventado**: el sistema no existe; su código está en `../demo-library/source/` solo para poder comprobar la evidencia. Revisado: 2026-12-22 · Commit del sistema: `a1b2c3d` (rama `main`).

## L0 · Ficha del sistema

| Campo | Valor | Estado |
|---|---|---|
| Nombre | Biblioteca | verificado |
| Qué es | Aplicación web con la que una biblioteca presta libros y envía recordatorios de devolución | verificado |
| Responsable técnico | Equipo de plataforma (ficticio) | por confirmar |
| Responsable de negocio | — | por confirmar |
| Criticidad | Media: sin ella los préstamos se anotan a mano | por confirmar |
| Clasificación de la información | Interna, con datos personales | por confirmar |
| SLA y disponibilidad | No existe | por confirmar |
| Respaldo y recuperación | No existe | por confirmar |
| Proveedor y contrato | — | por confirmar |
| Ambientes | producción | por confirmar |
| Repositorio | `example/biblioteca` (ficticio) | por confirmar |
| Documentos del sistema | No existen | por confirmar |

## Matriz de aplicabilidad

Tipo de sistema: **código propio**.

| Capa | Aplica | Motivo o archivo | Estado |
|---|---|---|---|
| L1 Función | sí | `L1-funcion.md` | hecha |
| L2 Aplicación | sí | `L2-aplicacion.md` | hecha |
| L3 Integración | sí | `L3-integracion.md` | hecha |
| L4 Datos | sí | `L4-datos.md` | hecha |
| L5 Servidores y red | no | Supuesto del ejemplo: lo opera otro equipo (por confirmar) | — |
| L6 Nube e IaC | no | Supuesto del ejemplo: sin recursos propios (por confirmar) | — |

## Archivos

- `inventory.json`: fuente de hechos (15 elementos, 19 relaciones).
- `L1-funcion.md`
- `L2-aplicacion.md`
- `L3-integracion.md`
- `L4-datos.md`
- `workspace.dsl`, `workspace.json`, `context.svg` y `containers.svg`: modelo Structurizr, su exportación y los diagramas.

## Comprobarlo

Desde la raíz del repositorio:

```
python3 -I scripts/verify_package.py ejemplos/demo-biblioteca --source ejemplos/demo-library/source
```
