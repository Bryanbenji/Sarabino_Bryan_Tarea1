# Comercial Andina · Recuperación de blobs eliminados con Bicep

**Autor:** Bryan Sarabino

## Descripción de la solución

Para reducir el riesgo de pérdida de documentos por eliminación accidental, la plantilla `main.bicep` reutiliza el módulo `modules/storage.bicep` en desarrollo y pruebas. Cada entorno proporciona sus valores mediante un archivo `.bicepparam`. Así, el plazo de recuperación puede cambiar en un entorno sin modificar la plantilla compartida.

El módulo define una cuenta `StorageV2` y configura la eliminación temporal (*soft delete*) en el servicio Blob `default`. La propiedad `deleteRetentionPolicy.enabled` activa la protección y `deleteRetentionPolicy.days` recibe el valor de `retentionDays`, un entero de 1 a 365. Durante ese plazo se pueden recuperar los blobs eliminados. La política se aplica al servicio Blob de cada cuenta, incluido el contenedor `documentos`.

El contenedor se declara privado mediante `publicAccess: 'None'`. La cuenta mantiene el bloqueo del acceso público a blobs (`allowBlobPublicAccess: false`), exige HTTPS y establece TLS 1.2 como versión mínima.

## Configuración inicial y final

| Entorno | Archivo de parámetros | Retención inicial | Retención final |
|---|---|---:|---:|
| Desarrollo (`dev`) | `params/dev.bicepparam` | 7 días | 7 días |
| Pruebas (`test`) | `params/test.bicepparam` | 14 días | 30 días |

## Resultados obtenidos

**Validación inicial.** La compilación y el análisis estático con Bicep CLI 0.49.2 finalizaron sin errores. Los Snapshots iniciales confirmaron que ambos entornos definían el contenedor privado y la eliminación temporal con los plazos previstos.

**Comparación antes de actualizar la referencia.** Se modificó únicamente `retentionDays` en `params/test.bicepparam`. Al ejecutar Bicep Snapshot en modo `validate` contra las referencias originales, `dev` pasó la validación con 7 días. En `test`, la validación señaló una única diferencia respecto de la referencia de 14 días.

```text
~ properties.deleteRetentionPolicy.days: 14 => 30
```

**Validación final.** Se regeneró únicamente `params/test.snapshot.json` en modo `overwrite`. Ambos entornos pasaron la nueva validación. La comparación en Git confirmó que el parámetro y el Snapshot de `dev` permanecieron intactos. Las comprobaciones fueron locales y verificaron la configuración prevista sin desplegar recursos en Azure.

## Video

[Ver la comparación de Snapshots antes de actualizar la referencia de test](./comparacion.mp4)
