# 操作手册

1. 建 run_id，写源版本、文件 SHA256、截点、范围、输出目录，不覆盖已有版本。确认原始 Excel 是叶子表、透视展开还是缓存；禁止从截图重构真实数据作为发布主表。
2. 从各来源按自己的粒度导出；人工批准字段映射。财季和自然季并存，跨来源对齐必须有批准的 Calendar bridge；滚动和同比写成两个指标。
3. 运行 source adapter / pipeline。查未映射机型、未配平 Gaming、地区子组回卷、PB 边界。未知数保留。用总计行做独立校验，避免把它再加到 leaf。
4. 发布 Excel：Manifest → Fact rows → Coefficients → Checks → Exceptions → Metrics；Consumer/SMB/REL 从同一底表筛出，视图可重建。原始供应商文件另留只读快照，无须每个输出复制一份。
5. 发布 PPT：先在 Metrics 冻结要展示的数；把 workbook 文件、sheet、metric_id 放脚注/讲稿。品牌色含义用图例明确，Stack 与 Forecast 分开，正文标 estimated / N/A。复核图表刻度、4Q 窗口、可编辑性、舍入前守恒。
6. Git：建议私有仓库，保护主分支；每次改口径带数值对账与 release notes。无原表的代码/模板可供异模型使用，含商业数据的私有产物按公司权限分发。
7. Microsoft 365 / 豆包：给 AGENTS.md、对应 SKILL.md、metrics.json、Excel 审计表、PPT 示例。Copilot 可先用 Power Query 执行相同契约，ChatGPT/其他模型可调 CLI 或读取已生成的 Metrics；模型不会自动获得数据权限，也不应凭聊天去复算未提供的底表。

## 共享目录建议

SharePoint / OneDrive 中按权限放三层：raw（只有进口者可写）、runs/<run_id>（Excel 结果及对账）、approved（仅审结的 PPT 和 Excel）。Git 保存代码和口径；每次结果记 Git revision 与源哈希。同一项目交给另一个模型时，只给它执行需要的数据与范围，不开放整棵资料树。若供应商许可不允许数据外传，只提供合成示例和操作文档。
