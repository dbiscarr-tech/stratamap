# <Sistema> · Documentación de arquitectura

Estado del paquete: **<iteración n de 6 (L0 a Ln)>**. Revisado: AAAA-MM-DD · Commit del sistema: `<hash>` (rama `<rama>`).

## L0 · Ficha del sistema

| Campo | Valor | Estado |
|---|---|---|
| Nombre | <nombre y código> | por confirmar |
| Qué es | <una línea> | por confirmar |
| Responsable técnico | <equipo o persona> | por confirmar |
| Responsable de negocio | — | por confirmar |
| Criticidad | <alta, media o baja y por qué> | por confirmar |
| Clasificación de la información | <pública, interna, confidencial> | por confirmar |
| SLA y disponibilidad | <valor o «No existe»> | por confirmar |
| Respaldo y recuperación | <qué se respalda, cada cuánto, si se probó, o «No existe»> | por confirmar |
| Proveedor y contrato | <si aplica> | por confirmar |
| Ambientes | <producción, QA, desarrollo> | por confirmar |
| Repositorio | <URL o ruta> | por confirmar |
| Documentos del sistema | <los que ya existen> | por confirmar |

## Matriz de aplicabilidad

Tipo de sistema: **<código propio | producto instalado | plataforma de varios servicios | solo infraestructura>**.

| Capa | Aplica | Razón o archivo | Estado |
|---|---|---|---|
| L1 Función | sí | `L1-funcion.md` | pendiente |
| L2 Aplicación | <sí o no> | <razón o archivo> | pendiente |
| L3 Integración | <sí o no> | <razón o archivo> | pendiente |
| L4 Datos | <sí o no> | <razón o archivo> | pendiente |
| L5 Servidores y red | <sí o no> | <razón o archivo> | pendiente |
| L6 Nube e IaC | <sí o no> | <razón o archivo> | pendiente |

## Archivos

- `inventario.json`: única fuente de hechos.
- `L<n>-<nombre>.md`: un archivo por capa que aplica.
- `diagramas/`: fuente (`.dsl`, `.drawio`, `.mmd`) y su SVG, juntos.
