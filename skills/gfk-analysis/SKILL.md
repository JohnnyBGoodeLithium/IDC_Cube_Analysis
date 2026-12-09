---
name: gfk-analysis
description: Analyze GfK retail sell-out and competitive SKU performance. Use for retailer or channel comparisons, price ladders, weighted ASP, and checking whether a panel supports a sell-out claim.
---

Start with [Excel intake and reconciliation](../../docs/start.md) and [other source workflows](../../docs/other.md). State the input layout, mapping, coverage and execution status.

Read ../../docs/sources.md and ../../docs/metrics.md. First confirm whether the supplied export is GfK or NPD and its coverage, period, aggregation, return logic and currency. Preserve source SKU/retailer, verify chassis and CPU mappings, reject total-plus-leaf duplication. Calculate weighted ASP from sales value and units. Treat blanks, N/A, zero and returns separately. Compare similar offers for the same channel and time window; label limits before inferring GEO demand. Keep a separate retail fact and workbook appendix. Obtain a representative export and approve its schema before claiming automated GfK ingestion.
