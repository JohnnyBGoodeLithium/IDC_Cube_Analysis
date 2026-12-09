---
name: idc-analysis
description: Analyze IDC desktop shipments and reconcile Form Factor and Gaming sources. Use for 4Q or 8Q market trends, TAM, competition, price band views, or NCA geography splits.
---

Start with [Excel intake and reconciliation](../../docs/start.md) and [other source workflows](../../docs/other.md). State the input layout, mapping, coverage and execution status. Use the mapped Excel importer for flat IDC sheets and the CSV pipeline only for already normalized paired files.

Read ../../docs/metrics.md and ../../docs/sources.md. Freeze Form Factor units as the market fact. Normalize field names into the documented CSV grain. Validate release and leaf keys. Allocate Gaming on reconciled keys only. Keep NCA parent totals invariant and preserve missing detail. Inspect Checks and Exceptions, then publish segment workbooks. Do not mix retail sell-out into IDC units.

For Lenovo analysis, apply [ownership rules](../../config/ownership.json) and read [metric definitions](../../docs/metrics.md). Preserve Company, Vendor and Product Brand separately. Report Group and BU explicitly, inspect Review and Unverified, and keep all vendors in market denominators.
