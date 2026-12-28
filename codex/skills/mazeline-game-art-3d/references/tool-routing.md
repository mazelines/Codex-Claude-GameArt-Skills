# 목적별 도구 선택

현재 세션에서 사용할 수 있는 도구와 로컬 설치본의 버전·도움말부터 확인한다. 아래 프로젝트는 독립적인 선택지다. 이 스킬은 외부 코드를 번들하지 않는다. 링크가 설치나 전송 권한을 뜻하지 않는다. 전달받은 에셋과 생성 모델의 이용 조건을 확인한다.

| 상황 | 후보와 연결 지점 | 중단·대체 판단 |
|---|---|---|
| 단일 이미지에서 분리형 소품 초안 | [PartCrafter](https://github.com/wgsxm/PartCrafter)에서 움직임·소재 경계에 맞춰 파트 수를 정하고 각 메시를 Blender로 가져온다. | 맞물림, 안쪽 껍질, 중복 면과 관절 축을 검수한다. 지원 GPU가 없으면 직접 블록아웃한다. VLM 파트 수 추천은 이미지 전송 여부를 확인한다. |
| 표면·붓·마스크의 반복 제작 | [Material Maker](https://github.com/RodZill4/material-maker)에서 노드 그래프와 시드를 저장하고 대상 셰이더별 채널을 출력한다. | 원본 그래프, 선형 마스크, 색상 맵을 구분한다. 단순 재질은 Blender에서 만든다. |
| 얼굴과 피규어의 형태 맞추기 | [Image to Sculpt](https://github.com/gokayfem/image-to-sculpt)에서 카메라와 뎁스·법선·윤곽을 비교하고 GLB/OBJ를 고해상도 참고 메시로 가져온다. | 추정 뷰와 실측 뷰를 분리한다. 외부 fal 호출은 전송·비용 허용 시에만 사용한다. 자체 다각도 자료와 수작업도 가능하다. |
| 규격 부품과 반복 패턴 | [Sculta](https://github.com/wrong-nebula/sculta)에서 단위, 구멍 간격과 베벨을 파라미터화해 부품별 GLB로 옮긴다. | CAD 치수 공차는 별도 확인한다. 삼각형 과밀과 반전 법선을 검사한다. |
| 열린 Blender에서 반복 수정 | [Blenderwright](https://github.com/HoldMyBeer-gg/blenderwright)의 도구 목록에서 실제 지원 명령과 버전을 확인하고 변경 전후 이미지와 메시 검사를 남긴다. | Blender 5.2 계열을 우선 확인한다. 원시 코드 실행 설정을 임의로 켜지 않는다. 백그라운드 bpy도 사용할 수 있다. |
| 분야별 제작 판단 | [Blender Agent Skills](https://github.com/digitalkeed/blender-agent-skills)의 관련 모듈이 설치되어 있다면 해당 공정에만 활용한다. | 갤러리와 검증 샘플을 구분한다. 납품 판정은 현재 파일에서 한다. |
| 라이트별 반사 조정 | [Gaffer](https://github.com/gregzaal/Gaffer)로 각 광원을 하나씩 껐다 켜며 금속 테두리와 초점부의 하이라이트 기여도를 본다. | 애드온이 없으면 개별 조명 그룹이나 뷰 레이어로 비교한다. |
| 웹에서 직접 조절할 모델 | [img2threejs](https://github.com/img2threejs/img2threejs)로 부품·회전축을 코드로 정의하고 브라우저에서 크기와 동작을 확인한다. | 웹 전달물이 필요할 때만 쓴다. 엔진으로 넘길 때는 런타임 셰이더와 동작 의존성을 다시 만든다. |
| 이미지 비교 및 수정 | [Dream Loop](https://github.com/achimala/dream-loop)의 목표 화면 비교 방식을 적용한다. | 검토자는 결과 화면과 기준만 본다. 별도 에이전트 권한이 없으면 자체 검토를 분리해 기록한다. |
| 빠른 독립형 미리보기 | [Bob](https://github.com/Bndrwe/bob)으로 형태와 재질 후보를 비교하고 선택한 부품을 교환 포맷으로 넘긴다. | 두 엔진의 반사와 노출 차이를 고려한다. Sculta와 병용할 이유가 없다면 하나만 고른다. |
| 턴테이블·쇼릴 | [Blender Cinematic Loops](https://github.com/amirmushichge/blender-cinematic-loops)에서 카메라 동선, 저해상도 모션 테스트, 루프 경계 검사를 참고한다. | 원본 아트 검수용 고정 화면을 따로 유지한다. |

명령어가 불확실하면 설치본의 도움말과 프로젝트 문서를 확인한다. 모델 파일, 비밀 키, 외부 캐시, 제3자 소스 코드를 산출물에 섞지 않는다.
