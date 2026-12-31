<div align="center">

<img src="assets/readme-hero.svg" alt="StarUML MDJ Export — StarUML .mdj プロジェクトを軽量 AI コンテキスト、JSON、Mermaid に変換するエージェントスキル" width="100%" />

# StarUML MDJ Export

**StarUML `.mdj` プロジェクトをトークン効率の高い AI コンテキスト、構造化 JSON、Mermaid 図に変換するエージェントスキルです。**

[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-3776AB?logo=python&logoColor=white)](skills/staruml-mdj-export/scripts/mdj_export.py)
[![Dependencies: None](https://img.shields.io/badge/dependencies-stdlib%20only-2ea44f)](skills/staruml-mdj-export/scripts/mdj_export.py)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![Token Reduction: 97.1%](https://img.shields.io/badge/token%20reduction-97.1%25-00b894)](#ベンチマークと検証)

[English](README.md) · [한국어](README.ko.md) · **日本語** · [简体中文](README.zh-CN.md)

[インストール](#インストール) · [仕組み](#仕組み) · [クイックスタート](#クイックスタート) · [出力形式](#出力形式) · [ベンチマーク](#ベンチマークと検証) · [既知の制限](#既知の制限)

</div>

---

## StarUML MDJ Export とは

StarUML の `.mdj` ファイルは、レイアウト座標やビュー階層、重複参照を含む冗長な JSON です。そのまま LLM に渡すとコンテキストウィンドウを消費し、複数図にまたがる関係が追いにくくなります。

この **エージェントスキル** は同梱の依存ゼロ変換器を内部で実行し、意味情報に絞った軽量な表現を生成します。

- **トークン 97.1% 削減** — 公式 StarUML UML サンプル（28 図）で 398,988 → **11,477** トークン（`o200k_base`）。
- **図をまたいだ重複排除** — 共有要素は 1 度だけ定義し所属図番号（例: `[1,2]`）を付与、ビューを持たない要素は `[off]` に保持します。
- **手動 CLI 操作不要** — スキルを導入して自然言語で依頼するだけで、同梱の Python 3.9+ 標準ライブラリスクリプトが自動実行されます。
- **標準 `skills/` 構成** — Claude Code Marketplace、`npx skills`、Codex、Antigravity に対応しています。

## インストール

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

**Settings → Rules → Add Rule → Remote Rule (GitHub)** で以下を入力してください。

```text
neuroner0425/staruml-mdj-export
```

### 汎用 CLI

```bash
npx skills add https://github.com/neuroner0425/staruml-mdj-export
# または
gh skill install neuroner0425/staruml-mdj-export
```

<details>
<summary>ローカルシンボリックリンクスクリプト (<code>install.sh</code> / <code>update.sh</code>)</summary>

```bash
git clone https://github.com/neuroner0425/staruml-mdj-export.git
cd staruml-mdj-export
bash install.sh all          # または: codex, claude, antigravity
bash install.sh --check all  # リンク状態を確認
bash update.sh               # 更新とリンク確認
```

</details>

配置先、旧リンク移行、アンインストール、トラブルシューティングは **[INSTALL.md](INSTALL.md)** を参照してください。

## 仕組み

![StarUML MDJ Export パイプライン: design.mdj → normalize() → compact() / render() → model.ai.txt, model.compact.json, model.assets.json, model.json, model.ai.md, diagrams/*.md](assets/pipeline.svg)

## クイックスタート

スキルを導入したら、エージェントにそのまま依頼してください。

```text
staruml-mdj-export スキルで examples/banking.mdj を軽量テキストに変換し、
共有クラスと図ごとの所属をまとめて。
```

*（Codex では `$staruml-mdj-export` でも呼び出せます。）*

<details open>
<summary><strong>Before / After</strong> — <code>examples/banking.mdj</code> (95 行) → <code>model.ai.txt</code> (11 行)</summary>

**Before**（元 `.mdj` 抜粋 — ビューとモデルが `$ref` ID で入れ子になっている）:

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

**After**（スキルが生成した `output/model.ai.txt`）:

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

`Account` は重複せず `[1,2]` の下に 1 回だけ記録され、ビューを持たない `Banking` は `[off]` に保持されます。

</details>

### プロンプト例

```text
# 設計レビュー
staruml-mdj-export で design.mdj を変換し、クラスの責務・結合度・不足している関連をレビューして。

# 図間の整合性チェック
system.mdj を staruml-mdj-export で解析して、[off] に残る要素や
シーケンスメッセージとクラス操作の不一致を確認して。

# Mermaid ドキュメント化
architecture.mdj の全図を staruml-mdj-export で Mermaid として出力し、
変換時の注意点とあわせてまとめて。
```

### 軽量記法の見方

| 記法 | 意味 |
| :--- | :--- |
| `[1,2]` | 図 `1` と図 `2` の両方に表示される要素 |
| `[off]` | 直接参照する図ビューを持たないモデル要素 |
| `--` | `end1` と `end2` を結ぶ関連 |
| `->` | 有向関係（`source` → `target`） |
| `in Owner:` | 同じ親要素を持つ連続行をインデントで集約 |
| `+` `-` `#` `~` | 可視性: `public`, `private`, `protected`, `package` |
| `B>C` | ライフライン `B` から `C` へのメッセージ（保存されたビュー順） |

詳細な記法とスキーマは [skills/staruml-mdj-export/references/output-formats.md](skills/staruml-mdj-export/references/output-formats.md) を参照してください。

## 出力形式

目的に合わせてエージェントに伝えると、スキルが適切なモードを自動で選択します。

| 用途 | エージェントへの依頼例 | スキルモード | 生成ファイル |
| :--- | :--- | :--- | :--- |
| AI レビュー用の単一入力 | *「軽量テキストで」* / *「レビュー用に」* | `text` | `model.ai.txt` |
| プログラム向けの軽量データ | *「軽量 JSON で」* | `json` | `model.compact.json` |
| 図別ドキュメント + 正規化モデル | *「全出力で」* / *「Mermaid で」* | `all` *(既定)* | `model.ai.txt`, `model.compact.json`, `model.json`, `model.ai.md`, `diagrams/*.md` |

> [!NOTE]
> 参照済みの埋め込み画像や空でないステレオタイプアイコンは `model.assets.json` に分離され、軽量出力には `asset=model.assets.json#A1` の参照のみ残ります。

### Mermaid 対応範囲

すべての図に `flowchart TD` ベースの **Diagram overview** を生成し、次の図種では専用 Mermaid も出力します。

| 図の種類 | 専用 Mermaid | 共通 `flowchart TD` 概要 |
| :--- | :---: | :---: |
| クラス図 (`UMLClassDiagram`) | 対応 (`classDiagram`) | 対応 |
| シーケンス図 (`UMLSequenceDiagram`) | 対応 (`sequenceDiagram`) | 対応 |
| ステートチャート図 (`UMLStatechartDiagram`) | 対応 (`stateDiagram-v2`) | 対応 |
| その他の UML / SysML / ERD / BPMN / フローチャート / マインドマップ等 | — | 対応 |

## ベンチマークと検証

公式 StarUML v8 UML サンプル（**28 図**、**トップレベルビュー 754 個**）を `o200k_base` で計測した結果です。

| 形式 | トークン数 (`o200k_base`) | 正規化 JSON 比の削減率 |
| :--- | ---: | ---: |
| 正規化 JSON (`model.json`) | 398,988 | — |
| 軽量 JSON (`model.compact.json`) | 16,184 | 95.9% |
| **軽量 TXT (`model.ai.txt`)** | **11,477** | **97.1%** |

StarUML の `getDiagramIds()` が返す **29 種類** すべての図で変換を確認し、フィクスチャから生成された 52 個の Mermaid ブロックを Mermaid 12.3.0 と Chrome で SVG レンダリング検証しています。詳細は [skills/staruml-mdj-export/references/official-uml-comparison.md](skills/staruml-mdj-export/references/official-uml-comparison.md) を参照してください。

## リポジトリ構成

```text
staruml-mdj-export/
├── .claude-plugin/                  # Claude Code プラグイン & マーケットプレイス設定
├── .codex-plugin/                   # Codex プラグインマニフェスト
├── plugin.json                      # ルートプラグインマニフェスト
├── skills/
│   └── staruml-mdj-export/          # スキル本体 (SSOT)
│       ├── SKILL.md                 # エージェント向け指示書
│       ├── agents/openai.yaml       # Codex スキルメタデータ
│       ├── scripts/                 # 同梱変換器 & Mermaid 検証スクリプト
│       └── references/              # 出力仕様・検証・ベンチマーク
├── examples/banking.mdj             # 最小の複数図サンプル
├── tests/                           # ユニットテスト & StarUML フィクスチャ
├── install.sh / update.sh           # シンボリックリンク導入 & 更新スクリプト
├── mdj_to_markdown.py               # レガシー CLI 互換ラッパー
└── INSTALL.md / CONTRIBUTING.md
```

## 既知の制限

- **意図的な非可逆要約:** `model.ai.txt` と `model.compact.json` は元の ID、一般レイアウト座標、説明文、一部のドメイン属性を省略します。詳細属性や ID は `model.json`、画面配置は元の `.mdj` を参照してください。
- **シーケンスメッセージ順序:** メッセージは視覚的な時間順ではなく、保存された図ビューの順序で並びます。
- **タイミング図の座標:** `x=` は時間単位ではなく図上の横座標です。実時間は明示された目盛り（`Tick`）や制約値から読み取る必要があります。
- **Mermaid 概要の近似:** 共通 `flowchart TD` 概要は接続を汎用的な有向矢印として描くため、UML の多重度・ステレオタイプ・包含関係は完全には再現しません。

## 開発

<details>
<summary>ユニットテストおよび同梱スクリプトの直接実行（開発者 / CI 向け）</summary>

```bash
# ユニットテスト
python3 -m unittest discover -s tests -v

# 同梱変換器の直接実行（通常はスキルが内部で呼び出します）
python3 skills/staruml-mdj-export/scripts/mdj_export.py examples/banking.mdj -o output --mode all
```

*（ルートの互換ラッパー `python3 mdj_to_markdown.py ...` も利用できます。）*

</details>

CI は [`.github/workflows/tests.yml`](.github/workflows/tests.yml) で Python `3.9` と `3.13` を対象に実行されます。任意の Mermaid SVG 検証手順は [skills/staruml-mdj-export/references/validation.md](skills/staruml-mdj-export/references/validation.md) を参照してください。

## ドキュメント

- [INSTALL.md](INSTALL.md) — 詳細なインストール・確認・更新・トラブルシューティング（英語）
- [skills/staruml-mdj-export/SKILL.md](skills/staruml-mdj-export/SKILL.md) — エージェントスキルの実行手順
- [skills/staruml-mdj-export/references/output-formats.md](skills/staruml-mdj-export/references/output-formats.md) — 記法・JSON スキーマ・Mermaid 対応範囲
- [skills/staruml-mdj-export/references/official-uml-comparison.md](skills/staruml-mdj-export/references/official-uml-comparison.md) — 公式 StarUML v8 UML サンプルとの照合とトークン計測
- [skills/staruml-mdj-export/references/validation.md](skills/staruml-mdj-export/references/validation.md) — Mermaid SVG 検証の再現手順
- [CONTRIBUTING.md](CONTRIBUTING.md) — コントリビュートガイド

## ライセンス

[MIT License](LICENSE) の下で公開されています。
