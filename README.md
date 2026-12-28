# Codex-GameArt-Skill

## MazeLine Game Art 3D

[스킬 원본](skills/mazeline-game-art-3d/SKILL.md) · [Blender 실행 방법](skills/mazeline-game-art-3d/references/commands.md) · [엔진 검수](skills/mazeline-game-art-3d/references/engines.md)

원화와 기존 모델을 편집 가능한 게임 에셋으로 제작하고, 메시·스킨·표정·LOD·내보내기를 검사합니다. Codex와 Claude가 조형·재질·리깅 지침과 Blender 검사 코드를 공유합니다. 캐릭터, 장비와 환경 모듈을 다루며 외부 3D 생성기와 애드온은 선택 사항입니다.

### Claude Opus 5.6

**Claude Code**에서는 저장소 루트에서 Python 3.10 이상으로 아래 명령을 실행합니다. 동봉된 ZIP을 소스와 대조한 후 [개인 스킬 위치](https://code.claude.com/docs/en/skills)인 `~/.claude/skills/mazeline-game-art-3d/`에 설치합니다. 기존 설치본이 다르면 보존하고 중단합니다. 갱신할 때는 변경점을 확인하고 이전 폴더를 스킬 검색 경로 밖에 백업합니다.

~~~powershell
python tools/build_claude.py --check --install
~~~

작업할 프로젝트 폴더에서 [Opus 5.6](https://platform.claude.com/docs/en/models/opus-5-6/overview)을 선택해 실행합니다. [Claude Code 2.1.354 이상](https://code.claude.com/docs/en/model-config)과 해당 모델 접근 권한이 필요합니다. 인증이 만료됐다면 먼저 `claude auth login`을 실행합니다.

~~~powershell
claude --model claude-opus-5-6
~~~

> /mazeline-game-art-3d work/hero.blend의 Export 컬렉션을 work/limits.json 기준으로 검사해 줘. 통과하면 GLB로 내보내 새 Blender에서 다시 열고, 표정 변위와 본 계층이 유지됐는지 보고해 줘.

**Claude 앱**에서는 [Claude용 ZIP](distributions/claude/mazeline-game-art-3d.zip)을 다운로드한 뒤 [공식 등록 안내](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills)에 따라 Customize → Skills → + → Upload a skill에서 ZIP 그대로 올리고 활성화합니다. Opus 5.6을 선택하고 원화나 검수 자료와 함께 작업을 요청합니다. 개인 Claude Code 설치와 앱 등록은 별개입니다. 앱에 Blender가 없으면 제공한 렌더·보고서를 검토하거나 로컬에서 실행할 제작 코드를 작성합니다.

**직접 검사**도 가능합니다. Blender 5.2가 자동 탐색되지 않으면 `--blender`로 실행 파일을 지정합니다. `--format`을 생략하면 검사만 수행합니다. 결과 폴더는 매번 새로운 경로를 사용합니다.

~~~powershell
$S = Join-Path $HOME '.claude/skills/mazeline-game-art-3d'
python "$S/scripts/roundtrip.py" work/hero.blend --collection Export --contract work/limits.json --format glb --out out/hero-v01
~~~

### Codex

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

### Claude 배포본 갱신

공통 작업 지침과 스크립트는 `skills/mazeline-game-art-3d/`에서 수정합니다. Claude 실행 지침과 간편 검사 도구는 [integrations/claude](integrations/claude)에 있습니다. 공통 파일이 추가되면 [빌드 목록](tools/build_claude.py)도 갱신합니다. 생성된 ZIP은 같은 커밋에 포함합니다.

~~~powershell
python tools/build_claude.py
python tools/build_claude.py --check
$env:BLENDER_BIN = 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe'
python tests/test_claude.py -v
~~~

테스트는 ZIP 내부 링크, 재빌드, 설치본 보호를 검사합니다. Claude Code가 있으면 임시 플러그인에서 스킬 인식을 확인하고, `BLENDER_BIN`이 있으면 추출한 패키지로 검사·내보내기·재임포트와 오류 차단을 실행합니다. 모델 호출이나 클라우드 업로드는 수행하지 않습니다.

### 연결된 ChatGPT 스킬

[개인 보관함](https://chatgpt.com/skills?skill_id=6b32a125d6d081919162fcac616233cb) · [기존 항목 편집기](https://chatgpt.com/skills/editor/6b32a125d6d081919162fcac616233cb)

갱신할 때는 이 ID와 기존 공유 범위를 유지합니다. 클라우드용 ZIP에는 `skills/mazeline-game-art-3d/` 아래의 지침·메타데이터·예시·참조·스크립트만 포함합니다. 로컬 테스트 결과와 외부 모델은 포함하지 않습니다. 저장 후 다시 받아 소스와 비교합니다. 보관함에서 자동 생성한 아이콘과 기본 정책 필드는 별도로 확인합니다.
