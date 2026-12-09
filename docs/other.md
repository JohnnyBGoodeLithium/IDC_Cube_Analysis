# 其他来源怎么操作

## 内部出货：已有固定版式入口

在仓库根目录运行：

```powershell
.\.venv\Scripts\python.exe src/internal.py D:\TDT\shipment.xlsx D:\TDT\shipment_audit_v01.xlsx
```

使用新输出名。仅支持 Export 表：前三行是数据类型、财季、维度标题；A–C 为 GEO、FORM FACTOR、PRODUCT，D–J 为七季实绩，K 小计，L 预测，M 预测小计，N 总计。固定窗口见 [口径](metrics.md)。换季或换版先更新适配器与核对项。检查源内无文字数量、无遗漏层级；脚本可能跳过非数值行，不能只看 PASS。

1. 看 Checks，把各 GEO、FF 和总计对回源。Model fact 是机型明细，Controls 不能再相加。只有区域总数的看 GEO aggregate only。
2. 用实际财季 × GEO × FF × 型号透视，筛 Actual；Forecast 单列。按批准的产品表补平台，保留原型号。旧款减少、新款增加、两者净变化同时列出。只凭出货无法判定零售接受度。
3. 七季实绩只能做有重叠的两个 4Q，标明重叠季。要同比补齐第八季。跨 IDC 比较先核财季日历、地理和机型范围。

## GfK / NPD：手工或 Agent 辅助

1. 每个 panel 单独保存来源、覆盖门店、国家、周截止日、币种、退货及外推规则。选连续 26 个完整周时列出首末周，不把重叠的 4W、26W、52W 相加。
2. 导出周 × 国家 × 渠道 × SKU 明细及单位、金额。只有榜单就标 Top sellers 样本。用厂商料号优先匹配产品表，规格推断记 estimated；商消混卖拆不开单列 unknown。没有覆盖写 N/A。
3. 按同店同周、FF、可比规格汇总销量和金额，ASP=金额合计/销量合计。交付 RetailFact、SKUMap、Coverage、Checks、TopSKU。先对回该 panel 合计，再与 IDC 并列观察，不能用零售样本当市场分母。

## NCA：从 EMEA 拆 Europe / META

锁定国家映射版本，列出未归属国家。两边按共同季度、段、PB、厂商等可用维度汇总。NCA 如含 Ultra Small，先在可比范围剔除；无法剔除时，用宽口径地区结构作估算，明确假设两地 TDT 留存比例相同。用地区量/父组量作权重乘 IDC FF 的 EMEA 台数，分母为零或国家覆盖不足留未知。明列两地权重、覆盖范围及回卷差异。没有 Gaming × 国家交叉时，同权重拆 Gaming 是额外假设。不要反推某个 SKU。

## 未知目录

先列文件、版本、sheet、时间、覆盖、粒度、是否快照或重复导出。每份只指定一个角色：主量、系数、独立对照、控制合计或暂不使用。跨版本不直接追加。保存清单和转换记录在本地。
