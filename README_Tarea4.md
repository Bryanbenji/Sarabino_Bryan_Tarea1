# Tarea 4 · Control operativo y seguridad del portal de pedidos

**Bryan Sarabino · Comercial Andina**

El portal debe responder correctamente y aplicar un límite de **5 pedidos**. Para evaluar ambas condiciones, el [workflow de GitHub Actions](.github/workflows/control.yml) ejecuta dos jobs independientes. El primero mide el comportamiento HTTP y bloquea la entrega si incumple los criterios. El segundo analiza los componentes de la imagen con Trivy y conserva el informe para decidir cómo gestionar los hallazgos.

## Imagen y configuración

Las tres ejecuciones descargaron la [versión 2.0 publicada en la tarea 3](README_Tarea3.md) mediante la misma referencia inmutable de GHCR.

```text
ghcr.io/bryanbenji/sarabino_bryan_tarea1@sha256:e9eae27fe538f01143eaa1f0cefb23eed0b053607eb3e8c0817bc1659ea0292d
```

Cada ejecución inició un contenedor con `MAINTENANCE_MODE=false`. El valor de [scripts/limite.txt](scripts/limite.txt) se pasó al contenedor mediante `LIMITE_PEDIDOS`. El [control de aceptación](scripts/control.py) mantuvo el valor esperado en 5, independientemente de la configuración del contenedor. Esta separación permite detectar una configuración equivocada sin cambiar la regla de negocio.

## Resultados de GitHub Actions

| Escenario y ejecución | Límite observado | Salud HTTP 200 | Límites correctos | Errores | Latencia p90 | Control |
|---|---:|---:|---:|---:|---:|---|
| [Inicial](https://github.com/Bryanbenji/Sarabino_Bryan_Tarea1/actions/runs/50665879662) | 5 | 20/20 | 20/20 | 0/40 · 0 % | 0,5528 ms | Aprobado |
| [Problemático](https://github.com/Bryanbenji/Sarabino_Bryan_Tarea1/actions/runs/50665968426) | 20 | 20/20 | 0/20 | 20/40 · 50 % | 0,5549 ms | Bloqueado |
| [Recuperado](https://github.com/Bryanbenji/Sarabino_Bryan_Tarea1/actions/runs/50666047171) | 5 | 20/20 | 20/20 | 0/40 · 0 % | 0,7467 ms | Aprobado |

**Diagnóstico.** En el segundo escenario, las 40 solicitudes devolvieron HTTP 200 y el p90 se mantuvo por debajo de 500 ms. Sin embargo, cada una de las 20 respuestas de `/pedidos/limite` informó 20 pedidos en lugar de 5. El control detectó las 20 discrepancias y terminó con código 1. Una comprobación limitada a `/salud` habría aprobado esa configuración.

**Recuperación.** Se restauró el valor de 5 en el archivo de configuración y se inició otro contenedor con el mismo digest, sin reconstruir la imagen. Las 20 consultas funcionales volvieron a entregar el valor correcto y la tasa de errores se redujo del 50 % al 0 %.

## Cómo se evaluó la entrega

El workflow espera el arranque del portal mediante una consulta a la raíz, fuera de la muestra. A continuación ejecuta 20 pares de solicitudes secuenciales a través de `127.0.0.1:8080`. En cada escenario se registran 40 observaciones, sin reintentar las solicitudes medidas.

- **Disponibilidad.** Las 20 respuestas de `/salud` deben devolver HTTP 200. El script comprueba además que el estado sea `activo` y la versión sea `2.0` en ambas rutas.
- **Funcionalidad.** Las 20 respuestas de `/pedidos/limite` deben devolver HTTP 200 e incluir el valor numérico `5` en el campo `limite`.
- **Tasa de errores.** Cada solicitud fallida se cuenta una sola vez, incluso si incumple varios criterios. Se incluyen errores de conexión, tiempos de espera, códigos HTTP incorrectos y respuestas JSON inválidas o funcionalmente incorrectas. La tasa se calcula como `100 × solicitudes fallidas / 40`. El máximo es 1 %. Con esta muestra, un solo error equivale al 2,5 %.
- **Latencia p90.** El script usa `perf_counter_ns()` desde el inicio de la solicitud hasta completar la lectura del cuerpo o detectar un fallo. Ordena los 40 tiempos y toma la observación 36, correspondiente al percentil 90 por rango más próximo. El máximo es 500 ms. Las mediciones describen el contenedor dentro del runner de GitHub Actions.

El script completa la muestra antes de evaluar el resultado. Si se incumple algún criterio, devuelve un código de salida distinto de cero. El paso de publicación de `mediciones.json` usa `if: always()` para conservar las observaciones y el resumen incluso cuando falla el control.

## Análisis de seguridad con Trivy

El job de seguridad exportó la imagen descargada mediante `docker save` y ejecutó `trivy image` con el análisis de vulnerabilidades habilitado. El [registro del análisis inicial](https://github.com/Bryanbenji/Sarabino_Bryan_Tarea1/actions/runs/50665879662/job/156338804811) muestra **208 hallazgos asociados a paquetes**. Trivy clasificó 51 como altos, 77 como medios, 69 como bajos y 11 con severidad desconocida. No registró hallazgos críticos. El artefacto `trivy` contiene el informe completo en formato JSON.

**Hallazgo prioritario.** Trivy identificó [CVE-2026-76642](https://security-tracker.debian.org/tracker/CVE-2026-76642) con severidad alta en `bsdutils`, versión `1:2.41.5-0+deb13u1`, de la familia `util-linux`. El problema afecta a operaciones de montaje que pueden ejecutar acciones privilegiadas después de que falle un programa auxiliar. El resultado identifica un componente afectado en la imagen. La prueba HTTP no determina si esa operación es accesible desde el portal.

**Acción recomendada.** El informe no indicó una versión corregida para ese paquete. Se recomienda mantener la ejecución sin privilegios, evitar permisos de montaje y verificar la actualización de Debian para la distribución de la imagen. Cuando esté disponible la corrección, se deberá generar una nueva imagen, repetir Trivy y el control operativo, y registrar su nuevo digest antes de promoverla. La recuperación del límite resolvió la configuración funcional y dejó pendiente este seguimiento de seguridad.
