# 검증 및 재현

## 검증 범위

StarUML에서 `getDiagramIds()`가 제공한 29종 모두의 다이어그램을 생성해 변환을 확인했습니다. 클래스, 시퀀스, 상태도, 플로차트, ERD, 마인드맵, 요구사항도에는 관계 또는 메시지가 포함되어 있습니다. 나머지 유형은 주로 한두 개의 요소로 시험했으며 통신도에는 두 라이프라인이 있습니다. 프레임만 있던 자체 타이밍도에 더해 [StarUML 공식 v8 샘플](https://github.com/staruml/staruml-samples/tree/master/v8)의 `Website Timing`으로 라이프라인과 상태 구간이 포함된 경량 출력을 검증했습니다. 전체 UML/도메인 표기법이나 복잡한 관계의 의미적 정확성은 이 시험으로 보장되지 않습니다.

`tests/fixtures/staruml-generated.mdj`, `tests/fixtures/staruml-various.mdj`, `tests/fixtures/staruml-all-types.mdj`, `tests/fixtures/staruml-interactions.mdj`는 실제 StarUML에서 저장한 검증용 데이터입니다. 이 예제에서 생성한 Mermaid 코드 52개를 Mermaid 12.3.0과 Chrome에서 SVG로 렌더링했습니다.

SVG 렌더링 검증을 재실행하려면 Mermaid와 Puppeteer가 함께 설치된 `node_modules` 및 Chrome 실행 파일이 필요합니다. 변환기와 일반 단위 테스트에는 이 의존성이 필요하지 않습니다.

```sh
python3 skills/staruml-mdj-export/scripts/mdj_export.py tests/fixtures/staruml-all-types.mdj -o /tmp/mdj-all-check
MERMAID_NODE_MODULES=/path/to/node_modules CHROME_BIN=/path/to/chrome \
  node skills/staruml-mdj-export/scripts/verify_mermaid.mjs /tmp/mdj-all-check
```

스크립트는 각 Mermaid 코드 블록을 렌더링하고 실패 시 0이 아닌 상태 코드를 반환합니다. 환경상 Chrome 샌드박스를 사용할 수 없는 경우에만 `CHROME_NO_SANDBOX=1`을 추가할 수 있습니다.

공식 예제 28개와 과제 원본 5개의 대조 및 토큰 측정은 [검증 보고서](official-uml-comparison.md)에 기록되어 있습니다.
