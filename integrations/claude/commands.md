## Claude에서 검사 실행

외부 Python 3.10 이상에서 [roundtrip.py](../scripts/roundtrip.py)를 실행한다. 아래는 개인 스킬로 설치한 PowerShell 예시다. 다른 설치 경로면 `$S`를 SKILL.md가 있는 폴더로 지정한다. macOS와 Linux에서는 첫 줄 대신 `S="$HOME/.claude/skills/mazeline-game-art-3d"`를 쓰고 필요하면 `python3`를 사용한다. Blender 실행 파일을 찾지 못하면 `--blender`로 절대 경로를 지정한다.

~~~powershell
$S = Join-Path $HOME '.claude/skills/mazeline-game-art-3d'
python "$S/scripts/roundtrip.py" work/hero.blend --collection Export --out out/audit
python "$S/scripts/roundtrip.py" work/hero.blend --collection Export --contract work/limits.json --format glb --out out/delivery
python "$S/scripts/roundtrip.py" work/received.fbx --out out/received
~~~

- 각 줄은 독립된 작업이다. `--out`에는 존재하지 않는 폴더를 준다. 단일 검사는 `check.json`을 남긴다. .blend의 활성 씬 전체가 대상일 때만 컬렉션 대신 `--all`을 사용한다.
- `--format glb` 또는 `--format fbx`는 애니메이션 없이 지정 형식을 내보내고 새 Blender에서 재검사한다. 전달 파일과 `export.json`, `back.json`을 확인한다. 실패한 단계에서 멈추므로 일부 파일만 남을 수 있다. 종료 코드, 두 보고서의 오류·경고, 텍스처 의존성을 검토한다.
- 프레임 지정, 애니메이션, 별도 기준 파일 비교나 파생 작업에는 아래의 개별 명령을 쓴다.

## 개별 명령
