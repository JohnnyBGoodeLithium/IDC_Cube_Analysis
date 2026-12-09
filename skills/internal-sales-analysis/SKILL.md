---
name: internal-sales-analysis
description: Audit internal desktop shipment exports. Use for fiscal quarter comparisons by geography, form factor, or model, portfolio transitions, and actual-versus-forecast comparisons.
---

Start with [Excel intake and reconciliation](../../docs/start.md) and [other source workflows](../../docs/other.md). State the input layout, mapping, coverage and execution status.

Read ../../docs/sources.md and ../../docs/metrics.md. Use fiscal labels from the export. Verify row hierarchy and calculate leaf roll-ups against page totals. Preserve aggregate-only GEOs without inventing products. Run ../../src/internal.py on the recognized Export layout. Check reported anomalies and segment labels; do not infer empty cells mean discontinued. Map platform by confirmed catalog and mark unknowns. Keep forecast a separate measure and compare like fiscal windows.
