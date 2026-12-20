# Comercial Andina · Recuperación de blobs

La plantilla compartida crea el contenedor privado `documentos` y activa la eliminación temporal de blobs. Cada entorno define su plazo mediante `retentionDays`. Se mantienen HTTPS obligatorio, TLS mínimo 1.2 y el bloqueo del acceso público a blobs.

| Entorno | Retención inicial | Retención final |
|---|---:|---:|
| dev | 7 días | 7 días |
| test | 14 días | 30 días |

Con Bicep CLI 0.49.2, la compilación y el linter finalizaron sin errores. Antes de actualizar las referencias, la validación de dev pasó y la de test detectó únicamente el cambio de `deleteRetentionPolicy.days` de 14 a 30. Se actualizó solo el Snapshot de test y ambas validaciones pasaron.

Para reproducir la validación local en Bash se usa el mismo contexto de la clase.

```bash
bicep build main.bicep --stdout > /dev/null
bicep lint main.bicep
for env in dev test; do
  bicep snapshot "params/$env.bicepparam" --mode validate \
    --subscription-id 00000000-0000-0000-0000-000000000000 \
    --resource-group rg-udla-iac-demo --location eastus
done
```

[Ver comparación de Snapshots (video)](comparacion.mp4)
