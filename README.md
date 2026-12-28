# Codex-GameArt-Skill

## MazeLine Game Art 3D

[스킬 원본](skills/mazeline-game-art-3d/SKILL.md) · [Blender 실행 방법](skills/mazeline-game-art-3d/references/commands.md) · [엔진 검수](skills/mazeline-game-art-3d/references/engines.md)

원화와 기존 모델을 편집 가능한 게임 에셋으로 제작하고, 메시·스킨·표정·LOD·내보내기를 검사하는 Codex 스킬입니다. 캐릭터, 장비와 환경 모듈을 다룹니다. 외부 3D 생성기와 애드온은 선택 사항입니다.

### 사용

저장소의 `skills/mazeline-game-art-3d`를 원본으로 관리합니다. Codex에서 해당 경로의 SKILL.md를 지정하거나, 검색 가능한 스킬 경로에 이 폴더 전체를 연결한 뒤 새 세션에서 호출합니다. 예를 들어 Windows PowerShell에서 아래 명령은 설치 경로가 비어 있을 때만 디렉터리 연결을 만듭니다. 다른 복사본이 있으면 먼저 변경 사항을 대조하세요.

~~~powershell
$source = (Resolve-Path 'skills/mazeline-game-art-3d').Path
$homeDir = Join-Path $HOME '.codex/skills'
$link = Join-Path $homeDir 'mazeline-game-art-3d'
if (Test-Path -LiteralPath $link) { throw "Already exists: $link" }
New-Item -ItemType Directory -Path $homeDir -Force | Out-Null
New-Item -ItemType Junction -Path $link -Target $source
~~~

> $mazeline-game-art-3d 이 캐릭터의 Export 컬렉션을 기준으로 표정, 스킨과 UV를 점검하고 FBX를 새 Blender에서 다시 열어 손실 여부를 확인해 줘. 원본은 보존해 줘.

### 검증

Blender 5.2 계열과 외부 Python 3.10 이상을 사용합니다. 실루엣 비교와 아래 테스트에는 외부 Python의 Pillow가 필요합니다.

~~~powershell
python tests/test_contract.py -v
python tests/test_blender.py 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe'
~~~

테스트는 별도 임시 폴더에 소품, 2본 리그, 표정 및 결함 샘플을 만들어 GLB·FBX 재임포트, 오류 차단, 자동 바인딩, LOD, QuadriFlow와 고정 카메라 비교를 실행합니다. 실제 프로젝트의 애니메이션 품질과 Unity·Unreal 런타임 비용은 대상 프로젝트에서 검증합니다.

### 연결된 ChatGPT 스킬

[개인 보관함](https://chatgpt.com/skills?skill_id=6b32a125d6d081919162fcac616233cb) · [기존 항목 편집기](https://chatgpt.com/skills/editor/6b32a125d6d081919162fcac616233cb)

갱신할 때는 이 ID와 기존 공유 범위를 유지합니다. 클라우드용 ZIP에는 `skills/mazeline-game-art-3d/` 아래의 지침·메타데이터·예시·참조·스크립트만 포함합니다. 로컬 테스트 결과와 외부 모델은 포함하지 않습니다. 저장 후 다시 받아 소스와 비교합니다. 보관함에서 자동 생성한 아이콘과 기본 정책 필드는 별도로 확인합니다.
