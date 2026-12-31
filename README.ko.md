<div align="center">

<img src="assets/readme-hero.svg" alt="StarUML MDJ Export — StarUML .mdj 프로젝트를 경량 AI 컨텍스트, JSON, Mermaid로 변환하는 에이전트 스킬" width="100%" />

# StarUML MDJ Export

**StarUML `.mdj` 프로젝트를 토큰 효율적인 AI 컨텍스트, 구조화 JSON, Mermaid 다이어그램으로 변환하는 에이전트 스킬입니다.**

[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-3776AB?logo=python&logoColor=white)](skills/staruml-mdj-export/scripts/mdj_export.py)
[![Dependencies: None](https://img.shields.io/badge/dependencies-stdlib%20only-2ea44f)](skills/staruml-mdj-export/scripts/mdj_export.py)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![Token Reduction: 97.1%](https://img.shields.io/badge/token%20reduction-97.1%25-00b894)](#벤치마크-및-검증)

[English](README.md) · **한국어** · [日本語](README.ja.md) · [简体中文](README.zh-CN.md)

[설치](#설치) · [동작 원리](#동작-원리) · [바로 실행](#바로-실행) · [출력 형식](#출력-형식) · [벤치마크](#벤치마크-및-검증) · [알려진 제약](#알려진-제약)

</div>

---

## 왜 StarUML MDJ Export인가?

StarUML `.mdj` 원본은 배치 좌표, 뷰 계층, 중복 참조가 가득한 장황한 JSON입니다. LLM에 그대로 전달하면 컨텍스트 창을 낭비하고 다이어그램 간 공유 구조를 파악하기 어렵습니다.

이 **에이전트 스킬**은 내장된 무의존성 변환기를 대신 실행해 핵심 의미만 깔끔하게 투영합니다.

- **토큰 97.1% 절감** — 공식 StarUML UML 예제(28개 다이어그램) 기준 398,988 → **11,477** 토큰 (`o200k_base`).
- **다이어그램 간 중복 제거** — 공유 요소는 한 번만 정의하고 소속 번호(예: `[1,2]`)를 붙이며, 뷰가 없는 요소는 `[off]`에 보존합니다.
- **CLI 수동 실행 불필요** — 스킬만 설치하고 에이전트에게 자연어로 요청하면, 내장 Python 3.9+ 표준 라이브러리 스크립트가 자동으로 변환합니다.
- **표준 `skills/` 구조** — Claude Code 마켓플레이스, `npx skills`, Codex, Antigravity와 호환됩니다.

## 설치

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

**Settings → Rules → Add Rule → Remote Rule (GitHub)**에서 아래 주소를 입력하세요.

```text
neuroner0425/staruml-mdj-export
```

### 범용 CLI

```bash
npx skills add https://github.com/neuroner0425/staruml-mdj-export
# 또는
gh skill install neuroner0425/staruml-mdj-export
```

<details>
<summary>로컬 심볼릭 링크 스크립트 (<code>install.sh</code> / <code>update.sh</code>)</summary>

```bash
git clone https://github.com/neuroner0425/staruml-mdj-export.git
cd staruml-mdj-export
bash install.sh all          # 또는: codex, claude, antigravity
bash install.sh --check all  # 링크 상태 확인
bash update.sh               # 업데이트 및 링크 확인
```

</details>

설치 경로, 구버전 링크 정리, 제거, 문제 해결은 **[INSTALL.md](INSTALL.md)**를 참고하세요.

## 동작 원리

![StarUML MDJ Export 파이프라인: design.mdj → normalize() → compact() / render() → model.ai.txt, model.compact.json, model.assets.json, model.json, model.ai.md, diagrams/*.md](assets/pipeline.svg)

## 바로 실행

스킬을 설치한 뒤 에이전트에게 그대로 요청하세요.

```text
staruml-mdj-export 스킬로 examples/banking.mdj를 경량 텍스트로 변환하고,
공유 클래스와 다이어그램별 소속을 요약해줘.
```

*(Codex에서는 `$staruml-mdj-export`로도 바로 호출할 수 있습니다.)*

<details open>
<summary><strong>Before / After</strong> — <code>examples/banking.mdj</code> (95줄) → <code>model.ai.txt</code> (11줄)</summary>

**Before** (원본 `.mdj` 발췌 — 뷰와 모델 객체가 `$ref` ID와 함께 중첩):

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

**After** (스킬이 생성한 `output/model.ai.txt`):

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

`Account`는 다이어그램마다 반복되지 않고 `[1,2]` 아래 한 번만 기록되며, 뷰가 없는 `Banking` 모델 요소는 `[off]`로 유지됩니다.

</details>

### 이런 식으로 요청해 보세요

```text
# 설계 리뷰
staruml-mdj-export로 design.mdj를 변환해서 클래스 책임, 결합도, 누락된 관계를 검토해줘.

# 다이어그램 간 불일치 점검
system.mdj를 staruml-mdj-export로 분석해줘. [off]에 남은 요소와
시퀀스 메시지가 클래스 연산과 일치하는지 확인해줘.

# Mermaid 문서화
architecture.mdj의 모든 다이어그램을 staruml-mdj-export로 Mermaid 문서화하고
변환 주의 사항까지 요약해줘.
```

### 경량 표기법 읽는 법

| 표기 | 의미 |
| :--- | :--- |
| `[1,2]` | `1`번과 `2`번 다이어그램에 공통으로 표시되는 요소 |
| `[off]` | 직접 참조하는 다이어그램 뷰가 없는 모델 요소 |
| `--` | `end1`과 `end2`를 연결하는 연관 관계 |
| `->` | 방향성 있는 관계 (`source` → `target`) |
| `in Owner:` | 같은 소유자에 속한 연속 행을 들여쓰기로 묶음 |
| `+` `-` `#` `~` | 가시성: `public`, `private`, `protected`, `package` |
| `B>C` | 라이프라인 `B`에서 `C`로 보내는 시퀀스 메시지 (저장된 뷰 순서) |

전체 표기법과 스키마는 [skills/staruml-mdj-export/references/output-formats.md](skills/staruml-mdj-export/references/output-formats.md)에서 확인할 수 있습니다.

## 출력 형식

에이전트에게 원하는 목적을 말하면 스킬이 적절한 모드를 자동으로 선택합니다.

| 목적 | 에이전트 요청 예시 | 스킬 모드 | 생성 파일 |
| :--- | :--- | :--- | :--- |
| 설계 검토용 단일 AI 입력 | *"경량 텍스트로"* / *"설계 리뷰용으로"* | `text` | `model.ai.txt` |
| 프로그램에서 읽는 요약 데이터 | *"경량 JSON으로"* | `json` | `model.compact.json` |
| 다이어그램 문서 + 정규화 모델 | *"전체 변환"* / *"Mermaid 문서화"* | `all` *(기본값)* | `model.ai.txt`, `model.compact.json`, `model.json`, `model.ai.md`, `diagrams/*.md` |

> [!NOTE]
> 참조된 내장 이미지나 비어 있지 않은 스테레오타입 아이콘은 `model.assets.json`으로 분리 저장되며, 경량 본문에는 `asset=model.assets.json#A1` 참조만 남습니다.

### Mermaid 지원 범위

모든 다이어그램에 `flowchart TD` 기반 **Diagram overview**를 생성하며, 아래 유형에는 전용 Mermaid 표현도 제공합니다.

| 다이어그램 유형 | 전용 Mermaid | 공통 `flowchart TD` 개요 |
| :--- | :---: | :---: |
| 클래스 (`UMLClassDiagram`) | 지원 (`classDiagram`) | 지원 |
| 시퀀스 (`UMLSequenceDiagram`) | 지원 (`sequenceDiagram`) | 지원 |
| 상태도 (`UMLStatechartDiagram`) | 지원 (`stateDiagram-v2`) | 지원 |
| 기타 UML / SysML / ERD / BPMN / 플로차트 / 마인드맵 등 | — | 지원 |

## 벤치마크 및 검증

공식 StarUML v8 UML 예제(**다이어그램 28개**, **최상위 뷰 754개**)가 담긴 `.mdj` 파일 하나를 `o200k_base`로 측정한 결과입니다.

| 형식 | 토큰 수 (`o200k_base`) | 정규화 JSON 대비 절감률 |
| :--- | ---: | ---: |
| 정규화 JSON (`model.json`) | 398,988 | — |
| 경량 JSON (`model.compact.json`) | 16,184 | 95.9% |
| **경량 TXT (`model.ai.txt`)** | **11,477** | **97.1%** |

StarUML의 `getDiagramIds()`가 제공하는 **29종** 다이어그램 변환을 확인했고, 픽스처에서 생성된 Mermaid 코드 52개를 Mermaid 12.3.0과 Chrome으로 SVG 렌더링 검증했습니다. 상세 결과는 [skills/staruml-mdj-export/references/official-uml-comparison.md](skills/staruml-mdj-export/references/official-uml-comparison.md)를 참고하세요.

## 저장소 구조

```text
staruml-mdj-export/
├── .claude-plugin/                  # Claude Code 플러그인 & 마켓플레이스 매니페스트
├── .codex-plugin/                   # Codex 플러그인 매니페스트
├── plugin.json                      # 루트 플러그인 매니페스트
├── skills/
│   └── staruml-mdj-export/          # 실제 스킬 본체 (SSOT)
│       ├── SKILL.md                 # 에이전트 지침
│       ├── agents/openai.yaml       # Codex 스킬 메타데이터
│       ├── scripts/                 # 내장 변환기 & Mermaid 검증기
│       └── references/              # 출력 스펙, 검증, 벤치마크 문서
├── examples/banking.mdj             # 최소 다중 다이어그램 예제
├── tests/                           # 단위 테스트 & StarUML 픽스처
├── install.sh / update.sh           # 심볼릭 링크 설치 & 업데이트 스크립트
├── mdj_to_markdown.py               # 레거시 CLI 호환 래퍼
└── INSTALL.md / CONTRIBUTING.md
```

## 알려진 제약

- **의도적 손실 요약:** `model.ai.txt`와 `model.compact.json`은 원본 ID, 일반 배치 좌표, 문서 설명, 일부 도메인 속성을 생략합니다. 전체 속성과 ID는 `model.json`에서, 화면 배치는 원본 `.mdj`에서 확인하세요.
- **시퀀스 메시지 순서:** 메시지는 화면의 시간순이 아니라 저장된 다이어그램 뷰 순서를 따릅니다.
- **타이밍도 좌표:** 타이밍도의 `x=` 값은 시간 단위가 아닌 가로 그리기 좌표입니다. 실제 시간은 명시된 눈금(`Tick`)과 시간·지속시간 제약을 읽어야 합니다.
- **Mermaid 개요 근사:** 공통 `flowchart TD` 개요는 연결을 범용 방향 화살표로 표시하므로 전체 UML 다중성·스테레오타입·중첩 의미를 그대로 보존하지 않습니다.

## 개발

<details>
<summary>단위 테스트 및 내장 스크립트 직접 실행 (기여자 / CI용)</summary>

```bash
# 단위 테스트 실행
python3 -m unittest discover -s tests -v

# 내장 변환기 직접 실행 (평소에는 스킬이 내부적으로 호출)
python3 skills/staruml-mdj-export/scripts/mdj_export.py examples/banking.mdj -o output --mode all
```

*(루트 호환 래퍼 `python3 mdj_to_markdown.py ...`도 그대로 사용할 수 있습니다.)*

</details>

CI는 [`.github/workflows/tests.yml`](.github/workflows/tests.yml)에서 Python `3.9`와 `3.13`으로 실행됩니다. 선택적 Mermaid SVG 검증은 [skills/staruml-mdj-export/references/validation.md](skills/staruml-mdj-export/references/validation.md)를 참고하세요.

## 문서

- [INSTALL.md](INSTALL.md) — 상세 설치, 상태 점검, 업데이트, 문제 해결 (영문)
- [skills/staruml-mdj-export/SKILL.md](skills/staruml-mdj-export/SKILL.md) — 에이전트 스킬 실행 지침
- [skills/staruml-mdj-export/references/output-formats.md](skills/staruml-mdj-export/references/output-formats.md) — 경량 표기법, JSON 스키마, Mermaid 지원 범위
- [skills/staruml-mdj-export/references/official-uml-comparison.md](skills/staruml-mdj-export/references/official-uml-comparison.md) — 공식 StarUML v8 UML 예제 대조 및 토큰 측정
- [skills/staruml-mdj-export/references/validation.md](skills/staruml-mdj-export/references/validation.md) — Mermaid SVG 렌더링 검증 재현
- [CONTRIBUTING.md](CONTRIBUTING.md) — 기여 안내

## 라이선스

[MIT License](LICENSE)로 배포됩니다.
