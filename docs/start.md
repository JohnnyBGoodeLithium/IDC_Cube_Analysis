# 第一次跑分析：从 Excel 到可复查的数字

**推荐分工：第一次由人或有文件权限的 AI 看表、提出映射，业务负责人确认范围；以后同版式由脚本重复计算。** AI 可解释差异、写结论。没有文件访问或代码执行能力的聊天模型只能给操作建议，不能声称已导出。没有必要每季度把原表重新发给模型。

## 1. 先决定手上的文件走哪条路

| 手上有什么 | 怎么做 | 会得到什么 |
|---|---|---|
| IDC Form Factor 叶子明细 | 下文 Excel 入口，只配 fact | 市场总量、分段及趋势；Gaming 未知 |
| 再有同版 Gaming 明细 | 增配 gaming，另建结果目录 | 同一主表附系数、估算和异常 |
| 只有透视表、季度横排、多层标题或 Gaming 是分类行 | 先做第 3 步；不能直接喂脚本 | 两张平铺明细和原行对照 |
| 已规范化的两张 CSV | [字段契约](schema.md)，运行旧入口 | 固定配置窗口的四本 Excel |
| 内部 Shipment / Forecast | [分来源流程](other.md) | 独立对账 Excel |
| NCA、GfK、NPD、未知文件夹 | [分来源流程](other.md)，先人工或 AI 辅助整理 | 独立分析或系数；当前没有通用自动导入 |
| 要 PPT | 用审过的 Excel + [制图说明](../skills/tdt-presentation/SKILL.md) | 人或可执行的 Agent 制作；demo 仅展示样式 |

## 2. Windows 首次运行

