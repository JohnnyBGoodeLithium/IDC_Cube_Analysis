---
name: idc-analysis
description: Analyze IDC desktop shipments and reconcile Form Factor and Gaming sources. Use for 4Q or 8Q market trends, TAM, competition, price band views, or NCA geography splits.
---

Read ../../docs/metrics.md and ../../docs/sources.md. Freeze Form Factor units as the market fact. Normalize field names into the documented CSV grain. Validate release and leaf keys. Allocate Gaming on reconciled keys only. Keep NCA parent totals invariant and preserve missing detail. Run ../../src/pipeline.py, inspect Checks and Exceptions, then publish segment workbooks. Do not mix retail sell-out into IDC units.
