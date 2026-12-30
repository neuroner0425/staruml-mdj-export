# 기여 안내

## 개발 환경

Python 3.9 이상과 이 프로젝트의 로컬 사본이 필요합니다. 프로젝트 루트에서 아래 명령으로 시작합니다.

```sh
python3 -m unittest discover -s tests -v
python3 skills/staruml-mdj-export/scripts/mdj_export.py examples/banking.mdj -o output --mode all
```

## 변경 검증

- MDJ 해석이나 경량 출력 변경은 원본 필드와 변환 결과를 비교합니다. 회귀 테스트에는 문제를 재현할 수 있는 작은 합성 MDJ 또는 테스트에서 직접 만든 모델을 추가합니다.
- 여러 다이어그램이 요소를 공유하는 경우 각 다이어그램의 소속과 참조를 함께 확인합니다. 시퀀스는 메시지 순서, 타이밍도는 명시 시간과 좌표를 확인합니다.
- Mermaid 출력 변경은 [렌더링 검증 절차](skills/staruml-mdj-export/references/validation.md)에 따라 SVG로 확인합니다. Mermaid와 Chrome은 이 검증을 할 때만 필요합니다.
- `skills/staruml-mdj-export/SKILL.md`에는 실행과 판단에 필요한 정보만 두고, 상세 표기법과 검증 방법은 `skills/staruml-mdj-export/references/`에서 관리합니다.

변경을 공유할 때 입력 유형, 기대 결과, 실제 결과, 재현 명령을 함께 적어 주세요. 새 검증 데이터에는 개인 프로젝트 정보, 절대 경로, 재배포 권한을 확인하지 못한 자료가 들어가지 않도록 작은 합성 예제를 사용해 주세요.
