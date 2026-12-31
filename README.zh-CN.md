<div align="center">

<img src="assets/readme-hero.svg" alt="StarUML MDJ Export — 将 StarUML .mdj 项目转换为精简 AI 上下文、JSON 和 Mermaid 的 Agent 技能" width="100%" />

# StarUML MDJ Export

**将 StarUML `.mdj` 项目转换为高 token 效率的 AI 上下文、结构化 JSON 和 Mermaid 图表的 Agent 技能。**

[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-3776AB?logo=python&logoColor=white)](skills/staruml-mdj-export/scripts/mdj_export.py)
[![Dependencies: None](https://img.shields.io/badge/dependencies-stdlib%20only-2ea44f)](skills/staruml-mdj-export/scripts/mdj_export.py)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![Token Reduction: 97.1%](https://img.shields.io/badge/token%20reduction-97.1%25-00b894)](#基准测试与验证)

[English](README.md) · [한국어](README.ko.md) · [日本語](README.ja.md) · **简体中文**

[安装](#安装) · [工作原理](#工作原理) · [快速开始](#快速开始) · [输出格式](#输出格式) · [基准测试](#基准测试与验证) · [已知限制](#已知限制)

</div>

---

## 为什么选择 StarUML MDJ Export？

StarUML 原始 `.mdj` 文件是充满布局坐标、视图层级和重复引用的冗长 JSON。直接交给 LLM 会浪费上下文窗口，也难以追踪跨图关系。

这个 **Agent 技能** 会在后台自动运行内置的零依赖转换器，生成精简的语义投影：

- **Token 减少 97.1%** — 在 28 张图的官方 StarUML UML 示例上，从 398,988 降至 **11,477** tokens（`o200k_base`）。
- **跨图去重** — 共享元素仅定义一次并标注所属图编号（如 `[1,2]`）；无视图元素保留在 `[off]` 下。
- **无需手动运行 CLI** — 安装技能后直接用自然语言向 Agent 提问，内置的 Python 3.9+ 标准库脚本会自动完成转换。
- **标准 `skills/` 结构** — 兼容 Claude Code Marketplace、`npx skills`、Codex 和 Antigravity。

## 安装

### Claude Code

```text
/plugin marketplace add neuroner0425/staruml-mdj-export
/plugin install staruml-mdj-export@staruml-mdj-export
```

### OpenAI Codex

```bash
codex plugin marketplace add neuroner0425/staruml-mdj-export
codex plugin add staruml-mdj-export@staruml-mdj-export
```

### Antigravity

```bash
npx skills add https://github.com/neuroner0425/staruml-mdj-export -a antigravity
```

### Cursor

打开 **Settings → Rules → Add Rule → Remote Rule (GitHub)** 并输入：

```text
neuroner0425/staruml-mdj-export
```

### 通用 CLI

```bash
npx skills add https://github.com/neuroner0425/staruml-mdj-export
# 或
gh skill install neuroner0425/staruml-mdj-export
```

<details>
<summary>本地软链接脚本 (<code>install.sh</code> / <code>update.sh</code>)</summary>

```bash
git clone https://github.com/neuroner0425/staruml-mdj-export.git
cd staruml-mdj-export
bash install.sh all          # 或: codex, claude, antigravity
bash install.sh --check all  # 检查软链接状态
bash update.sh               # 拉取更新并检查链接
```

</details>

安装路径、旧链接迁移、卸载和排查指南请见 **[INSTALL.md](INSTALL.md)**。

## 工作原理

![StarUML MDJ Export 流水线: design.mdj → normalize() → compact() / render() → model.ai.txt, model.compact.json, model.assets.json, model.json, model.ai.md, diagrams/*.md](assets/pipeline.svg)

## 快速开始

安装技能后，直接向 Agent 提出需求即可：

```text
使用 staruml-mdj-export 技能将 examples/banking.mdj 转换为精简文本，
并总结共享类和每张图的元素归属。
```

*（在 Codex 中也可以使用 `$staruml-mdj-export` 触发。）*

<details open>
<summary><strong>Before / After</strong> — <code>examples/banking.mdj</code> (95 行) → <code>model.ai.txt</code> (11 行)</summary>

**Before**（原始 `.mdj` 节选 — 视图与模型对象通过 `$ref` ID 层层嵌套）：

```json
{
  "_type": "UMLClassDiagram",
  "_id": "overview",
  "name": "Overview",
  "ownedViews": [
    { "_type": "UMLClassView", "_id": "overview-account", "model": { "$ref": "account" } },
    { "_type": "UMLClassView", "_id": "overview-customer", "model": { "$ref": "customer" } }
  ]
}
```

**After**（由技能生成的 `output/model.ai.txt`）：

```text
UML summary | off = outside diagrams | -- association ends, -> directed
Banking example
1 Class diagram Overview
2 Class diagram Account detail
[off]
Model Banking
[1,2]
Class Account
 attributes -number:String
[1]
Class Customer
```

`Account` 只在 `[1,2]` 下出现一次而不会重复定义，没有视图的 `Banking` 模型元素则保留在 `[off]` 下。

</details>

### 实用提示词示例

```text
# 设计评审
使用 staruml-mdj-export 转换 design.mdj，并评审类职责、耦合度和缺失的关系。

# 跨图一致性检查
用 staruml-mdj-export 分析 system.mdj，检查 [off] 下的未展示元素，
以及时序消息是否与类操作一致。

# Mermaid 文档化
使用 staruml-mdj-export 将 architecture.mdj 的所有图表导出为 Mermaid，
并总结各图内容与转换注意事项。
```

### 精简记法说明

| 记法 | 含义 |
| :--- | :--- |
| `[1,2]` | 元素同时出现在第 `1` 和第 `2` 张图中 |
| `[off]` | 模型元素没有直接关联的图视图 |
| `--` | 连接 `end1` 和 `end2` 的关联关系 |
| `->` | 有向关系（`source` → `target`） |
| `in Owner:` | 属于同一父级所有者的连续行通过缩进分组 |
| `+` `-` `#` `~` | 可见性：`public`、`private`、`protected`、`package` |
| `B>C` | 生命线 `B` 发往 `C` 的时序消息（按存储的视图顺序） |

完整记法与数据结构见 [skills/staruml-mdj-export/references/output-formats.md](skills/staruml-mdj-export/references/output-formats.md)。

## 输出格式

只需告诉 Agent 你的目标，技能会自动选择合适的导出模式：

| 使用场景 | 对 Agent 的请求示例 | 技能模式 | 生成文件 |
| :--- | :--- | :--- | :--- |
| 单一 AI 评审输入 | *“精简文本”* / *“用于评审”* | `text` | `model.ai.txt` |
| 程序可读取的摘要 | *“精简 JSON”* | `json` | `model.compact.json` |
| 完整文档 + 规范化模型 | *“全量导出”* / *“Mermaid 图表”* | `all` *（默认）* | `model.ai.txt`, `model.compact.json`, `model.json`, `model.ai.md`, `diagrams/*.md` |

> [!NOTE]
> 被引用的内嵌图片与非空构造型图标会提取到 `model.assets.json`，精简输出中仅保留 `asset=model.assets.json#A1` 引用。

### Mermaid 支持范围

所有图表都会生成基于 `flowchart TD` 的 **Diagram overview**；以下类型还提供专用 Mermaid 语法：

| 图表类型 | 专用 Mermaid | 通用 `flowchart TD` 概览 |
| :--- | :---: | :---: |
| 类图 (`UMLClassDiagram`) | 支持 (`classDiagram`) | 支持 |
| 时序图 (`UMLSequenceDiagram`) | 支持 (`sequenceDiagram`) | 支持 |
| 状态图 (`UMLStatechartDiagram`) | 支持 (`stateDiagram-v2`) | 支持 |
| 其他 UML / SysML / ERD / BPMN / 流程图 / 思维导图等 | — | 支持 |

## 基准测试与验证

使用 `o200k_base` 对官方 StarUML v8 UML 示例（单文件 **28 张图**、**754 个顶层视图**）进行测量：

| 格式 | Token 数 (`o200k_base`) | 相比规范化 JSON 的压缩率 |
| :--- | ---: | ---: |
| 规范化 JSON (`model.json`) | 398,988 | — |
| 精简 JSON (`model.compact.json`) | 16,184 | 95.9% |
| **精简 TXT (`model.ai.txt`)** | **11,477** | **97.1%** |

已验证 StarUML `getDiagramIds()` 提供的全部 **29 种**图表转换；从测试夹具生成的 52 个 Mermaid 代码块已通过 Mermaid 12.3.0 和 Chrome 的 SVG 渲染验证。完整报告见 [skills/staruml-mdj-export/references/official-uml-comparison.md](skills/staruml-mdj-export/references/official-uml-comparison.md)。

## 仓库结构

```text
staruml-mdj-export/
├── .claude-plugin/                  # Claude Code 插件与市场清单
├── .codex-plugin/                   # Codex 插件清单
├── plugin.json                      # 根目录插件清单
├── skills/
│   └── staruml-mdj-export/          # 技能本体 (SSOT)
│       ├── SKILL.md                 # Agent 指示文档
│       ├── agents/openai.yaml       # Codex 技能元数据
│       ├── scripts/                 # 内置转换器与 Mermaid 验证器
│       └── references/              # 输出规范、验证与基准文档
├── examples/banking.mdj             # 最小多图示例
├── tests/                           # 单元测试与 StarUML 夹具
├── install.sh / update.sh           # 软链接安装与更新脚本
├── mdj_to_markdown.py               # 旧版 CLI 兼容入口
└── INSTALL.md / CONTRIBUTING.md
```

## 已知限制

- **有意设计的有损摘要：** `model.ai.txt` 与 `model.compact.json` 省略了原始 ID、一般布局坐标、说明文档及部分领域属性。完整属性与 ID 请查看 `model.json`，画面布局请保留原始 `.mdj`。
- **时序消息顺序：** 消息按存储的图视图顺序排列，可能与画面从上到下的时间顺序不同。
- **时序坐标含义：** 定时图中的 `x=` 是横向绘图坐标而非时间单位，实际时间应读取显式刻度（`Tick`）及约束值。
- **Mermaid 概览近似：** 通用 `flowchart TD` 概览将连线渲染为通用有向箭头，不完整保留 UML 多重性、构造型或嵌套语义。

## 开发

<details>
<summary>直接运行单元测试与内置脚本（贡献者 / CI）</summary>

```bash
# 运行单元测试
python3 -m unittest discover -s tests -v

# 直接调用内置转换器（日常由技能内部自动调用）
python3 skills/staruml-mdj-export/scripts/mdj_export.py examples/banking.mdj -o output --mode all
```

*（根目录兼容入口 `python3 mdj_to_markdown.py ...` 仍可继续使用。）*

</details>

CI 通过 [`.github/workflows/tests.yml`](.github/workflows/tests.yml) 在 Python `3.9` 和 `3.13` 上运行。可选的 Mermaid SVG 渲染验证请参阅 [skills/staruml-mdj-export/references/validation.md](skills/staruml-mdj-export/references/validation.md)。

## 相关文档

- [INSTALL.md](INSTALL.md) — 详细安装、状态检查、更新与故障排查（英文）
- [skills/staruml-mdj-export/SKILL.md](skills/staruml-mdj-export/SKILL.md) — Agent 技能执行说明
- [skills/staruml-mdj-export/references/output-formats.md](skills/staruml-mdj-export/references/output-formats.md) — 精简记法、JSON Schema 与 Mermaid 覆盖范围
- [skills/staruml-mdj-export/references/official-uml-comparison.md](skills/staruml-mdj-export/references/official-uml-comparison.md) — 官方 StarUML v8 UML 示例对照与 token 测量
- [skills/staruml-mdj-export/references/validation.md](skills/staruml-mdj-export/references/validation.md) — Mermaid SVG 渲染验证复现步骤
- [CONTRIBUTING.md](CONTRIBUTING.md) — 贡献指南

## 许可证

基于 [MIT License](LICENSE) 开源。
