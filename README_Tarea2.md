# Tarea 2 · Validación de disponibilidad del portal de pedidos

**Bryan Sarabino · Comercial Andina**

El pipeline de GitHub Actions autoriza la entrega únicamente cuando el portal iniciado desde el artefacto probado responde a `GET /salud` con **HTTP 200** y el campo JSON **`estado: "activo"`**. Ambas condiciones son obligatorias. Por ejemplo, un HTTP 200 con un estado distinto de `activo` también bloquea la entrega.

## Resultados de GitHub Actions

| Ejecución | `MAINTENANCE_MODE` | Pruebas aprobadas | HTTP | `estado` | Resultado |
|---|---|---:|---:|---|---|
| [1 · Mantenimiento activado](https://github.com/Bryanbenji/Sarabino_Bryan_Tarea1/actions/runs/50660754595) | `true` | 8/8 | 503 | `mantenimiento` | Entrega bloqueada |
| [2 · Mantenimiento desactivado](https://github.com/Bryanbenji/Sarabino_Bryan_Tarea1/actions/runs/50660827668) | `false` | 8/8 | 200 | `activo` | Entrega aprobada |

## Implementación y cobertura de pruebas

El manejador HTTP de [app/main.py](app/main.py) consulta `MAINTENANCE_MODE` al procesar cada solicitud a `/salud`. Elimina espacios y convierte el valor a minúsculas antes de compararlo con `true`. Si la variable está ausente, utiliza `false` y responde con HTTP 200 y estado `activo`. La ruta raíz `/` conserva su comportamiento original.

Se conservaron las [cinco pruebas de tiempos de respuesta](tests/test_main.py). Las [tres pruebas de salud](tests/test_salud.py) cubren la variable ausente, desactivada y activada. Cada caso usa `patch.dict(os.environ)` para aislar la configuración, inicia un servidor HTTP local en un puerto asignado por el sistema y comprueba tanto el código HTTP como el campo `estado` de la respuesta JSON. Al terminar, se restaura el entorno original.

## Flujo de validación y entrega

El [workflow de integración continua](.github/workflows/ci.yml) organiza la validación en tres jobs.

1. **`validar_iac`** compila la plantilla Bicep y los parámetros, ejecuta el linter y valida los Snapshots de desarrollo y pruebas. Este control se ejecuta en paralelo con las pruebas de la aplicación.
2. **`probar_app`** comprueba la sintaxis y ejecuta `python -m unittest discover -s tests -v`. Si las pruebas pasan, empaqueta la aplicación una sola vez en `portal-pedidos.tgz` y publica el artefacto `aplicacion-validada` junto con el identificador del commit y la suma SHA-256 del paquete.
3. **`preparar_artefacto`** requiere que ambos jobs anteriores finalicen correctamente. Descarga los artefactos, compara los identificadores de commit con `GITHUB_SHA` y verifica las sumas SHA-256. Así comprueba que el paquete corresponde a la revisión evaluada y que su contenido se mantuvo intacto. Después extrae ese mismo paquete, inicia el portal con `python -m app.main` y consulta `http://127.0.0.1:8080/salud`.

El workflow permite hasta 15 intentos de conexión mientras arranca el servidor. En cuanto recibe una respuesta HTTP, evalúa el código y el JSON. Un 503 es una respuesta válida del servidor que indica indisponibilidad, por lo que el control termina con un código de salida distinto de cero y bloquea la entrega.

## ¿Por qué pasaron las ocho pruebas y falló la primera entrega?

Las pruebas verifican si la aplicación responde como se especificó para cada configuración. La comprobación de entrega determina si la versión empaquetada está disponible con la configuración efectiva del pipeline. En la primera ejecución, devolver 503 cumplió el comportamiento esperado en mantenimiento y, al mismo tiempo, impidió aprobar la entrega.

En la segunda ejecución se cambió únicamente `MAINTENANCE_MODE` de `true` a `false`. El mismo control recibió HTTP 200 y estado `activo`. **El mantenimiento quedó desactivado en la rama `main`.**
