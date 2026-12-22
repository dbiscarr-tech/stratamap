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
| L1-lector | L2-web | Pide préstamos | HTTPS | verificado | `src/rutas.py:12` |
| L1-bibliotecario | L2-web | Registra devoluciones | HTTPS | inferido | `src/rutas.py:40` |
| L2-api | L1-correo | Avisa de devoluciones | SMTP | verificado | `src/avisos.py:8` |
| L2-web | L1-identidad | Valida el acceso | OIDC | por confirmar | `src/login.py:5` |

## 5. Diagramas
Contenedores ([fuente](workspace.dsl), [imagen](contenedores.svg)).

![Contenedores de la biblioteca](contenedores.svg)

Leyenda: verde, persona; azul, propio; gris, externo; cilindro, base de datos; línea o borde punteado, por confirmar.

## 6. Brechas y por confirmar
- **Despliegue:** lo opera otro equipo.

## 7. Riesgos
<!-- manual -->
La base no tiene respaldo documentado.
<!-- /manual -->

## Pie de trazabilidad
- Escrito contra el commit `a1b2c3d` (2026-12-19); entorno consultado: ninguno.
- Fuentes: ficticias; este ejemplo existe solo para mostrar el formato.
