# Claude Code용 MazeLine Game Art 3D

[스킬 원본](skills/mazeline-game-art-3d/SKILL.md) · [설치용 ZIP](../distributions/claude/mazeline-game-art-3d.zip) · [Claude Code 공식 문서](https://code.claude.com/docs/en/skills)

## 설치 범위 선택

| 사용 범위 | SKILL.md의 최종 위치 |
|---|---|
| 모든 로컬 프로젝트 | `~/.claude/skills/mazeline-game-art-3d/SKILL.md` |
| 해당 Git 프로젝트만 | `<프로젝트 루트>/.claude/skills/mazeline-game-art-3d/SKILL.md` |

한 가지 범위만 선택하세요. 같은 이름의 폴더가 있으면 먼저 기존 변경 사항을 확인하고 이전 버전을 스킬 폴더 밖에 백업하세요.

## 폴더 설치

**ZIP을 받은 경우** 해당 범위의 `.claude/skills/`에 압축을 풉니다. ZIP 안에 `mazeline-game-art-3d/`가 이미 있으므로 상위 폴더를 한 번 더 만들지 않습니다.

**Git으로 클론한 경우** 이 저장소 루트에서 아래 명령으로 개인 설치할 수 있습니다. 프로젝트 전용으로 설치하려면 대상 폴더를 해당 프로젝트의 `.claude/skills/`로 바꾸세요. 저장소를 직접 연결해 개발하려면 [개발용 연결](../README.md#개발용-연결)을 사용합니다.

### Windows PowerShell

~~~powershell
$name = 'mazeline-game-art-3d'
$parent = Join-Path $HOME '.claude/skills'
$target = Join-Path $parent $name
if (Test-Path -LiteralPath $target) { throw "Already installed at $target" }
New-Item -ItemType Directory -Force -Path $parent | Out-Null
Copy-Item -Recurse -LiteralPath "claude/skills/$name" -Destination $target
Test-Path -LiteralPath "$target/SKILL.md"
~~~

### macOS 및 Linux

~~~sh
target="$HOME/.claude/skills/mazeline-game-art-3d"
mkdir -p "$HOME/.claude/skills"
if [ ! -e "$target" ] && [ ! -L "$target" ]; then
  cp -R "claude/skills/mazeline-game-art-3d" "$target"
fi
test -f "$target/SKILL.md" && echo "$target"
~~~

## 실행 확인

새 Claude Code 세션에서 `/skills`를 열어 `mazeline-game-art-3d`를 확인합니다. [Opus 5.6](https://platform.claude.com/docs/en/models/opus-5-6/overview)을 지정하려면 [Claude Code 2.1.354 이상](https://code.claude.com/docs/en/model-config)에서 `claude --model claude-opus-5-6`으로 시작합니다. 계정 인증이 만료된 경우 `claude auth login`을 실행합니다.

> /mazeline-game-art-3d work/hero.blend의 Export 컬렉션을 검사해 줘. 원본은 보존하고 UV 누락, 스킨과 표정 오류를 먼저 보고해 줘.

## Claude 앱

[Claude 스킬 등록 안내](https://support.claude.com/en/articles/12512180-use-skills-in-claude)에 따라 **Plugins → Add → Upload plugin**에서 위 ZIP을 그대로 업로드합니다. Customize 메뉴가 보이는 계정에서는 **Customize → Skills → + → Create skill → Upload a skill**을 사용합니다. 로컬 설치와 웹 앱 등록은 별개입니다.

Blender를 실행할 수 없는 환경에서는 첨부한 렌더와 검사 보고서를 검토하거나 로컬 실행용 코드를 작성합니다. 실제 내보내기와 재검사는 Blender가 설치된 환경에서 진행합니다.

## 로컬에서 직접 검사

[실행 가이드](skills/mazeline-game-art-3d/references/commands.md)의 `roundtrip.py`는 외부 Python 3.10 이상에서 실행합니다. 아래 예시는 개인 설치 기준입니다. `--format`을 생략하면 검사만 합니다. 결과는 새 폴더에 기록합니다.

~~~powershell
$S = Join-Path $HOME '.claude/skills/mazeline-game-art-3d'
python "$S/scripts/roundtrip.py" work/hero.blend --collection Export --format glb --out out/hero-v01
~~~
