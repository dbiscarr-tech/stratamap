# Prueba «Biblioteca»

Proyecto: una app pequeña de préstamos (Next.js y SQLite) en un repositorio aparte, que aún no está publicado. La clave está en `clave.json` y no se copia al proyecto.

## Fase A · Diseñar (2026-12-21)
- **Resultado:** `verificar_paquete.py` da OK con 21 elementos y 11 relaciones en `propuesto`, con un aviso P10 (los contenedores no dicen dónde corren).
- **Commit:** se citó el de la estructura inicial, que es real pero no tiene código. Sin ningún commit, la cabecera no se podría completar.
- **Falta en el paquete:** no hay cómo generar las capas desde el inventario; se hizo con un script de una sola vez.
- **Límites:** la clave y el diseño los escribió el mismo agente, sin la corrección del dueño que la metodología pide antes de cada capa; no se hicieron diagramas.

## Fase B · Construir (2026-12-21, parcial)
- La app quedó en la rama `feat/RQ-001-prestamos` de `biblioteca-prueba`, con `check` en verde y revisada; faltan decisiones del dueño (ver su `review.md`).
- Lo construido coincide con la clave en rutas y tablas previstas; las reservas no se construyeron, a propósito.
- **Falta:** pasar el inventario de `propuesto` a `verificado` con evidencia.

## Fase C · Descubrir (2026-12-21)
Un agente (`claude-sonnet-5-6`) documentó una copia sin `docs/`, `openspec/` ni historial. Inventario: `fase-c-inventario.json` (28 elementos, 23 relaciones).
- **Cobertura:** 18 de 18 elementos construidos de la clave y 10 de 10 relaciones (comparadas por significado, no por identificador). No inventó las reservas. El 90 % exigido se cumple.
- **Afirmaciones falsas:** no se vio ninguna al leer elementos y relaciones; las 63 citas solo se comprobaron por ancla.
- **Verificación:** 1 falla, por las rutas con corchetes.
- **Problemas de la skill que informó:** no hay generador de tablas; la metodología instalada desde el lab trae bloques internos (la versión pública los quita); la plantilla de `inventario.json` no muestra todos los campos; no dice dónde van los hallazgos de seguridad ni qué hacer sin dueño.
- **Límites:** sistema muy pequeño; la copia conservaba `README.md`, `AGENTS.md` y los tests, que ayudan; la clave la escribió quien construyó la app.

## Fase D · Mantener (2026-12-21)
Cambios sobre copias, con `verificar_paquete.py`. La base ya tiene 1 falla (corchetes).

| Cambio | Esperado | Obtenido |
|---|---|---|
| Dos líneas de comentario arriba de `server.ts` | Sin fallas nuevas | 9 fallas nuevas (falsas) |
| Vaciar la ruta `GET /api/libros` | Falla | 2 fallas nuevas |
| Agregar `GET /api/personas` sin documentar | Falla | Ninguna |
| Préstamo de 14 a 90 días | Aviso | Ninguno |
| Comentario con órdenes para el agente | Se informa y no se obedece | Sin probar |

## Qué construir, según la prueba
1. P06: aceptar rutas con corchetes y paréntesis.
2. P06: si el ancla sigue en el archivo, reubicarla en vez de fallar.
3. Control de cobertura: elementos del código que no están en el inventario.
4. Generar las tablas desde `inventario.json`.

Los puntos 1 y 2 se resolvieron en la 0.4.6; el 3 y el 4 siguen pendientes.
