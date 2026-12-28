# MazeLine Game Art 3D

원화나 기존 모델을 편집 가능한 게임 에셋으로 만들고 Blender에서 메시, 재질, 리그, 표정, LOD와 GLB·FBX 전달 상태를 검사합니다.

## 설치

사용하는 앱의 설치 안내를 선택하세요. 두 버전 모두 폴더 하나에 지침, 참조 문서, 예시와 실행 스크립트가 들어 있습니다. 설치에 별도 빌드나 패키지 관리자는 필요하지 않습니다.

| 앱 | 설치 안내 | 개인 설치 경로 | 호출 |
|---|---|---|---|
| Codex | [설치 및 사용](codex/README.md) · [ZIP](distributions/codex/mazeline-game-art-3d.zip) | `~/.agents/skills/mazeline-game-art-3d/` | `$mazeline-game-art-3d` |
| Claude Code | [설치 및 사용](claude/README.md) · [ZIP](distributions/claude/mazeline-game-art-3d.zip) | `~/.claude/skills/mazeline-game-art-3d/` | `/mazeline-game-art-3d` |

ZIP 파일명은 같습니다. 두 파일을 함께 받으면 앱별 폴더에 구분해 두세요. Claude 웹 앱 등록 방법은 [Claude 안내](claude/README.md#claude-앱)에 있습니다.

로컬 3D 작업은 Blender 5.2 계열에서 검증했습니다. 실루엣 비교에는 외부 Python 3.10 이상과 Pillow가 필요합니다. 외부 생성 모델, MCP와 유료 서비스는 선택 사항입니다.

## 디렉터리와 변경 관리

| 위치 | 관리 대상 |
|---|---|
| [codex/skills/mazeline-game-art-3d](codex/skills/mazeline-game-art-3d/) | Codex 원본과 `agents/openai.yaml` |
| [claude/skills/mazeline-game-art-3d](claude/skills/mazeline-game-art-3d/) | Claude 원본과 `scripts/roundtrip.py` |
| [distributions](distributions/) | 설치 및 클라우드 업로드용 ZIP |
| [tools](tools/) · [tests](tests/) | 배포 파일 생성과 검증 |

각 앱의 원본을 독립적으로 수정합니다. 공통 Blender 기능을 변경할 때는 두 디렉터리에 같은 수정이 필요한지 검토합니다. 한쪽을 빌드해도 다른 쪽 원본이나 배포본은 바뀌지 않습니다.

## 개발용 연결

클론에서 계속 작업할 때는 설치 안내의 복사 대신 아래 방법으로 한 번만 연결합니다. Windows PowerShell에서 저장소 루트를 열고 `$app`을 `codex` 또는 `claude`로 지정합니다. 이전 설치본은 변경점을 확인하고 검색 경로 밖에 백업합니다. 이전 Codex 경로인 `~/.codex/skills/`에 같은 스킬의 연결이 남아 있는지도 확인하세요.

~~~powershell
$app = 'codex'
$name = 'mazeline-game-art-3d'
$parent = Join-Path $HOME (@{codex='.agents/skills'; claude='.claude/skills'}[$app])
$source = (Resolve-Path -LiteralPath "$app/skills/$name").Path
$target = Join-Path $parent $name
if (Test-Path -LiteralPath $target) { throw "Already installed at $target" }
New-Item -ItemType Directory -Force -Path $parent | Out-Null
New-Item -ItemType Junction -Path $target -Target $source
~~~

macOS와 Linux에서는 필요한 앱에 해당하는 세 줄만 실행합니다.

~~~sh
mkdir -p "$HOME/.agents/skills"
target="$HOME/.agents/skills/mazeline-game-art-3d"
[ ! -e "$target" ] && [ ! -L "$target" ] && ln -s "$PWD/codex/skills/mazeline-game-art-3d" "$target"

mkdir -p "$HOME/.claude/skills"
target="$HOME/.claude/skills/mazeline-game-art-3d"
[ ! -e "$target" ] && [ ! -L "$target" ] && ln -s "$PWD/claude/skills/mazeline-game-art-3d" "$target"
~~~

연결한 경우 저장소 위치를 유지합니다. `git pull --ff-only` 후 새 세션에서 확인하세요. 복사로 설치한 경우에는 변경된 폴더를 다시 설치합니다.

## 배포 및 검증

저장소 루트에서 Python 3.10 이상으로 실행합니다. 변경한 앱의 빌드 명령만 선택해도 됩니다. 마지막 명령은 두 ZIP이 각 원본과 일치하는지 검사합니다.

~~~powershell
python tools/package_skills.py codex
python tools/package_skills.py claude
python tools/package_skills.py --check
~~~

테스트는 Pillow와 Blender가 설치된 환경에서 실행합니다. Claude Code가 설치돼 있으면 임시 플러그인의 스킬 인식도 확인합니다.

~~~powershell
$env:BLENDER_BIN = 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe'
python tests/test_packages.py -v
python tests/test_claude.py -v
foreach ($app in 'codex','claude') {
    $env:GAME_ART_SKILL = (Resolve-Path "$app/skills/mazeline-game-art-3d").Path
    python tests/test_contract.py -v
    python tests/test_blender.py $env:BLENDER_BIN
}
~~~

테스트는 임시 파일로 GLB·FBX 재임포트, 결함 차단, 웨이트, LOD, QuadriFlow와 고정 카메라 실루엣 비교를 실행합니다. 실제 Unity·Unreal 프로젝트의 성능과 애니메이션은 엔진에서 별도로 확인합니다.

### ChatGPT 보관함 유지관리

Codex 원본을 갱신하면 [기존 개인 항목](https://chatgpt.com/skills?skill_id=6b32a125d6d081919162fcac616233cb)의 [편집기](https://chatgpt.com/skills/editor/6b32a125d6d081919162fcac616233cb)에서 기존 공개 범위를 유지한 채 Codex ZIP의 전체 내용을 반영합니다. 저장 후 다시 받아 지침·참조·예시·스크립트와 메타데이터를 대조합니다. 자동 생성된 아이콘과 정책 항목을 확인합니다.
