# 数据源、并表与追溯

## 一张主事实，四种观察

| 来源 | 角色 | 键与处理 |
|---|---|---|
| IDC Form Factor / Product Detail | 市场单位主事实 | 先确定 release、完整原生桶和叶子维度。建议 grain：Calendar Quarter × Segment × GEO × Native PB × Vendor × Brand × Product Brand × Processor Vendor × Processor Brand × Product Detail。实际要按源补齐尚缺维度。地理总计、PB 总计等不能与叶子一起累加。 |
| IDC Gaming | 参数参考，补 Gaming / Non-gaming | 先折到两源共有键，再将 Gaming 系数回写主表；若无 FF，不能直接断定某条原生记录就是 Gaming。 |
| NCA / Country split | 区域拆分权重 | 先统一国家→Europe/META 与 scope；每一父组权重和=1。只给受支持的地区、FF、PB、CPU/OEM 拆分，不拿全价位权重冒充主流细分。子地区和回到 EMEA；没有足够交叉粒度报 N/A 或清楚标估算。 |
| GfK / NPD | 零售售出、SKU、渠道和成交价验证 | 单列独立 fact；数据品牌不可互换。按 Country/retailer/period/offer & returns 粒度核对。NPD 26W 与 IDC 4Q、内部财季不可直接相除。消费 SKU 可通过型号证据跨消费/商用标签合并，仍是样本。 |
| 内部出货 Export | 型号、GEO、FF、财季实绩与 forecast | 对齐数据类型、财季、映射（机型、平台）。总计与叶子分离；遇 PRC 仅有区域总量，保留控制行，不补造机型。 |
| 外部汇总文件夹 | 待确认来源包 | 先生成 inventory：文件/版本/所属来源/工作表/粒度/访问权限/用途。未取得确切路径或清单前不猜内容；若包含多来源，按本表拆流，不先合并。 |

不要把不同口径堆进 Excel 一张宽表再 SUM。推荐每个来源一张事实表，共用 GEO、产品映射、时间窗口和 PB 等受控维表。若需要一张“一览底表”，按 metric_id / source / measure / period / scope 纵向放结果，不跨 source 汇总。计算型宽表只做专用导出。

## IDC Gaming 配对的可执行规则

1. A 是 IDC FF 市场主表；B 在原始 Gaming 文件内将 gaming/native total 按共有键汇总。把重复源组合键当审计问题；同一共有键允许 A 有不同 FF。
2. 先核父组总量，父组不平则整组未分类。通过后优先细键：季度、segment、GEO、原生 PB、Vendor、Brand、Product Brand、Processor Vendor、Processor Brand。Gaming 无 FF 时，若 A/B 组原始总量一致，按组 Gaming/Total 分到该组各 FF，标签为 matched allocation。即使配平也不是 SKU 级证实。
3. 剩余可尝试 fallback：季度、segment、GEO、原生 PB、Vendor。只有父组总量也配平，且残余 Gaming 在 [0,未分配 A] 时，才把残余比例用在尚未分配的 A 行。
4. 其余保持 unclassified；不把缺 Gaming 标成 Non-gaming，不填 0 系数作伪确定值。匹配误差只允许预设绝对精度；接近不代表维度相同。
5. 每行 x：gaming=x×g、non_gaming=x×(1−g)，或 unclassified=x。每个源键/父层和整表验守恒。对账另列 observed、matched allocation、fallback、unclassified 和 Gaming-only keys。
6. 多套系数都要保留版本、源行锚点、匹配键、分子/分母；不要在同一份 AMD 或 GEO 指标中混用来自不同版本的估值。NCA 分摊是独立模型，需要在自己的父层做同样回卷检查。

## 审计表口径

- Raw = 原始数据不可覆盖。存原文件哈希、sheet + row、导入时间、申请口径、转换版本。二次输出只有基于底表生成的视图，禁止手改后冒充 Raw。
- Fact 和 Parameters = 按 source row ID 追到源资料；主表重复键、参数重复、部分覆盖、跨界 PB 和未映射维度单独列。
- 血缘锚：PPT 指标 ID → report/bridge 行 → 主键和参数 → 源行。选定层级合计应与主表一致。
- GfK/NPD 的未观察到、明确零销量、负净退货与样本不可比要分别处理；符合样本才能比较同店、同周、在库销量。ASP 须用聚合销售额÷销量重新加权。
