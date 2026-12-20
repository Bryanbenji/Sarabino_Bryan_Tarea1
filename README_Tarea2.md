# Tarea 2 · Comprobación de entrega del portal de pedidos

**Bryan Sarabino**

El job `probar_app` ejecuta las cinco pruebas originales y tres pruebas de `/salud` con la variable `MAINTENANCE_MODE` ausente, desactivada y activada. Si pasan, genera `portal-pedidos.tgz` y publica el artefacto `aplicacion-validada`.

El job `preparar_artefacto` descarga ese mismo paquete, verifica el commit y la suma SHA-256, lo extrae e inicia el portal. La entrega exige que `/salud` responda HTTP 200 y que el campo JSON `estado` sea `activo`.

## Ejecuciones de GitHub Actions

| Mantenimiento | Pruebas | Respuesta de /salud | Entrega | Ejecución |
|---|---|---|---|---|
| Activado | 8 de 8 | HTTP 503 · mantenimiento | Bloqueada | [Ejecución 1](https://github.com/Bryanbenji/Sarabino_Bryan_Tarea1/actions/runs/50660754595) |
| Desactivado | 8 de 8 | HTTP 200 · activo | Aprobada | [Ejecución 2](https://github.com/Bryanbenji/Sarabino_Bryan_Tarea1/actions/runs/50660827668) |

## ¿Por qué pueden pasar las pruebas y fallar la entrega?

Las pruebas aíslan la variable de entorno y verifican el contrato de cada configuración. Con mantenimiento activado, devolver HTTP 503 y `mantenimiento` es el comportamiento correcto. La comprobación de entrega evalúa si el portal en ejecución está disponible para recibir pedidos. Por eso rechaza ese mismo 503 aunque las pruebas pasen. La configuración final deja `MAINTENANCE_MODE` en `false`.
