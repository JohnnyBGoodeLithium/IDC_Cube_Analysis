# 指标与口径

| 词 | 定义与当前采用的规则 |
|---|---|
| Latest 4Q / Prior 4Q | IDC 2026Q3：2025Q4–2026Q3 vs 2024Q4–2025Q3。每段四个完整自然季、不重叠。内部文件用 Fiscal YQ，必须另记规则和日历映射。 |
| 8Q | 连续八季。趋势保留八个独立值；需要平滑另出 rolling 4Q，不能与当季同比混写。缺季不填零。 |
| 本次内部可比窗口 | 仅 7 个实绩季。两段完整 4Q 分别以 FY25/26 Q3 和 FY26/27 Q2 为末季，共用 FY25/26 Q3；这是 rolling comparison，不叫 YoY。FY26/27 Q3 是 ST Forecast，不并入任一实绩窗口。 |
| PB | Price Band。主流方案复用 $500–1,199，机器边界为 [500,1200)。标题用 <500 / 500–1,199 / 1200+。400–800、0–699/700–1099/1100+、六段等是各自的版本/敏感性，不跨版本混合。六段若要支持三段聚合，必须完全嵌套；任何跨界原生 bin 不按宽度硬拆，等原生明细或明确记录估算。 |
| TAM / Share / Delta | TAM 是定义范围内的单位总量；MS=分子/同窗同地同分组 TAM，ΔMS=差值（pp）。增长率=(新−旧)/旧，旧值 0 或缺失报 N/A；净增减是台数。占比在聚合后算，禁止平均平均值。 |
| ASP / TAM in revenue | ASP=金额÷台数，聚合时重新加权。只在金额可追溯时称收入；用 ASP× units 派生需标估算。PB 内 ASP 可以做配置/渠道比较，不应替代原生 PB，也不能无依据重切 IDC 价格桶。 |
| 产品分类 | 本项目 TDT=Tower DT + Small DT/SFF，Tiny/Mini/Ultra Small 是否剔除要看源分类。内部名称带 Tower 仍以 FF 栏和机型确认；8.2L 08IRR9 计入 SFF 的 NPD 机型匹配是估算。平台版本示例：08IRR9+08IAS10=Intel Desktop；08IRH9=Intel MoDT；08AKP10 HPT+KRK=AMD MoDT。 |
| Cons/SMB/REL | Cons=Consumer；SMB 含 Small Office；REL=Large+Very Large+Education+Government。不同数据源的分组字段不等价。每次导出保留未映射的 segment 并对账。 |
| GEO | ROW=NA+EMEA+Rest of APJ+LA；保留原始 GEO。IDC Rest of APJ 与内部 AP 不默认是同一地理口径。PRC 单列；REL 可加 XC candidate / 非候选。 |
| XC | PRC 内 Processor Vendor=Others 仅是候选 proxy，不能标成经认证的 XC。PC Vendor Others 是另一个维度，不等于白牌。海外不拆 XC。 |
| Named vs Peer | Named rival 排除 Lenovo 和 IDC PC Vendor Others；Peer=HP/Dell/Acer/ASUS，是 Named 的子集。不能用全价位具名分母对比同价位四家小计后直接归因。 |
