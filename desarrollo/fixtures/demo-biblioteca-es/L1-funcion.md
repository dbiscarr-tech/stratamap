# L1 · Función · Biblioteca
Sistema: Biblioteca · Capa: L1 · Ambiente: todos
Estado del documento: borrador · Revisado: 2026-12-19 por agente, sin revisión del dueño · Commit: `a1b2c3d`

## 1. Propósito y alcance
Qué hace la biblioteca y con quién se relaciona. Cubre la aplicación web; deja fuera el servidor y la red.

## 2. Resumen
- Los **lectores** buscan libros y piden préstamos; los **bibliotecarios** registran devoluciones.
- Avisa por correo cuando se acerca una devolución.
- El inicio de sesión lo valida un proveedor de identidad externo (por confirmar).

## 3. Inventario

| ID | Nombre | Tipo | Estado | Evidencia |
|---|---|---|---|---|
| L1-lector | Lector | persona | verificado | `src/rutas.py:12` |
| L1-bibliotecario | Bibliotecario | persona | inferido | `src/rutas.py:40` |
| L1-biblioteca | Biblioteca | sistema | verificado | `src/app.py:1` |
| L1-correo | Servidor de correo | externo | verificado | `src/avisos.py:8` |
| L1-identidad | Proveedor de identidad | externo | por confirmar | `src/login.py:5` |

## 4. Relaciones y flujos

| Desde | Hacia | Qué hace | Protocolo | Estado | Evidencia |
|---|---|---|---|---|---|
| L1-lector | L1-biblioteca | Busca libros y pide préstamos | HTTPS | verificado | `src/rutas.py:12` |
| L1-bibliotecario | L1-biblioteca | Registra devoluciones | HTTPS | inferido | `src/rutas.py:40` |
| L1-biblioteca | L1-correo | Avisa de devoluciones | SMTP | verificado | `src/avisos.py:8` |
| L1-biblioteca | L1-identidad | Valida el inicio de sesión | OIDC | por confirmar | `src/login.py:5` |

## 5. Diagramas
Contexto ([fuente](workspace.dsl), [imagen](contexto.svg)).

![Contexto de la biblioteca](contexto.svg)

Leyenda: verde, persona; azul, el sistema; gris, externo; línea o borde punteado, por confirmar.

## 6. Brechas y por confirmar
- **Proveedor de identidad:** falta confirmar cuál es y quién lo administra.

## 7. Riesgos
<!-- manual -->
Sin respaldo documentado: una pérdida de la base dejaría los préstamos sin registro.
<!-- /manual -->

## Pie de trazabilidad
- Escrito contra el commit `a1b2c3d` (2026-12-19); entorno consultado: ninguno.
- Fuentes: ficticias; este ejemplo existe solo para mostrar el formato.
