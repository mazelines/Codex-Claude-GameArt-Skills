# Blender 실행과 보고서 판독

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

스크립트는 Blender 5.2에서 실행한다. 외부 모델이나 MCP 연결이 없어도 된다. Python 스크립트만 제공되는 환경에서는 실제 Blender 실행 여부를 명시한다. 아래는 개인 스킬 설치 후의 PowerShell 예시다. 설치본에서는 `$S`를 SKILL.md가 있는 절대 경로로 바꾼다. 실행별로 새 출력 경로를 사용한다.

~~~powershell
$B = 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe'
$S = Join-Path $HOME '.claude/skills/mazeline-game-art-3d'
$A = "$S/scripts/asset_check.py"
$clean = @('--background','--factory-startup','--disable-autoexec')
$scene = $clean + @('work/hero.blend','--python-exit-code','7')
& $B @scene -P $A -- --collection Export --contract work/limits.json --report out/check.json
~~~

실행 시 원본이 저장된 파일인지 확인한다. `--disable-autoexec`에서는 자동 실행이 필요한 드라이버나 스크립트 의존 결과가 다를 수 있다. 경고와 실제 포즈를 대조한다. `--collection`을 생략하면 활성 씬 내 모든 메시와 아마추어가 포함된다. 각 LOD는 별도 컬렉션에서 같은 기준 포즈로 검사한다. 컬렉션에는 부모와 리그도 포함한다. 충돌과 렌더용 메시의 예산은 따로 검사한다.

## 프로젝트 기준

[캐릭터 예시](../assets/character.example.json) 또는 [소품 예시](../assets/prop.example.json)를 프로젝트 작업 폴더에 복사해 수정한다. 예시의 이름, 치수와 수치는 설명용이다. 기준이 없으면 `--contract`를 생략한다. JSON 필드는 전부 선택 사항이다. 철자 오류나 중복 키는 실패다.

- `required_meshes`, `skins`, `bones`는 오브젝트 이름, 실제 아마추어 스키닝 대상 이름, 필수 본 이름의 배열이다. `morphs`는 메시 오브젝트 이름을 키로 둔 필수 표정 키 배열이다. 단일 스켈레톤 단위로 검사한다.
- `triangles`는 평가된 삼각형 합, `material_slots`는 모든 메시의 슬롯 수 합, `texture_edge`는 이미지 한 변의 최대 픽셀 수, `influences`는 정점당 양수인 변형 본 가중치 수의 상한이다. 슬롯 수는 드로우콜이 아니다.
- `dimensions_m`은 Blender 월드 축 X,Y,Z의 바운딩 박스 길이(m)다. 관심 없는 축은 null이다. `tolerance_m`는 절대 허용 오차이며 생략 시 0.001m다. 기준 프레임 지정은 `--frame 1`처럼 한다.
- `require_material`, `require_uv`, `closed`를 true로 지정하면 빈 재질 슬롯, 렌더용 UV 누락·퇴화, 열린 경계를 각각 오류로 처리한다. 의도된 오픈 메시에는 닫힘을 강제하지 않는다.

## 내보내기와 독립 재검사

~~~powershell
& $B @scene -P $A -- --collection Export --contract work/limits.json --export out/hero.glb --report out/export.json
if ($LASTEXITCODE -ne 0) { throw 'Inspect export report or Blender log' }
& $B @clean --python-exit-code 7 -P $A -- --reopen out/hero.glb --baseline out/export.json --report out/back.json
if ($LASTEXITCODE -ne 0) { throw 'Inspect round-trip report or Blender log' }
~~~

- FBX는 두 명령의 확장자를 함께 바꾸고 새 보고서 경로를 쓴다. FBX는 상대 텍스처 경로를 사용한다. 외부 텍스처 폴더를 함께 검증한다. 기존 GLB/FBX만 검사할 때는 `--baseline`을 빼고 필요하면 `--contract`를 사용한다.
- 내보내기 전 정리한 메시를 대상으로 한다. 아마추어 외 활성 모디파이어와 인스턴스는 내보내기에서 거부한다. 머리카락 곡선과 지오메트리 노드는 복사본에서 명시적으로 실체화한다. 카메라·라이트는 제외한다. 형태 키의 기본값, 포즈, 단위와 프레임을 확인한다.
- 기본은 애니메이션 없는 전달이다. 명시적 `--animation`은 GLB 애니메이션 내보내기, FBX 활성 타임라인 베이크를 켠다. 필요한 클립만 작업본에 남기고 엔진에서 직접 재생해 본다. 프로젝트의 스켈레톤, 축, NLA, 익스포터 규약이 다르면 기존 익스포터로 내보낸 뒤 독립 검사한다.
- `--baseline`은 같은 도구 버전에서 성공한 내보내기 보고서의 계약을 재사용한다. SHA-256, 전체 치수, 삼각형 수, 메시 이름, 본 부모 관계, 사용한 변형 본, 재질 슬롯, UV 수 감소와 표정 이름을 대조한다. 표정별 최대 정점 변위(m)는 상대 키 대비 월드 거리로 측정하고 오차 허용은 치수 허용치와 0.0001m 중 작은 값이다. 재임포트 시 UV와 노멀 경계의 정점 분리는 일반적이다. 열린 경계가 있으면 임시 토폴로지 복사본만 로컬 거리 1e-7 이내에서 병합하고 병합 수를 경고한다. 의도적으로 겹친 표면은 원본과 비교한다.
- `errors`는 차단 사유, `warnings`는 검토 대상이다. 오류가 있으면 스크립트가 예외를 내며 위 옵션에서는 종료 코드 7을 돌려준다. 경로·계약·임포터 오류는 보고서 생성 전에도 실패할 수 있다. 종료 코드와 JSON을 함께 확인한다.
- 검사 범위 밖에는 UV 중첩, 관통, 각 정점의 동일 웨이트·모프 델타, 텍스처 픽셀과 채널 일치, 본의 바인드 행렬, 애니메이션과 드로우콜이 있다. 불일치가 정당하면 사유를 기록한다.

## 작업본에서 파생 파일 생성

아래는 서로 독립된 예시다. 원본과 다른 미사용 `.blend` 경로만 허용한다.

~~~powershell
$D = "$S/scripts/derive.py"
& $B @scene -P $D -- --mesh Body --bind Rig --limit 4 --out out/bind.blend
& $B @scene -P $D -- --mesh Body --limit 4 --out out/weights.blend
& $B @scene -P $D -- --mesh Shield --retopo 1800 --out out/quad.blend
& $B @scene -P $D -- --mesh Shield --lod 0.55 --out out/lod.blend
~~~

자동 바인딩은 부모·모디파이어·기존 그룹이 없는 깨끗한 로컬 메시와 준비된 리그가 필요하다. `--limit`만 쓰면 기존 변형 그룹에서 큰 값부터 제한하고 정규화한다. 미할당 정점·잠긴 변형 그룹은 수동 검토 대상으로 남긴다. 정적 메시는 단일 사용자여야 하며 표정 키·리그·자식·애니메이션이 없어야 한다. 리토폴로지와 LOD 후보는 원본과 같은 위치의 별도 `*_Review` 컬렉션에 생긴다. 단독으로 보고 검증한 뒤 필요한 컬렉션만 내보낸다. QuadriFlow에서 실루엣, UV, 기존 데이터 레이어가 바뀔 수 있다.
