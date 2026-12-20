# Tarea 3 · Publicación y recuperación de versiones del portal de pedidos

**Bryan Sarabino · Comercial Andina**

El portal permite cambiar el límite de pedidos por entorno sin generar una imagen para cada configuración. La recuperación se realiza sustituyendo únicamente el contenedor de pruebas por una versión anterior almacenada en GitHub Container Registry (GHCR).

## Cómo se determina el límite

El [Dockerfile](Dockerfile) utiliza Python 3.12 y recibe el argumento de construcción `VERSION`. La imagen conserva ese valor en `APP_VERSION`. Al recibir una solicitud `GET /pedidos/limite`, el [manejador HTTP](app/main.py) selecciona el límite predeterminado de la versión y consulta `LIMITE_PEDIDOS`. Si la variable está definida, convierte su valor a entero y lo utiliza en la respuesta JSON.

La versión 1.0 admite 10 pedidos por defecto y la 2.0 admite 20. En desarrollo se pasa `-e LIMITE_PEDIDOS=5` al crear el contenedor. En pruebas se omite la variable para observar el valor propio de cada versión. El modo de mantenimiento permanece desactivado.

## Construcción y publicación en GHCR

El [pipeline principal](.github/workflows/ci.yml) conserva la validación de Bicep, las ocho pruebas de Python y la comprobación de disponibilidad de la tarea 2. Tras superar estos controles, dos jobs en paralelo invocan el [workflow de publicación](.github/workflows/publicar.yml), uno por versión.

Cada job construye una imagen y arranca dos contenedores locales, uno con el límite predeterminado y otro con el límite de 5. El [script de verificación](scripts/verificar.sh) comprueba el código HTTP 200, el estado `activo` y la versión en ambas rutas. En `/pedidos/limite` también exige que el límite numérico coincida con el esperado. Solo entonces se ejecuta `docker push` sobre la misma imagen local, sin volver a construirla.

### Imágenes publicadas

Registro de imágenes en GHCR — `ghcr.io/bryanbenji/sarabino_bryan_tarea1`

| Etiqueta | Límite predeterminado | Digest publicado y verificado en la descarga |
|---|---:|---|
| [1.0 · Publicación](https://github.com/Bryanbenji/Sarabino_Bryan_Tarea1/actions/runs/50664277086/job/156334241913) | 10 | `sha256:67d437301d43a58d444f40a7f22f3757e54f42c329297ab9a04fa79c2bd628fc` |
| [2.0 · Publicación](https://github.com/Bryanbenji/Sarabino_Bryan_Tarea1/actions/runs/50664277086/job/156333978399) | 20 | `sha256:e9eae27fe538f01143eaa1f0cefb23eed0b053607eb3e8c0817bc1659ea0292d` |

En la [ejecución de GitHub Actions](https://github.com/Bryanbenji/Sarabino_Bryan_Tarea1/actions/runs/50664277086), GHCR aceptó la versión 2.0 en el primer intento. La publicación de la 1.0 se completó al reintentar el job fallido. Cada job devolvió la referencia `imagen@sha256:…` registrada por GHCR. El job de recuperación descargó ambas imágenes por digest en un runner independiente. Así se seleccionó el contenido exacto probado, aunque una etiqueta se reasigne posteriormente.

## Recuperación selectiva de pruebas

Los dos contenedores se ejecutaron simultáneamente. Cada uno escuchó en el puerto interno 8080, publicado como 8081 para `dev` y 8082 para `test`. La tabla resume las respuestas reales de [las comprobaciones HTTP antes y después de la recuperación](https://github.com/Bryanbenji/Sarabino_Bryan_Tarea1/actions/runs/50664277086/job/156334393079).

| Escenario | Desarrollo · puerto 8081 | Pruebas · puerto 8082 |
|---|---|---|
| Inicial | v2.0 · 5 pedidos configurados | v2.0 · 20 pedidos predeterminados |
| Tras recuperar `test` | v2.0 · 5 pedidos configurados | v1.0 · 10 pedidos predeterminados |

En el escenario inicial, ambos contenedores usaron el mismo digest de la versión 2.0. La diferencia entre 5 y 20 pedidos demuestra que la variable de entorno tiene prioridad sobre el valor predeterminado.

Para recuperar la versión anterior, el workflow eliminó únicamente el contenedor `test` con `docker rm -f test` y lo creó de nuevo en el puerto 8082 con el digest de la versión 1.0, sin ejecutar otra construcción. Las solicitudes a `/salud` y `/pedidos/limite` devolvieron HTTP 200 en ambos entornos antes y después del cambio. El estado se mantuvo en `activo`.

Además de comprobar el límite de 5 pedidos, se compararon con `docker inspect` el identificador completo y la hora de inicio de `dev`. Ambos valores permanecieron idénticos. Esto confirma que el contenedor de desarrollo siguió en ejecución sin reiniciarse ni ser reemplazado.
