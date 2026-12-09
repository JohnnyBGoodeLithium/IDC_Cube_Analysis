# TDT Analytics Playbook / 0.1.0

一套可放入私有 Git 仓库、也能交给任何模型阅读的规则和最小可运行参考项目。分析单位是**事实表**；审计用 Excel 是交付视图。保存规则、映射、代码和合成示例；供应商原始文件和内部实际输出保存在获准访问的位置。

## 从哪里开始

- [分析口径](docs/metrics.md)：4Q、8Q、PB、份额、Delta、Gaming、XC。
- [数据源与并表](docs/sources.md)：IDC / Form Factor / Gaming / NCA、GfK/NPD、内部出货；如何核算并表。
- [操作与移交](docs/runbook.md)：Excel、发布门槛及 Microsoft 365 / 其他模型接入。
- [Agent 操作](AGENTS.md)；[四个独立操作包](skills/)；[PPT Design Tokens](config/design.tokens.json)。

## 运行

```bash
python -m pip install -r requirements.txt
python src/demo.py
python -m unittest discover -s src -p 'test_*.py'
python src/internal.py "/approved/path/internal_export.xlsx" "/approved/output/internal_audit.xlsx"
python src/pipeline.py /approved/path/fact.csv /approved/path/gaming.csv /approved/output
```

demo 只生成合成数据：总底表、Consumer / SMB / REL 三本明细 Excel、以及可编辑英文 PPT 模板。internal 命令针对本次可验证的内部 Export 表结构；使用其他版本先做映射。pipeline 接受规范化 IDC CSV；正版原表导出和透视缓存解析需要源版本映射后再接入。

## 完成度

- 可运行：主表去重、Gaming 配对/保守回退/未分类、单位守恒、分段 Workbook、已见内部 Export 解析与对账、设计示例。
- 待核准：每个 IDC/GfK 工作簿的实际 sheet 和行级导出方式；Country→Europe/META 地区映射版本；外部汇总文件夹清单和权限。GfK 操作包有审计规范，未假装已有可直接跑的原表适配器。
- 当前为仓库项目样板。可将 Markdown 配给支持文件上下文的 Agent；Microsoft 365 / 其他模型是否支持自动运行脚本，取决于部署环境。