安装 Python 3.12，下载仓库并解压。在含 README.md 的目录打开 PowerShell。下列命令均在此执行。原表放在本机获准目录，例如 D:\TDT，和仓库分开。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe src/try_excel.py out/walkthrough01
```

打开 out/walkthrough01：两张虚构输入、填好的 mapping.json 和 result 同时可见。打开 result/Consumer.xlsx → Analysis，第一季两行应为 60 / 40 台，Gaming 为 18 / 12。SMB、REL 空白是因为例子只有 Consumer。重跑换目录名。

## 3. 准备真实输入（首次最重要）

保留原文件只读副本。记录版本、筛选条件、单位、原始控制总量和日期。**在原透视表上独立读出控制总量**，不要从待验明细重新求和充当控制值。两表选同一版、同一时间范围、同一产品范围；Gaming 可以只给 Consumer，此时控制量各填各自范围。比较 4Q 需取足八季。原文件如果已是一行一条明细，可直接指定其文件名和 sheet。

- 透视表：优先导出底层明细，核查切片器与导出行数。只有透视视图时，切成表格布局、重复项目标签、关闭小计和总计，核对每层维度都展开，再复制为值。隐藏行和筛选行仍会被脚本读到，必须物理移除非目标行。不能取得品牌或 CPU 明细时，停止细键拆分。
- 季度横排：Excel 数据 → 从表格/区域 → Power Query，选季度列取消透视，将属性改为 quarter、值改为 units。保留原行和原季度列作为本地对照。只用自然季 YYYYQn、单位台，金额和份额不要混入。
- FF：选 Tower DT、Small DT，剔除 Ultra Small、AIO 等；每行保留原生 PB。先保留原细分，另建大段列，或使用内置映射（Small Office/Small Business/Medium Business → SMB；Large/Very Large/Education/Government → REL）。导入按大段折叠，若要 LB/VLB/Gov/EDU 另保留细分底表。不能靠产品名含 Tower 判断 FF。
- Gaming：若分 Gaming / Non-gaming 两行，按下节 K 分组，分别求和再相加得 units，Gaming 那一项是 gaming_units。若源另有 Total，只用它校验。缺分类必须核实，不能默认为零。若源只列 Gaming、缺同范围总量，先停。若源已有可靠 FF 交叉，优先另做直接匹配；当前入口按无 FF 参数表处理，会丢掉该信息。
- 两表均只留叶子、单行表头、数值而非公式。保留导出行到原文件/表/行的本地桥表。脚本只能追到它实际读取的工作簿。额外维度会被汇总；若它们影响拆分或存在重复导出，先查清。不要将两个季度版本叠加。

## 4. 字段对位：列名和值分两次处理

```powershell
mkdir D:\TDT\run01
Copy-Item config/idc.mapping.example.json D:\TDT\run01\mapping.json
.\.venv\Scripts\python.exe src/import_idc.py inspect D:\TDT\run01\fact.xlsx
.\.venv\Scripts\python.exe src/import_idc.py inspect D:\TDT\run01\gaming.xlsx
```

inspect 只预览每张表前八行、前 25 列。把文件放在 mapping.json 旁，或填写相对该文件的路径。用文本编辑器改副本：

1. end 填末季；file、sheet、header 分别填文件名、工作表名、表头行号（从 1 开始）。release 填同一发布版。没有 Gaming 时删除整个 gaming 配置或设为 null。
2. columns 左侧固定，右侧替换成你的实际表头，逐字匹配。aliases 是**单元格值**的翻译表，两边都要检查，未列值原样保留。示例：columns 中 geo 对应 Country；aliases 中 geo 下 North America 对应 NA。只有 Country 实际存大区时才这样映射。
3. control_units 分别填两表独立总量；Gaming 再填 control_gaming_units。核完叶子范围后才把 leaf_only_confirmed 改为 true。

| 标准字段 | 实际要找的内容 | 易错点 |
|---|---|---|
| quarter / segment / geo / pb | 自然季、客户段、大区、原生美元价格桶 | 两表统一标签；不能用 ASP 重切，不能把 ROW 合计也导入 |
| vendor / brand / product_brand | PC 厂商、品牌、产品系列 | 三列不可互填；厂商 Others 不代表白牌 |
| cpu_vendor / cpu_brand | 处理器厂商、处理器品牌或系列 | 与 PC 厂商分开，大小写和别名两表一致 |
| form_factor | 仅主表，Tower DT 或 Small DT | Gaming 无此维度时不把 FF 加入匹配键 |
| units / gaming_units | 总台数 / 其中 Gaming 台数 | 后者仅参数表需要，非百分比 |

## 5. 跑真实数据

```powershell
.\.venv\Scripts\python.exe src/import_idc.py run D:\TDT\run01\mapping.json D:\TDT\result01
```

结果目录必须尚不存在。报错时看提示的文件、行号或控制差异，修正后换结果目录。带 INCOMPLETE 的目录不可使用。下一季度复制映射，改文件、版本、截点、控制数并重查表头。无需再让 AI 手算。

## 6. 两表如何对位：先总后细

**P** = 季度 × 大段 × GEO × 原生 PB × PC 厂商。**K** = P + 品牌、产品系列、CPU 厂商、CPU 品牌。主表粒度是 K + FF。先分别聚合，再把一个系数对应到多条 FF 行，绝不把参数表总量加回市场。匹配是精确字符串比较，不做模糊匹配。

1. 先核 P 总量，绝对误差最多 0.0001 台。缺参数或不平，整个 P 暂列 unclassified，即便某个 K 碰巧相等。
2. P 相等后，K 总量也相等且分母有效，用参数表 Gaming / 总量。示例：K 下 Tower 60、SFF 40，参数表 30/100。分到 18 和 12，Non-gaming 为 42 和 28。两个 FF 的 30% 是共同假设，不能证明某 SKU 存在。
3. 未匹配部分用剩余量。例：P 合计 200，Gaming 50；已配 K 为 100、Gaming 30。剩余 K 共用 (50−30)/(200−100)=20%，标 parent_fallback。不要再次使用整组 25%。不能守恒就停。
4. 纯市场分析只用 units；无 Gaming 来源的 SMB/REL 不用解释其拆分。做 Consumer 拆分时单列未知和回退覆盖量，不能用 All 减已知 Gaming 冒充 Non-gaming。

## 7. 打开结果，先验再用

- IDC_Master.xlsx → Manifest 核版本、输入指纹和范围；Checks 看父组；Exceptions 查单边键、缺失和不平。matched 仅表示父组合计相符。空异常表也要核源范围。
- Analysis 是可透视底表。先按 segment、quarter、geo 汇总 units，对回源表；Consumer、SMB、REL 三本之和应等于 Master。验证每行 gaming + non_gaming + unclassified = units；按 method 汇总台数报告回退率与未知率。不要同时加总 Master 和三本子表。
- 任取一行，用 source_ref 找 Coefficients 的分子、分母、parameter_refs。查 fact_lineage.csv 和 gaming_lineage.csv 回到输入行。回退时还要扣除同 P 已匹配量。若有预处理，再查本地桥表。Excel 为计算快照，改输入后重跑。
- Metrics 看分季分配；Windows 看全量八季和两段 4Q。缺季留空；旧期为零不算增速。窗口不自动过滤 Fact，源范围要另核。市占需在 Analysis 自行透视：同窗同格厂商台数 ÷ 全厂商台数。3PB/6PB、XC、地域拆分和完整正式 PPT 尚需单独处理。
- 有未解释的差异就暂停该结论，保留可核验的全量。底表配平只能证明总数守恒，不能证明拆分准确。

## 8. 可直接交给其他 AI 的指令

> 先读 AGENTS.md、docs/start.md 和对应 SKILL.md。先只读盘点文件，列出每个 sheet、发布版、时间、粒度、过滤条件、控制量、原生字段→标准字段和值映射。逐项说明两张表缺哪些共同维度。遇到歧义先列问题，不猜、不覆写。按已确认映射在本地生成平铺表和行号桥表，保存转换脚本或 Power Query 步骤。执行导入，交付 mapping、四本 Excel、对账差异、未知/回退台数与一条完整追溯示例。无执行权限时只给可复跑操作并明确未运行。只用已核数字写结论，估算标明假设。

## 9. 按 BU 看 Lenovo

旧映射在 fact.columns 补上 `"company": "Company"`，将 vendor 指向 Vendor、product_brand 指向 Product Brand。Company 若只是透视筛选器，应展开为列；仅在确认整份导出限定同一公司后才可补常量，并保留筛选证据。Gaming 表无需加 Company。保留全市场行。打开 Ownership 核对 Review，再在 Analysis 透视 units、lenovo_group_units、bu_units。[品牌归属和分母](metrics.md#lenovo-集团与-bu-归属2026-12-09)。老数据缺 Company 仍可计算 TAM，但归属未核实。
