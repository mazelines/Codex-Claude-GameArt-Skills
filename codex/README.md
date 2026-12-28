# Codex용 MazeLine Game Art 3D

[스킬 원본](skills/mazeline-game-art-3d/SKILL.md) · [설치용 ZIP](../distributions/codex/mazeline-game-art-3d.zip) · [Codex 공식 문서](https://developers.openai.com/codex/skills/)

## 설치 범위 선택

| 사용 범위 | SKILL.md의 최종 위치 |
|---|---|
| 모든 로컬 프로젝트 | `~/.agents/skills/mazeline-game-art-3d/SKILL.md` |
| 해당 Git 프로젝트만 | `<프로젝트 루트>/.agents/skills/mazeline-game-art-3d/SKILL.md` |

한 가지 범위만 선택하세요. 같은 이름의 폴더가 있으면 먼저 기존 변경 사항을 확인하고 이전 버전을 스킬 폴더 밖에 백업하세요. 예전 설치 경로인 `~/.codex/skills/mazeline-game-art-3d`도 확인하세요.

## 폴더 설치

**ZIP을 받은 경우** 해당 범위의 `.agents/skills/`에 압축을 풉니다. ZIP 안에 `mazeline-game-art-3d/`가 이미 있으므로 상위 폴더를 한 번 더 만들지 않습니다.

**Git으로 클론한 경우** 이 저장소 루트에서 아래 명령으로 개인 설치할 수 있습니다. 프로젝트 전용으로 설치하려면 대상 폴더를 해당 프로젝트의 `.agents/skills/`로 바꾸세요. 저장소를 직접 연결해 개발하려면 [개발용 연결](../README.md#개발용-연결)을 사용합니다.

### Windows PowerShell

~~~powershell
$name = 'mazeline-game-art-3d'
$parent = Join-Path $HOME '.agents/skills'
$target = Join-Path $parent $name
if (Test-Path -LiteralPath $target) { throw "Already installed at $target" }
New-Item -ItemType Directory -Force -Path $parent | Out-Null
Copy-Item -Recurse -LiteralPath "codex/skills/$name" -Destination $target
Test-Path -LiteralPath "$target/SKILL.md"
~~~

### macOS 및 Linux

~~~sh
target="$HOME/.agents/skills/mazeline-game-art-3d"
mkdir -p "$HOME/.agents/skills"
if [ ! -e "$target" ] && [ ! -L "$target" ]; then
  cp -R "codex/skills/mazeline-game-art-3d" "$target"
fi
test -f "$target/SKILL.md" && echo "$target"
~~~

## 실행 확인

새 Codex 세션에서 `/skills` 또는 `$`로 목록을 열어 `mazeline-game-art-3d`를 확인합니다.

> $mazeline-game-art-3d work/hero.blend의 Export 컬렉션을 검사해 줘. 원본은 보존하고 UV 누락, 스킨과 표정 오류를 먼저 보고해 줘.

[Blender 실행 가이드](skills/mazeline-game-art-3d/references/commands.md)에서 검수, GLB·FBX 재임포트와 리토폴로지 명령을 확인할 수 있습니다.
