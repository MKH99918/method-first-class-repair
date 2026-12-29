# RepairScope 使用说明

**中文名称：类级代码迭代生成中的修复范围、Token 消耗与测试结果分析**

对应论文 *Where do the tokens go? An empirical study of repair scope in iterative LLM class-level code generation*。RepairScope 是论文复现代码包名称，不代表新增算法。论文已有 GitHub 地址保持不变。

## 直接查看

- `experiments/` 保存原始实验逻辑、提示词、配置和归档数据。受控策略入口为 run_controlled_tdd.py，独立评分入口为 score_controlled_tdd.py。Cascade 与受控策略共用部分 cascaded_engine.py 中的方法，但预算和停止规则不同。
- `analysis/` 保存统计复核、制表和绘图脚本。generate_framework_svg.py 对应论文图 1，figures.py 对应图 2–6。
- `figures/SVG/` 为可编辑图片，`figures/PDF/` 为论文使用的矢量图。直接修改 SVG 后，需重新导出同名 PDF。
- `tables/` 按论文表 1–7 命名。另有两种策略结果不一致的逐类记录和 RQ2 的净节省分解。原始 experiments/reports/table*.csv 沿用历史编号，请勿用其文件名对应新论文表号。
- README.md 为可供审稿人阅读的英文说明，EXPERIMENTS.md 记录输入、配置和原实验命令，CITATION.cff 提供软件引用信息。

## 离线复核

在本目录打开终端，建议使用 Python 3.13。安装依赖后运行下列命令。

    python -m pip install -r requirements.txt
    python replicate.py integrity
    python replicate.py all

只核对统计用 `python replicate.py verify`，只制表用 `python replicate.py tables`，只重绘用 `python replicate.py figures`。重建内容写入 output/，不会覆盖归档图表。图 1 的 PDF 导出需要 Chrome 或 Chromium，找不到时可设置 CHROME_PATH 指向浏览器可执行文件。SVG 不依赖浏览器。

## 复核边界

没有调用模型、补跑推理或执行基准内的生成代码。统计核验从已有逐类 CSV 开始。未包含嵌有第三方测试的私有 JSON，所以不能用此包单独重算原始代码哈希或复原每一次模型响应。无需为论文现有表格补做实验。原实验服务、第三方基准和模型快照仅在重新推理时需要。

代码遵循 MIT 许可证（见 [LICENSE](LICENSE)），软件引用信息见 [CITATION.cff](CITATION.cff)，英文完整说明与实验协议细节见 [README.md](README.md) 与 [EXPERIMENTS.md](EXPERIMENTS.md)。
