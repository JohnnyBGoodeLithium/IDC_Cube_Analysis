# CSV input contracts

Fact CSV: source_ref, segment, quarter, geo, pb, vendor, brand, product_brand, cpu_vendor, cpu_brand, form_factor, units. source_ref is a unique human-readable location (e.g. idc.xlsx#Fact!42). segment = Consumer / SMB / REL for publishing; other nonblank segments remain in master and exceptions. quarter=YYYYQn. pb is the exact native bucket after normalization, never guessed using ASP. Numeric units nonnegative. One row per full dimensional key; source_ref is not part of that key.

Gaming CSV: same dimensions through cpu_brand (no form_factor), source_ref, units, gaming_units. Supply one row per detailed key and auditable source ref; gaming_units must lie in [0,units]. Omit a key if unknown; send explicit zero if observed. Blank/unmapped dimensions should be resolved upstream; use explicit source sentinel if verified, never collapse unknown against a guessed named value.

Source tables with more dimensions must be exported at the declared grain using a verified aggregation before ingestion. source_ref can point to a normalized export and its upstream lineage manifest. Never use these contracts to imply vendor names or territories are interchangeable.

NCA and retail need separate facts. Derive stable market bridge slices (same GEO, segment, dates, FF, PB) before comparison. Internal adapter recognizes the specific hierarchical Export tab; logs source sheet and physical row.
