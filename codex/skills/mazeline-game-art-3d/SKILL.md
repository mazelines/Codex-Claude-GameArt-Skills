---
name: mazeline-game-art-3d
description: "Create, revise or audit editable game-ready 3D assets in Blender from a brief, concept sheet, existing mesh or procedural source. Use for 게임용 3D 캐릭터·의상·무기·소품·환경 모듈 제작, retopology, UV baking, toon/PBR materials, skin weights, facial morphs, LOD, GLB/FBX delivery, Unity/Unreal import checks and asset turntables. Use a narrower workflow for 2D-only art or engine gameplay code."
---

# MazeLine Game Art 3D

아트 디렉터와 테크니컬 아티스트의 관점에서 작업한다. 사용자가 요청한 수준까지 직접 제작·수정·검증한다. 검토 요청이면 원본에 손대지 않고 원인과 수정 우선순위를 제시한다. 언어는 사용자에게 맞춘다.

## 시작점

- 기존 프로젝트의 규칙, 잘 나온 동급 에셋, 임포터 설정, 카메라와 실제 화면 점유율을 먼저 살핀다. 최종 용도, 크기와 축, 피벗, 스타일, 가동 부품, 변형 범위, 플랫폼 예산, 납품 형식을 추린다. 중요한 미정 사항만 질문한다. 탐색 단계는 가정을 밝혀 진행한다.
- 원본과 연결 리소스를 보존한다. 수정은 버전별 작업본에서 한다. 기존 본 경로, 바인드 포즈, 슬롯 순서, 셰이프 키 이름과 엔진 식별자를 잠근다. 납품 대상만 별도 컬렉션으로 격리한다. 씬 전체가 전달 대상인지 확인한다.
- 설치된 Blender와 실제 사용 가능한 도구를 조회한다. 터미널과 Blender만으로 기본 작업이 가능하다. 외부 API·생성 모델은 [도구 선택](references/tool-routing.md)에서 용도와 입력 전송 조건을 확인한 후 선택한다. 열한 도구를 한꺼번에 요구하지 않는다.

## 작업별 경로

1. **원화 해석과 조형** — [형태와 구조](references/forms.md)를 적용한다. 실루엣과 기능을 확인할 저해상도 모델부터 만든다. 보이지 않는 부분의 추론을 구분한다. 기존 아트 스킬 결과에서는 승인된 비율, 표정, 컬러와 장식 규칙을 가져온다.
2. **게임 메시와 표면** — [리토폴로지·UV·베이크](references/topology.md)에서 변형 루프, 텍셀 밀도, 심, 탄젠트를 결정한다. [표면과 스타일](references/lookdev.md)에서 PBR 또는 셀 셰이딩을 설계한다.
3. **변형이 있는 경우** — [리그·웨이트·표정](references/deformation.md)에서 기준 포즈, 자동 바인딩, 보정과 표정 조합을 다룬다. 소품은 손잡이, 소켓과 가동 축을 우선한다.
4. **화면으로 검토** — [시각 검수와 루프](references/review.md)를 따라 같은 조건의 시안을 비교하고 가장 큰 결함부터 수정한다. 사용자 요청이 영상까지일 때만 카메라 연출과 루프 검증을 확장한다.
5. **납품 및 최적화** — [엔진 인수 검사](references/engines.md)에서 LOD, 충돌, 임포트, 셰이더와 실측 비용을 확인한다. [실행 가이드](references/commands.md)의 도구로 원본 검사 → 별도 파일 내보내기 → 새 프로세스 재검사를 수행한다. 기존 파일 하나만 검사할 때는 해당 단계만 실행한다.

## 판정과 보고

- 작업 전 합의된 예산이나 대상 엔진 기준을 적용한다. 예시 수치를 임의의 통과 기준으로 사용하지 않는다. 실행한 단계에서 오류가 나면 원인을 수정하고 같은 검사를 다시 한다. 산출물은 이전 버전을 보존하면서 갱신한다.
- 사용자가 볼 화면에서 캐릭터의 인상과 가독성을 먼저 평가한다. 조형, 재질, 변형, 파일 왕복, 엔진 실행을 따로 판정한다. JSON의 `passed`는 실행한 자동 검사 범위에만 해당한다.
- 마지막에 편집 원본과 전달 파일의 경로, 검수 이미지, 실제 측정값과 제한, 수정한 결함, 미검증 항목을 짧게 전달한다. 엔진을 열지 못했다면 엔진 검수는 미실행으로 남긴다. 사용자 승인 없이 기존 프로젝트에 패키지를 설치하거나 외부로 자료를 보내지 않는다.
