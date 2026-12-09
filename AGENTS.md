# Agent working rules
1. Start with docs/start.md and docs/other.md. Read docs/metrics.md, docs/sources.md and the source-specific SKILL.md. Before computing, write down source/version, business scope, units, actual/forecast, time windows and grain.
2. Keep raw immutable. Hash raw, record worksheet/key/row and approved field mappings. Never recursively ingest an unknown folder wholesale or treat totals and leaf rows as additive.
3. Build the Form Factor-based IDC fact first. Join prepared parameters with explicit cardinality checks. Never add NPD/GfK, internal shipments or NCA to IDC market units. Do not equate unlabeled/Others rows with white box.
4. Calculate with code or checked Excel/Power Query operations; emit manifest, mapping, reconciliation and unmatched rows before publication. Keep unresolved visible and distinguish observed/estimated/forecast.
5. Produce segment Excel views from the same fact and reference Excel metric IDs in slide notes. Use design tokens for all presentation objects. No invented inputs, thresholds or reclassified models.
6. Only distribute files to user-authorized destinations. Never commit raw files, company-level unit data or credentials to a remote.
