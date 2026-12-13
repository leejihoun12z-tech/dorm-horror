# 04. 개발 현황 (넘겨받는 AI용)

_작성 2026-12-14 · 기준 커밋 `063758d`(main, 521커밋) · 이 문서는 코드·커밋·문서를 읽고 정리했어요. 편집기·빌드는 실행하지 않았어요._

## 0. 결론 먼저

- **엔진은 Unreal Engine 5.8(C++ 중심)이에요.** Godot는 2026-11-28에 버렸어요(태그 `godot-last`).
- **"보이는 것"은 많이 됐어요.** 1인칭 걷기, 손전등, 낮·밤·리미널 빛 세트, 종이인형 카드(4방향·표정 10개), 카메라 줌 대화, 선택지, 휴대폰, 말풍선, 1·2층 맵(Dorm12)까지 있어요.
- **"게임 규칙"은 11-28에서 멈췄어요.** 하루 시간대 5개를 물건으로 넘기는 것까지만 있어요. 아침 업무, 점호·순찰 판정, 이상현상, 배드엔딩, 저장, 메뉴는 코드가 없어요(`docs/plan/review-20261207.md` §5-1).
- **확인 수준이 낮아요.** UI·대화·4방향·표정은 편집기 자동 찍기로만 봤어요. 사람이 직접 조작해 본 것은 걷기·빛·소리·휴대폰 일부뿐이에요.
- **다른 PC에서 맵을 바로 못 열어요.** 외부 에셋 약 9 GB(2026-12-14 이 PC에서 잼: `Content/Ext` 6.5 GB · `JapaneseStyleRoom` 1.4 GB · `KTP_Decal` 504 MB · `Megaplant_Library` 456 MB · `JapaneseFurniture_Modern` 194 MB)가 git에 없어요. 다시 받아야 해요(§6).
- **가장 큰 기술 위험:** ① 외부 에셋 재현성 ② 편집기 Python 55개·환경 변수 58개에 맵이 묶임 ③ 성능(패키징 fps 낮 36, 렌더 스레드 병목) ④ 여러 채팅이 같은 편집기·스크린샷 폴더를 같이 씀.

---

## 1. 엔진·프로젝트 구조

### 1-1. 엔진과 렌더링

| 항목 | 값 | 출처 |
|---|---|---|
| 엔진 | Unreal Engine 5.8.x (문서상 5.8.4) | `DormHorror/DormHorror.uproject` `EngineAssociation: 5.8` · tech-plan §5-6 |
| 설치 위치 | `C:/Program Files/Epic Games/UE_5.8` | CLAUDE.md · `walk.bat` |
| 언어 | 게임 규칙·데이터·저장 = C++ · 블루프린트는 얇게(지금 프로젝트에 게임 블루프린트 없음, 미확인) · 편집기 자동화 = Python | CLAUDE.md, tech-plan §5-6 |
| 렌더링 | **SM6(DX12) + 하드웨어 레이 트레이싱 Lumen** | `Config/DefaultEngine.ini` (`DefaultGraphicsRHI_DX12`, `+D3D12TargetedShaderFormats=PCD3D_SM6`, `r.RayTracing=True`, `r.Lumen.HardwareRayTracing=True`) |
| 기타 렌더 설정 | 정적 조명 끔(`r.AllowStaticLighting=False`) · 자동 노출 끔 · 모션 블러 끔 · TSR(`r.AntiAliasingMethod=4`) · 정점 변형 속도(`r.Velocity.EnableVertexDeformation=1`) · 가상 그림자 · 화면 해상도 100% 고정(`r.ScreenPercentage.Default=100`) · 가상 그림자 페이지 8192·픽셀당 빛 32 | `DefaultEngine.ini` |
| 플러그인 | EnhancedInput · PythonScriptPlugin · EditorScriptingUtilities · GeometryScripting · PCG(Cicitoon 팩이 씀) | `.uproject` |
| 모듈 | `DormHorror`(Runtime) — 의존: Core, CoreUObject, Engine, InputCore, EnhancedInput, Slate, SlateCore | `Source/DormHorror/DormHorror.Build.cs` |
| 타깃 | `DormHorror.Target.cs`(Game) · `DormHorrorEditor.Target.cs`(Editor) | `Source/` |
| PC | RTX 5060 8GB · Visual Studio 2022 Community | `DefaultEngine.ini` 주석 · `docs/pc-setup.md` · engine-test-corridor §1 |
| Python 원격 실행 | `bRemoteExecution=True` (열린 편집기에 엔진 `remote_execution.py`로 명령) | `DefaultEngine.ini` |

- 12-01 전에는 엔진 기본 SM5여서 Lumen이 실제로 안 돌았어요. SM6로 바꾼 뒤 처음 실행은 셰이더 컴파일에 몇 분 걸려요(커밋 `b154baa`, CLAUDE.md).
- 시작 맵(편집기·게임 둘 다) = `/Game/Maps/Dorm_Blockout` · 기본 게임 모드 = `/Script/DormHorror.DormGameMode` (`DefaultEngine.ini`).

### 1-2. Godot → Unreal 전환

| 날짜 | 일 | 출처 |
|---|---|---|
| 11-25 | Godot 4.7로 저장소 시작(1인칭·시험 복도, `project.godot`·`game/`) | STATUS-history 맨 아래 |
| 11-28 | 엔진 시험(Unity·Unreal 복도 걸어 보기) 뒤 **Unreal 5.8 [확정, 사용자]** | tech-plan §6 결정 기록 11-28 · `docs/plan/engine-test-corridor.md` |
| 11-28 | `DormHorror/` C++ 프로젝트 생성, Git LFS, Godot 정리 | 커밋 `cda1073` |

- **남은 Godot 파일:** 저장소 루트의 `project.godot`·`game/`·`addons/`·`tools/dev/*.gd`는 **이미 지워졌어요**(확인함). git 태그 `godot-last`에 기록이 남아 있어요.
- 남은 것 하나: `tools/look/look_spaces.gd`(룩 탐색용 구도 렌더 스크립트, Godot `SceneTree`). 게임과 관계없는 옛 도구예요. CLAUDE.md는 Godot 파일을 [폐기·대체]로 둬요. 새 작업에 쓰지 않아요.
- 문서 일부는 아직 Godot 기준이에요: `docs/pc-setup.md` §1(Godot 4.7.2로 열기), `docs/new-chat-start.md`(11-27 판, `paper_puppet.gd` 언급), tech-plan §5-5-5 일부. review-20261207 §5-5가 낡은 문서 목록을 정리해 뒀어요.

### 1-3. 폴더별 역할

| 경로 | 역할 | git |
|---|---|---|
| `DormHorror/DormHorror.uproject` | Unreal 프로젝트 파일 | 추적 |
| `DormHorror/Source/DormHorror/` | C++ 게임 코드 25파일 약 4,500줄 (§3-1) | 추적 |
| `DormHorror/Config/` | `DefaultEngine.ini`(렌더링·시작 맵) · `DefaultGame.ini`(C++ 클래스 설정값·자산 경로) · `DefaultInput.ini`(Enhanced Input 기본 클래스·마우스 잡기) | 추적 |
| `DormHorror/Scripts/` | 편집기 Python 33개 — 맵 짓기·자산 가져오기·DataTable 넣기 (§3-2) | 추적 |
| `DormHorror/Scripts/dev/` | 편집기 Python 22개 — 찍기·자동 검사·걷기 시험·덧붙이기 (§3-3) | 추적 |
| `DormHorror/walk.bat` | 편집기 없이 게임 창 열기 | 추적 |
| `DormHorror/Content/Maps/` | 맵 7개(TestCorridor·Dorm_Blockout·Room_Variants·HQ_Slice·Kit_Test·Floor2·Dorm12) + 임시 `Dev_*.umap`(git 제외) | LFS |
| `DormHorror/Content/Input/` | `IA_Move`·`IA_Look`·`IA_Jump`·`IA_Crouch`·`IA_Interact`·`IA_Flashlight`·`IA_Phone` + `IMC_Dorm` (`build_test_corridor.py`가 만듦) | LFS |
| `DormHorror/Content/Data/` | DataTable 7개 `DT_*` (원본 `data/*.csv`, `build_test_corridor.py`가 넣음) | LFS |
| `DormHorror/Content/Audio/` | 소리 자산 `SW_*`(원본 `assets/audio/*.wav`) · 감쇠 `SA_*` · 울림 `RE_*` (`hq_sound.py`) | LFS |
| `DormHorror/Content/Characters/` | 카드 텍스처·재질 `M_PaperCard` (`/Game/Characters/Cards`) | LFS |
| `DormHorror/Content/HQ/` | 고퀄 한 칸용 재질·메시(모서리 깎은 메시 `HQ/Bevel/` 등, 약 500개) | LFS |
| `DormHorror/Content/Kit/` | 모듈 키트(`Kit/Toon`·`Kit/Real`) · 나나이트 복사본(`Kit/Nanite`) | LFS |
| `DormHorror/Content/Look/` | `PP_Toon` 후처리 · `MPC_Dorm` (`build_look.py`) | LFS |
| `DormHorror/Content/Blockout/` | 회색 상자 재질 등 | LFS |
| `DormHorror/Content/Ext/` · `JapaneseFurniture_Modern/` · `JapaneseStyleRoom/` · `KTP_Decal/` · `Megaplant_Library/` | **외부 에셋 — git 제외**, 다시 받아야 함 (§6) | 제외 |
| `data/*.csv` | 내용 데이터 원본 8개 (§3-4) | 추적 |
| `assets/audio/` | 게임 소리 원본 wav 31개 + `SOURCES.md` | 추적(LFS 아님) |
| `assets/characters/cards/` | 종이인형 카드 PNG 108장(4방향·표정·공포 단계) | 추적(LFS 아님) |
| `assets/characters/mannequin*` | 중단된 3D 마네킹 시험 결과물 | 추적 |
| `assets/textures/` | 직접 그린 방 종이 그림(`room_paper/`) 등 | 추적 |
| `assets/art_src/` | 그림 원본 일부(208MB) | 추적 |
| `tools/` | 저장소 밖에서 돌리는 Python·Blender·Node 도구 (§3-5) | 추적 |
| `docs/` | `STATUS.md`(현재 상태) · `STATUS-history.md` · `CREDITS.md` · `plan/`(기획·결정 문서 80여 개) | 추적 |

---

## 2. 기능별 구현 상태

표기: **구현·사람 확인** = 사용자가 걸어 보거나 들어 봄 · **구현·자동 확인** = 편집기 자동 찍기·로그로만 봄(사람 플레이 전) · **기획만** = 코드 없음.

### 2-1. 구현된 것

| 기능 | 상태 | 코드·데이터 | 근거 |
|---|---|---|---|
| 1인칭 이동(WASD·마우스·스페이스 점프·Shift 누르는 동안 숙이기) | 구현·사람 확인 | `ADormPlayerCharacter` · `IMC_Dorm` · 값 `DefaultGame.ini` (걷기 260 · 숙여 120 cm/s · 눈높이 152/90 cm · 마우스 0.5) | tech-plan §5-6 · 커밋 `822fc57`(11-29 걸어 보기 1차) |
| 걸음 화면 흔들림(발걸음 박자) | 구현·사람 확인 | `bHeadBob`·`BobHeight 5`·`BobSway 2.5` | `DefaultGame.ini` 주석(사용자 12-01) |
| 발소리(바닥 태그 `Surface_Wood`면 나무, 아니면 타일 · 분위기별 크기·음높이) | 구현·사람 확인("좋아") | `UpdateSteps`/`PlayStep` · `StepTile`/`StepWood` | sound-plan §1 |
| 손전등 F + 철컥 소리 | 구현 · 소리는 걸어 보기 대기 | `ToggleFlashlight` · SpotLight(60 cd, 반경 14 m, 콘 21°) | sound-plan §1 · 커밋 `cd1ad11` |
| E/왼쪽 클릭 상호작용 | 구현·자동 확인(11-28 시험 복도) | `ADormInteractable`(Id → `DT_Interactables`) · 시선 선 쏘기 250 cm | tech-plan §5-6 진행 11-28 |
| 하루 진행기(시간대 5개: 아침→낮→점호→심야 순찰→새벽, 끝나면 다음 날) | 구현·자동 확인 | `UDormDaySubsystem`(GameInstance 서브시스템) · `data/day_phases.csv` | 커밋 `cda1073` |
| 분위기 빛 세트 `Mood_Day/Night/Liminal` | 구현·사람 확인(HQ_Slice 걸어 보기) | `ADormGameMode::ApplyMood` · 콘솔 `DormMood day\|night\|liminal\|auto` · 맵 쪽 `Scripts/hq_lighting.py` | tech-plan §6 12-01 · look §15-18 |
| 분위기별 울림(리버브)·환경 소리 켜고 끄기 | 구현·사람 확인(밤·리미널 "좋아") | `ApplyMood`가 `AmbientSound` 페이드 · `RE_Day/Night/Liminal` · `hq_sound.py` | sound-plan §1 |
| 형광등 깜빡임 + 치직 소리 | 구현·사람 확인("좋아") | `UDormFlickerSubsystem`(태그 `Flicker` 빛, 6~16초 간격) | sound-plan §1 |
| 음악(낮 직접 작곡 · 리미널 · 밤 없음) | 맵에 들어감 · 걸어 보기 대기 | `hq_sound.py` · `assets/audio/music_*.wav` | STATUS 00(사운드) |
| 종이인형 카드: 늘 나를 봄(재질 WPO + 플레이 중 C++ 회전) | 구현·사람 확인(번짐 고친 뒤 재확인 [확인 필요]) | `ADormPaperCard` · 재질 `M_PaperCard` · `paper_cards.py` | tech-plan §5-5-5 · 커밋 `9ec7e9c`, `e1a8bf5`, `05b9874` |
| 카드 움직임: 팝업(시야·벽 가림 조건)·접기·인사 들썩·콩콩 걷기·그림 바꾸기 | 구현·자동 확인 | `PopUp`·`Fold`·`Bump`·`SwapPicture`·`PatrolPoints` | tech-plan §5-5-5 「카드 움직임 v1」 · 커밋 `bb007bf` |
| 카드 4방향(앞·좌·우·뒤, 몸 방향 기준, 바뀔 때 뒤집기) | 구현·자동 확인 | `Views`·`BodyYaw`·`PickView` | tech-plan §5-5-5 「4면 카드 v1」 |
| 카드 표정 10개 · 호감도 3 이상이면 평소 얼굴 미소 | 구현·자동 확인 | `Faces`·`SetExpression`·`Affinity`·`RestingFace` | 「표정 카드 v1」 · 커밋 `45b73d8` |
| 카드 밤 밝기(밤 0.04 · 대화 중 0.12까지) | 구현 · 사람 지적("밤에 안 보임") 뒤 단계별로 찍어 값 정함 · 바꾼 뒤 사람 확인은 전 | `CardGlowNight`·`TalkGlow` | tech-plan §6 12-02 · 커밋 `805ec23` |
| 대화 = 빌보드 그대로 + 카메라 줌 + 배경 초점 흐림 + 대화창 | 구현·자동 확인 (**줌 부드러움은 사람 걸어 보기 전**) | `StartTalk/AdvanceTalk/UpdateTalk` · `ADormHUD` 대화창(Slate) | 「대화 = 빌보드 그대로 v1」·2차 · 커밋 `0b5621b`, `6281c9a` |
| 긴 대화 데이터 표(장면·선택지 3개·호감·지워지는 대사) | 구현·자동 확인(사람 조작 전) | `DormDialogue::LoadNode` · `DT_Dialogue` | ui-plan §4-6 · 커밋 `e5c538c` |
| 공간 말풍선(다가가면 머리 옆 짧은 말) | 구현·자동 확인(사람 걷기 전) | `UDormBarkComponent` · `DT_Barks` | ui-plan §4-5 · 커밋 `2d27193` |
| 보고 고르기(짧은 말 대답을 시선으로 골라 E) | 구현·자동 확인(사람 조작 전) | `UDormBarkComponent::PickReply` · `DT_BarkReplies` | ui-plan §4-6 |
| 사감 휴대폰(Tab, 알림·낮 단톡방·밤 점검표) | 구현 · 사용자 걸어 보기 1회("폰 들면 라이트 꺼져" → 고침) · 고친 뒤 재확인은 미확인 | `UDormPhoneComponent`(Slate) · `DT_PhoneMessages`·`DT_PatrolChecks` | ui-plan §4-4 · STATUS 최근 완료 12-02 |
| 맵(배경) — §2-3 표 | 지어짐 | 편집기 Python | building-layout §23~§30 |

### 2-2. 작업 중 / 일부만 있음

| 항목 | 지금 | 빠진 것 | 근거 |
|---|---|---|---|
| 순찰 점검표 | 휴대폰에 목록(0/5)만 보임 | 체크·판정 없음 | ui-plan §4-4 |
| 지워지는 대사 | 동작함(후타바 시험 줄) | 일차 조건(15일차부터) 없음 | ui-plan §4-6 |
| 보고 고르기 `tag:` 물건 대답 | 코드 있음 | 맵에 쓸 태그 없음 · 대답 여럿 겹침 | ui-plan §4-6 |
| 호감도 | 카드 액터 안 숫자(`Affinity`) | 저장 없음 · 맵 다시 열면 0 | `DormPaperCard.h` |
| 카드 그림 | 메인 6명 4방향·표정 10 · 공포 단계 카드 일부(눈 많은 아이·장산범·팔척) | 공포 단계 카드는 **엔진 연결 전** | STATUS 000 |
| 카드 대사 | 6명 시험 대사(`data/dialogue.csv` 30줄) | 정식 대사 없음 | `data/dialogue.csv` |
| 1층·2층 맵(Dorm12) | 배경·바깥·빛·소리·성능 처리 | **카드·시간대 진행 물건이 없음** — 카드는 `HQ_Slice`, 진행 물건은 `TestCorridor`·`Dorm_Blockout`에만 놓임 | review-20261207 §5-1 · `grep` 결과(카드 = `build_hq_slice.py`만, `DormInteractable` = `build_test_corridor.py`·`build_dorm_blockout.py`만) |
| 3D 캐릭터(마네킹) | Tripo·Blender 시험 결과물(`assets/characters/mannequin*`, `tools/char/`) | 종이인형으로 바뀌어 **중단 후보** · 구미호 대역은 브랜치 `char3d-kumiho-placeholder` | STATUS 2번·「막힌 것」 |

### 2-3. 맵

| 맵 | 짓는 스크립트 | 내용 | 상태 |
|---|---|---|---|
| `/Game/Maps/TestCorridor` | `build_test_corridor.py` | 사감실 + 복도 20 m 회색 상자 · 상호작용 물건 6종(하루 진행 가능) | 11-28. 가장 오래된 시험 맵 |
| `/Game/Maps/Dorm_Blockout` | `build_dorm_blockout.py` | 별관 1~4층 + 옥상 회색 상자(상자 817개) · 진행 물건 있음 · **시작 맵** · `walk.bat` 기본 | building-layout §23 |
| `/Game/Maps/Room_Variants` | `build_room_variants.py` | 같은 방을 에셋 묶음만 바꿔 A~E 다섯 개 비교 | look §15-11 [후보] |
| `/Game/Maps/HQ_Slice` | `build_hq_slice.py` → `finish_hq_slice.py` | 고퀄 한 칸(복도 12 m + 201호 + 세면·샤워·화장실 + 현관) · **카드 6명** · 낮·밤·리미널 · 소리 | 다른 채팅(UI·카드)이 손본 맵이라 통째 다시 짓지 말고 덧붙이기만(`dev/add_fluo_tubes.py`·`dev/apply_season.py` 주석) |
| `/Game/Maps/Kit_Test` | `build_kit_test.py` → `finish_kit_test.py` | 칸 키트 시험(x 5000~) | 예전 판(building-layout §30 "남은 것") |
| `/Game/Maps/Floor2` | `build_floor2.py` → `finish_floor2.py` | 2층 ㅁ자 전체 | 예전 판 |
| `/Game/Maps/Dorm12` | `build_dorm.py` → `finish_dorm.py` | **1·2층 + 바깥(여름)** · 데모 범위 맵 · 걷기 시험 39/39 · fps 낮 46~71 | 최신(12-03, 커밋 `0085764`) · 사용자 다시 걸어 보기 대기 |
| `Dev_Lineup`·`Dev_Makeup` | 수동 | 모델 미리보기 임시 맵 | git 제외(`.gitignore`) |

### 2-4. 미구현(기획만)

| 기능 | 기획 문서 | 비고 |
|---|---|---|
| 아침 업무 책상 화면(외박 명단 대조·택배) | tech-plan §4·§5-6 4단계, dorm-horror-plan §3 | 회색 상자 판 4단계 **[보류 — 건물 구조 뒤]**(STATUS 1번) |
| 점호·순찰 체크리스트 판정 | tech-plan §5-6 5단계 | 같음 |
| 이상현상(시스템·데이터 표) | tech-plan §3 「이상현상 4가지 표현」 | 표도 코드도 없음. 수칙 표도 없음 (review §5-2) |
| 배드엔딩 | tech-plan §5-6 5단계 | 없음 |
| 회귀 → **시스템상 다시 하기 + 일차별 세이브** | game-flow §12 [확정 11-26] | 이야기 속 회귀는 [폐기·대체]. tech-plan §4·§5-6은 아직 "회귀"로 적혀 있어요(낡음) |
| 저장(SaveGame) | tech-plan §3 「저장 두 겹」 | 코드에 `SaveGame` 없음(확인함) |
| Esc 메뉴(게시판 메뉴, UI 장치 14) · 넘김 화면(일차 시작) · 밤 큰 글자(9) · 방향 자막(4) · 늘어나는 점검표(5) · 리미널 캠코더(8) | ui-plan §4-3 | 코드에 Esc 처리 없음(확인함) |
| 문 여닫기 | — | 맵의 문은 열린 채 놓이거나 충돌 끔(커밋 `bf9652a`) |
| 카드 충돌 | tech-plan §5-5-5 「아직 없음」 | `CardMesh` = `NoCollision` → 플레이어가 통과 |
| 캐릭터 일정·위치 데이터 | tech-plan §3 「데이터 파일」 | 카드 자리는 `paper_cards.py` `CAST`에 하드코딩 |
| 글꼴 Pretendard | ui-plan §4-4·4-5 | 지금 엔진 기본 글꼴(`FCoreStyle::GetDefaultFontStyle`) |
| 문 소리·목소리·이상현상 소리 | sound-plan §2 | 없음 |
| 3·4층·옥상·지하 실제 맵 · 이상현상 자리(끝없는 복도 등) | bg-roadmap 6·7단계 | `Dorm_Blockout` 회색 상자만 |
| 자동 테스트(`Automation RunTests`) | tech-plan §5-6 「Claude 확인 방법」 | 없음. 확인은 편집기 Python 찍기·걷기 시험뿐 |

---

## 3. 코드 구조와 파일별 역할

### 3-1. C++ (`DormHorror/Source/DormHorror/`)

전체 흐름: `ADormGameMode`가 폰·컨트롤러·HUD를 정함 → `ADormPlayerController`가 `IMC_Dorm`을 켜고 휴대폰·말풍선 부품을 들고 있음 → `ADormPlayerCharacter`가 걷기·상호작용·대화 → `UDormDaySubsystem`이 시간대를 들고 바뀌면 알림 → 게임 모드가 분위기를 바꿈.

| 파일 | 클래스 | 하는 일 · 주요 함수 | 설정(`DefaultGame.ini` 섹션) |
|---|---|---|---|
| `DormHorror.cpp` · `DormHorror.Build.cs` | 모듈 | `IMPLEMENT_PRIMARY_GAME_MODULE` · 의존 모듈 | — |
| `DormTypes.h` | `EDormMood`(Day/Night/Liminal) · `FDormPhaseRow` · `FDormInteractableRow` | 데이터 표 행 구조 | — |
| `DormDaySubsystem.h/.cpp` | `UDormDaySubsystem` (GameInstance 서브시스템 — 레벨이 바뀌어도 유지) | 시간대 표를 `Order`로 정렬 · `AdvancePhase()`(마지막 다음 = 다음 날) · `GetDay()`·`GetPhaseId()`·`IsNight()` · `FindInteractable(Id)` · `ShowMessage(글, 초)` · 델리게이트 `OnPhaseChanged` · `Get(WorldContext)`(Python용) | `[/Script/DormHorror.DormDaySubsystem]` `PhaseTable`·`InteractableTable` |
| `DormInteractable.h/.cpp` | `ADormInteractable` | 레벨엔 `Id`만 · 내용은 `DT_Interactables` · `GetPrompt()`·`IsActiveNow()`(지금 시간대에만) · `Interact()` → 말 띄우기 · `bAdvancesPhase`면 다음 시간대 · 블루프린트 훅 `OnInteracted` · 기본 메시 = 엔진 Cube | — |
| `DormGameMode.h/.cpp` | `ADormGameMode` | 기본 클래스 지정 · `SetMood`/`SetMoodByName`(auto면 시간대 따름) · `ApplyMood()`: 태그 `Mood_*` 액터를 켜고 끔(빛 = 보임, AmbientSound = 페이드, 후처리 볼륨 = bEnabled, 안개 = 보임, 그 밖 = 숨김) · 울림 켜기 · 모든 카드 `SetGlow` · 옛 태그 `Dorm_Ceiling`(낮)·`Dorm_Night`(밤)·`Dorm_DayOnly`(낮만 보임) · `GetStepScale()` | `[/Script/DormHorror.DormGameMode]` `ReverbDay/Night/Liminal` · `CardGlowDay 0.18`(코드 기본)·`CardGlowNight 0.04`·`CardGlowLiminal 0.18` · `StepVolume*`·`StepPitch*` |
| `DormPlayerController.h/.cpp` | `ADormPlayerController` | `BeginPlay`에서 `IMC_Dorm` 추가 · 마우스 숨김 · 부품 `Phone`(`UDormPhoneComponent`)·`Bark`(`UDormBarkComponent`) · 콘솔 명령 `DormMood <이름>` | `[/Script/DormHorror.DormPlayerController]` `DefaultMappingContext` |
| `DormPlayerCharacter.h/.cpp` (약 990줄) | `ADormPlayerCharacter` | 입력 묶기(Move/Look/Jump/Crouch/Interact/Flashlight) · `Interact()` 순서: 대화 중이면 넘김 → 말풍선 대답 고르기 → 물건 → 말 걸 카드 · 대화: `StartTalk`·`AdvanceTalk`·`UpdateTalk`(카메라 줌·시야각·초점 흐림)·`ChooseTalk`·`MoveTalkChoice`(대화 중 W/S) · 대화 중 스페이스 = 넘김 · `UpdateFocus`(선 쏘기) · `UpdateSteps`(바닥 태그로 발소리) · `HeadBobOffset` · `ToggleFlashlight`(철컥) | `[/Script/DormHorror.DormPlayerCharacter]` 입력 6개 · `DialogueTable` · `LookScale 0.5` · `EyeHeight 64`·`CrouchEyeHeight 40` · `WalkSpeed 260`·`CrouchWalkSpeed 120` · `bHeadBob`·`HeadBobScale`·`BobHeight`·`BobSway` · `StepTile[]`·`StepWood[]`·`StepAttenuation`·`StepVolume`·`CrouchStepVolume` · `StrideWalk 190`·`StrideCrouch 90` · `FlashClick`·`FlashClickVolume 1.25`·`FlashOffPitch` · (코드 기본만) `TalkFov 46`·`TalkInSeconds 0.75`·`TalkOutSeconds 0.55`·`TalkFrameTop/Bottom`·`TalkScreenX 0.40`·`TalkFstop 1.0`·`TalkSensorWidth 70`·`TalkCharsPerSecond 28`·`ChoiceMoveInterval`·`StruckPause` |
| `DormPaperCard.h/.cpp` (약 830줄) | `ADormPaperCard` · `FDormTalkLine` | 카드 = Pivot + Plane 메시 + 동적 재질(`Card`·`SX`·`SY`·`Tilt`·`HalfH`·`Glow` 파라미터) · `Views[4]`·`BodyYaw`·`PickView`(앞 ±45°, 10° 여유) · `Faces`·`SetExpression`·`SetAffinity`·`RestingFace` · `TalkLines`·`BeginTalk`/`EndTalk`/`SayLine` · `PopUp`·`Fold`·`Bump`·`SwapPicture`·`SetGlow` · 걷기 `PatrolPoints`·`WalkSpeed 75`·`HopHeight 4.5` · 숨쉬기 `BreathAmount`=0(끔, TSR 이유) · 시야 판정 `IsSeenByViewer`(선 쏘기) · 충돌 없음 | `[/Script/DormHorror.DormPaperCard]` `TalkGlow 0.12` (나머지는 액터별 속성 — `paper_cards.py`가 넣음) |
| `DormDialogue.h/.cpp` | `FDormDialogueRow` · `FDormTalkChoice` · `DormDialogue::LoadNode` | 표에서 (Cast, Node) 장면을 찾아 대사(Order 순)와 선택지(최대 3개)로 나눔. 표에 그 캐릭터가 없으면 카드의 시험 대사를 씀 | (플레이어 쪽 `DialogueTable`) |
| `DormHUD.h/.cpp` | `ADormHUD` | C++ Slate 글자 화면: 가운데 점 · `[E] …` 안내(대답 고르기/말 걸기/물건) · 잠깐 뜨는 말 · 대화창(이름표·글·▼·선택지·지워지는 말 줄 긋기) · 대화 중 다른 글 숨김. 왼쪽 위 일차·시간은 휴대폰으로 옮겨 HUD에서 뺌(ui-plan §4-4) | — |
| `DormPhone.h/.cpp` | `UDormPhoneComponent` · `FDormPhoneMsgRow` · `FDormPatrolCheckRow` | Tab으로 꺼내고 넣기(`TogglePhone`·`SetPhoneOut`) · 시간대가 바뀌면 그 날·시간대 알림을 표에서 꺼내 `PushNote` · 넣어 둔 상태면 윗부분만 5초 올라옴 · 낮 단톡방 / 밤 점검표 · 대화 중엔 숨김 · 손전등과 따로 · 화면 = Slate를 뷰포트에 직접 | `[/Script/DormHorror.DormPhoneComponent]` `PhoneAction`·`MessageTable`·`CheckTable` (+ 코드 기본 `NoteSeconds 5`·`SlideSpeed 9`·`PhoneSize 330×620`·`RightMargin 60`·`PeekHeight 112`) |
| `DormBark.h/.cpp` (약 790줄) | `UDormBarkComponent` · `FDormBarkRow` · `FDormBarkReplyRow` | 카드 인사 거리 안 + 화면 안이면 `SayBark` → 머리 옆 말풍선(화면 왼쪽/오른쪽에 따라 붙는 쪽 바뀜) · 같은 카드 25초 쿨다운 · 대답이 있으면 8초 · 대답 자리 `self`/`cast:<key>`/`tag:<태그>` · 가운데 점에서 16% 안 = 골라짐 · `PickReply` · 캐릭터 키 = 카드 그림 이름 `card_<key>_front`에서 읽음(`CastKeyOf`) | `[/Script/DormHorror.DormBarkComponent]` `BarkTable`·`ReplyTable` (+ 코드 기본 `ReplySeconds 8`·`PickRadius 0.16`·`BarkCooldown 25`·`BaseSeconds 2.2`·`SecondsPerChar 0.09` 등) |
| `DormFlickerSubsystem.h/.cpp` | `UDormFlickerSubsystem` (Tickable World 서브시스템, Game·PIE만) | 태그 `Flicker` 빛이 보이는 동안 `GapMin~GapMax`초마다 몇 번 깜빡 · 시작에 "지직", 켜질 때 "틱" | `[/Script/DormHorror.DormFlickerSubsystem]` `BurstSounds[6]`·`ClickSounds[6]`·`Attenuation` · `GapMin 6`·`GapMax 16`·`OffLevel 0.04`·`BurstVolume 0.8`·`ClickVolume 0.6` |

- **입력 키는 코드에 없어요.** `IMC_Dorm`이 W/A/S/D·Mouse2D·SpaceBar·LeftShift·E·LeftMouseButton·F·Tab을 연결해요(`build_test_corridor.py` `build_input`). 조작은 tech-plan D3 [확정] + Tab [작업값].
- **주석과 실제가 어긋난 곳:** `DormPlayerCharacter.h`의 발소리 주석은 "합성 슬리퍼 make_steps.py"라고 적혀 있지만 지금은 녹음 발소리예요(`assets/audio/SOURCES.md`: georgisound 368834). `DefaultGame.ini` 주석도 옛 출처(Vrymaa)를 적고 있어요. `StrideWalk` 코드 기본값은 75지만 ini가 190으로 덮어써요.

### 3-2. 편집기 Python — 짓기 (`DormHorror/Scripts/`, 33개)

`-ExecutePythonScript`로 돌리면 끝나고 편집기가 닫혀요. `-ExecCmds="py …"`는 편집기를 연 채 돌려요.

| 파일 | 하는 일 |
|---|---|
| `build_test_corridor.py` | **입력 자산(IA_*·IMC_Dorm) + 데이터 표(data/*.csv → DT_*) + 시험 복도 맵**. CSV를 고치면 이걸 다시 돌려야 DataTable이 바뀌어요 |
| `build_dorm_blockout.py` | 건물 전체 회색 상자 `Dorm_Blockout`(1~4층·옥상, 평면 숫자 = `tools/dev/building_plan.py`) · `DORM_KIT_STYLE=Toon\|Real\|none` · `DORM_LOOK` |
| `build_look.py` | 셀 셰이딩 후처리 `PP_Toon` + `MPC_Dorm.Realism`(0.5) |
| `build_kit.py` | 복도 모듈 키트 두 벌(`/Game/Kit/Toon`·`/Game/Kit/Real`, Geometry Script) |
| `build_room_variants.py` | 방 뼈대 비교 맵 `Room_Variants` |
| `build_hq_slice.py` (815줄) | 고퀄 한 칸 `HQ_Slice` 1단계. 아래 `hq_*`·`paper_cards`·`wall_snap`을 환경 변수로 켜고 끔. `build_kit_test.py`가 이 파일을 `main()` 없이 읽어 함수를 재사용 |
| `finish_hq_slice.py` | HQ_Slice 2단계: 벽 붙이기·전구 줄·저장·검사 → `Saved/audit_HQ_Slice.json` |
| `hq_decor.py` | 201호 벽 종이류·선반 소품(`DORM_HQ_DECOR`) |
| `hq_spaces.py` | 세면·샤워·화장실 + 현관 홀(`DORM_HQ_SPACES`) · `washroom(layout="single")` |
| `hq_stylized.py` | 반실사(`DORM_HQ_SR=0\|1\|2`) |
| `hq_finish.py` | 재질 다듬기·회벽(`DORM_HQ_FINISH`, `DORM_HQ_PLASTER_DIR`) |
| `hq_renovate.py` | 덧칠 시안(`DORM_HQ_RENO`, 중지 — 기본 0) |
| `hq_soft.py` | 천·소품 색(`DORM_HQ_SOFT`) |
| `hq_lighting.py` | 낮·밤·리미널 빛 세트, 태그 `Mood_*`(`DORM_HQ_MOODS`) · 편집기 저장 상태는 낮만 보임 · `fluo_tubes` |
| `hq_sound.py` | 소리 가져오기 + AmbientSound(태그 `Mood_*`) · 음량 표 `ASSET_VOL` |
| `hq_quality.py` | 품질 단계(`DORM_HQ_QUALITY`, 부분 끄기 `DORM_HQ_Q_SKIP=bevel,light,macro,post,detail,lumen`): 모서리 깎은 메시(`/Game/HQ/Bevel/`)·접촉 그림자·벽 얼룩·후처리 |
| `paper_cards.py` | 카드 놓기(`DORM_HQ_CARDS`) · `CAST`(6명 자리·키·몸 방향) · `TALK`(시험 대사 — 표가 없을 때만) · `WALK` · `FACES` · `DEMO_FACES=False` · 재질 `M_PaperCard` 생성 |
| `wall_snap.py` | 벽 물건을 실제 벽면까지 밀기 · `SPECS` 표(벽은 평면이 아님 — 기둥·징두리 7~16 cm) |
| `kit_cells.py` (808줄) | 칸 키트: 복도 칸·1인실·2인실·세면·휴게·계단·엘리베이터를 폭만 주면 지음 · 가구 = `data/props.csv` · `court_door_wall` |
| `kit_decor.py` | 칸 키트 벽 꾸미기(`prepare()` 1단계 / `decorate()` 2단계) |
| `kit_f1.py` | 1층 칸(사감실 창구·우편함·세탁기·매점·취사대) |
| `ext_props.py` | 외부 가전 모델 놓기 + 조각별 확인 결과 표(앞 방향·뺄 조각) |
| `build_kit_test.py` · `finish_kit_test.py` | `Kit_Test` 짓기 두 단계 |
| `build_floor2.py` · `finish_floor2.py` | `Floor2` 짓기 두 단계(날개 넷을 x 30000~에 한 줄로 → 꾸밈 → 돌려 ㅁ자로) |
| `build_dorm.py` · `finish_dorm.py` | `Dorm12` 짓기 두 단계(1·2층 날개 8개) · 2단계 끝에 `perf_pass.py` |
| `outside.py` | 바깥(길·건물·숲·언덕·가로등) · `DORM_OUTSIDE=0`으로 끔 · `SEASON`(여름) |
| `perf_pass.py` | 성능 처리: 빛 반경 상한(사각 7 m·점 6.5 m·스포트 9 m) · 나나이트 켬/복사본으로 바꿔 끼움(`/Game/Kit/Nanite/`) |
| `import_megascans.py` | Megascans GLB → `/Game/Ext/Megascans` (`DORM_MQ_DIR`) |
| `import_ext_assets.py` | Megascans·Poly Haven·Sketchfab 한꺼번에 → `/Game/Ext/Models·Surfaces·Decals` (`DORM_EXT_MQ`·`DORM_EXT_PH`·`DORM_EXT_SF`) |
| `import_toon_kits.py` | Kenney·KayKit CC0 → `/Game/Ext/Toon` (`DORM_TOON_DIR`) |

### 3-3. 편집기 Python — 확인·시험 (`DormHorror/Scripts/dev/`, 22개)

| 파일 | 하는 일 | 결과 |
|---|---|---|
| `audit_level.py` | 맵 배치 자동 검사: 뜸(FLOAT)·박힘(SUNK)·겹침(OVERLAP) 등 (`DORM_AUDIT_LEVEL`·`DORM_AUDIT_OUT`·`DORM_AUDIT_AREA`·`DORM_AUDIT_WATCH`) · **`-ExecCmds`로만**(충돌이 생긴 뒤여야 함) | `Saved/audit_<맵>.json` |
| `walk_test.py` | 문·턱을 실제로 걸어 지나가는지 (`DORM_WALK_LEVEL`·`DORM_WALK_ROUTES`) | 로그 `[DormWalk]` |
| `shoot_level.py` | 아무 맵이나 편집기 화면에서 찍기(`DORM_SHOT_LEVEL`·`VIEWS`·`TOON`·`MPC`·`MODE`·`CAP_EV`·`WAIT`·`PREFIX`) | 스크린샷 |
| `look_shots.py` | 게임 창(-game)에서 조건별 찍기(`DORM_LOOK_VARIANTS`·`DORM_LOOK_VIEWS`) → `tools/look/look_metrics.py`로 밝기 재기 | 스크린샷 + 로그 `[DormLook]` |
| `shoot_play.py` · `shoot_blockout.py` · `shoot_guides.py` · `shoot_light.py` | 시험 복도·회색 상자 찍기 · 계단 걷기 · 깊이 가이드 · 빛만 바꿔 찍기 | `Saved/Screenshots/WindowsEditor/` |
| `shoot_cards_play.py` · `shoot_cards_4view.py` · `shoot_cards_faces.py` · `motion_card_test.py` · `measure_card_glow.py` | 카드 움직임·4방향·표정·움직일 때 끌림·밤 밝기 | `cardplay/`·`cardfaces/`·`glow/` 등 |
| `shoot_talk.py` · `shoot_phone.py` · `shoot_bark.py` · `shoot_choice.py` | 대화 줌·휴대폰·말풍선·선택지를 사람 조작 없이 찍기(`Shot showui`) | 로그 `[DormTalkShot]` 등 |
| `replace_cards.py` · `reimport_cards.py` | HQ_Slice 카드만 다시 놓기 · 카드 PNG만 다시 들여오기 | — |
| `add_fluo_tubes.py` · `apply_season.py` | 이미 지은 맵에 형광관만·계절만 덧붙이기(`DORM_TUBE_MAPS`·`DORM_SEASON_MAPS`) | — |
| `export_textures.py` | 재질 바탕색 텍스처를 PNG로(`DORM_TEX_OUT`·`DORM_TEX_KEYS`·`DORM_TEX_LEVEL`·`DORM_TEX_LABELS`) | — |

- 편집기 Python 55개, 12,810줄이에요. 코드에서 읽는 `DORM_*` 환경 변수는 58개예요(`grep` 확인).

### 3-4. 데이터 표 (`data/*.csv` → `/Game/Data/DT_*`)

첫 칸 `---` = 행 이름. 쉼표가 든 글은 **큰따옴표로 감싸야** 해요(ui-plan §4-5에서 한 줄이 잘린 적 있음).

| 파일 → 표 | 칸 | 뜻 | 줄 수 |
|---|---|---|---|
| `day_phases.csv` → `DT_DayPhases` (`FDormPhaseRow`) | Order · Label · Clock · Objective · bNight | 하루 시간대. 지금 morning 08:00 · day 13:00 · rollcall 22:30 · patrol 01:00(밤) · dawn 05:00(밤) | 5 |
| `interactables.csv` → `DT_Interactables` (`FDormInteractableRow`) | Prompt · ActivePhase · bAdvancesPhase · Message · InactiveMessage | E로 쓰는 물건. desk · broken_lamp · roll_book · patrol_check · bed(각 시간대 넘김) · room_door(안 넘김) | 6 |
| `phone_messages.csv` → `DT_PhoneMessages` (`FDormPhoneMsgRow`) | Day · Phase · From · Text · bUnknown | 그 날·시간대에 오는 휴대폰 알림 | 4 |
| `patrol_checks.csv` → `DT_PatrolChecks` (`FDormPatrolCheckRow`) | Order · Text | 밤 순찰 점검표 항목(표시만) | 5 |
| `barks.csv` → `DT_Barks` (`FDormBarkRow`) | Cast · When(day/night/빈칸) · Expression · Text | 공간 말풍선 짧은 말 (6명 × 낮 2·밤 1) | 18 |
| `bark_replies.csv` → `DT_BarkReplies` (`FDormBarkReplyRow`) | Bark · Order · Anchor(self / cast:키 / tag:태그) · Text · Expression · Response · Affinity | 짧은 말에 하는 대답 | 13 |
| `dialogue.csv` → `DT_Dialogue` (`FDormDialogueRow`) | Cast · Node · Order · Kind(line/choice) · Expression · Text · Struck · Goto · Affinity | 긴 대화. 말 걸면 Node `start`. 지금 6명 시험 대사 + 선택지 | 30 |
| `props.csv` (DataTable 아님 — Python이 직접 읽음) | cell · label · src(fur/ext/mq/…) · asset · parts · x · y · z · yaw · s · h · snap · on · tint · life · note · fit · wall · zs · var | 칸 키트 가구 배치. x·y는 식(`W`·`D`) 가능 · `var` = 방마다 배치 A/B | 113 |

- 캐릭터 키(Cast)는 카드 그림 이름 `card_<key>_front`에서 와요: `hachi`(팔척) · `jangsan`(장산범) · `backmouth`(눈 많은 아이, 옛 뒤통수 입 — 대화창 이름 "후타바") · `potoo`(쏙독새) · `angler`(초롱아귀, 이름 "루미") · `jiangshi`(강시).
- 없는 표: 기숙생 명부·일정, 이상현상, 수칙, 업무(tech-plan §3이 계획한 것).

### 3-5. `tools/` (편집기 밖)

| 폴더 | 내용 |
|---|---|
| `tools/dev/` | `make_cast_cards.py`(그림 → 카드 PNG, rembg isnet-anime, `--faces`) · `make_paper_cards.py` · `building_plan.py`(1·2층 평면 숫자 원본 — `build_dorm_blockout.py`와 같게 유지) · `building_shapes.py` · `cast_rooms.py` · `room_layout_plan.py`(1층 배치도) · `kv_mock*.py`·`fx2d_mock.py`·`make_signature_mock_tex.py`·`make_turnaround_cutouts.py`(옛 2D 시안) |
| `tools/look/` | `clean_albedo.py`(스캔 텍스처 때 빼기) · `make_plaster.py`·`plaster_tone.py`(회벽) · `make_room_paper.py`(방 종이 그림 직접 그림) · `ext_retex.py`(외부 모델 텍스처 다시 칠하기) · `look_metrics.py`(스샷 밝기 재기) · `make_lut.py`·`make_macro_noise.py` · `make_ue_guides.py`·`make_guides.py`·`make_viewer.py` · `run_comfy_*.py`·`run_cpu_looks.py`(ComfyUI 룩 탐색) · `look_spaces.gd`(옛 Godot) · `guides/` |
| `tools/audio/` | `make_ambience.py`(합성 환경음) · `make_day_room.py` · `slice_steps.py`(발소리 자르기, 지금 `--hall`) · `slice_flicker.py` · `slice_flash.py` · `compose_day_theme.py`·`compose_night.py`(악보 코드 → FluidSynth) · `make_music_variants.py` · `make_steps.py`(합성 발소리, [폐기·대체]) |
| `tools/art/` | 공포 단계 카드 만들기: `card_stage_backmouth.py`·`card_stage_jangsan.py`·`card_black_*.py` + json 설정 |
| `tools/char/` | 3D 마네킹(중단 후보) Blender·그림 도구 22개 · `charakuru_*` |
| `tools/ui/` | `tone_mock/`·`exp_mock/` UI 시안 HTML(+ `render.py`) |

- 실행 규칙: `python -I tools/...`(CLAUDE.md 예시 그대로). Blender 도구는 `blender -b --python …`.

---

## 4. 알려진 버그·기술 문제

### 4-1. 실행·확인 함정 (CLAUDE.md 「실행·확인」 + 문서)

| 문제 | 증상 | 대응 | 출처 |
|---|---|---|---|
| 열린 편집기가 빌드를 막음 | Live Coding이 C++ 빌드를 막음 | 빌드 전에 편집기를 닫음 | CLAUDE.md |
| **게임 창이 열려 있으면 맵 저장이 조용히 실패** | `Error moving file` | 다시 짓기 전에 `walk.bat` 창을 닫음 | CLAUDE.md |
| 스크린샷은 편집기 창이 앞에 있어야 저장 | 뒤에 깔리면 `HighResShot`이 빠짐 | PowerShell `WScript.Shell.AppActivate(<pid>)`를 몇 초마다 · 화면 잠금이면 `DORM_SHOT_MODE=capture`+`DORM_SHOT_CAP_EV=1.5` | CLAUDE.md |
| capture 찍기는 그늘 면이 새까맣게 나옴 | 냉동고·세탁기 앞면 검정(편집기 화면에선 멀쩡) | `DORM_SHOT_MODE=viewport`로 다시 찍어 확인 | CLAUDE.md(12-02) |
| SceneCapture는 Lumen 간접광·안개가 덜 나옴 | 밝기 재기에 못 씀 | 밝기는 게임 창(`look_shots.py`)으로 | look §15-12·§15-17 |
| 게임 창이 뒤로 가면 멈춤/소리 0 | 찍기·녹음 실패 | `t.IdleWhenNotForeground 0` · `"-ini:Engine:[Audio]:UnfocusedVolumeMultiplier=1.0"` | CLAUDE.md |
| **스크린샷 폴더를 다른 채팅 편집기와 같이 씀** | 12-02 파일 섞임 | 찍기 전 파일을 옮기지 말고 새로 생긴 것만 가져감 | CLAUDE.md |
| Git Bash 경로 변환 | `/Game/...`가 바뀜 · 편집기가 프로젝트를 못 찾고 메시지 창에서 멈춤 | `MSYS_NO_PATHCONV=1` + uproject·스크립트 경로를 `cygpath -m`으로 | CLAUDE.md |
| 짓기 스크립트 안에서 바로 선 쏘기 | 스캔 모델(나나이트) 충돌이 몇 초 뒤에 생겨 다 통과함 | 두 단계 짓기(②는 `-ExecCmds`) | finish_hq_slice.py 주석 · look §15-16 |
| 고정(Stationary) 빛 반경 | `set_attenuation_radius`가 안 먹음 → 145개가 기본 10 m로 남음 | `set_editor_property("attenuation_radius", …)` | CLAUDE.md · tech-plan §6 12-03 |
| 메시 속성을 바꿔도 더럽힘 표시가 안 됨 | 저장 안 됨 | `save_loaded_asset(sm, False)` | 같음 |
| SM5에선 Lumen이 안 돎 | 로그 `raytracing="0"` | SM6로 바꿈(12-01) · 비교 `-sm5` | `DefaultEngine.ini` 주석 |
| Python 이름 | Kismet 라이브러리 접두어 빠짐(`unreal.MaterialLibrary`) · `LevelEditorPlaySettings`는 Python에 없음 | — | CLAUDE.md |
| 편집기 플레이 120 fps 상한 | fps 값이 실제와 다름 | 실제 fps는 패키징 빌드로 | CLAUDE.md |
| 게임 창에서 바꾼 sg(품질 단계)가 남음 | `Saved/Config/WindowsEditor/GameUserSettings.ini`에 저장 | 시험 뒤 3으로 되돌림 | CLAUDE.md |
| 한글 소스 파일 | MSVC가 깨짐 | UTF-8 BOM으로 저장 | CLAUDE.md |
| CSV 쉼표 | 한 줄이 잘려 빠짐 | 글을 큰따옴표로 | ui-plan §4-5 |

### 4-2. 화면·카드 문제

| 문제 | 원인 · 처리 | 상태 | 출처 |
|---|---|---|---|
| 움직일 때 카드가 뿌옇게 번짐 | ① 재질만으로 돌려 TSR이 속도를 모름 → 플레이 중 C++가 판을 돌림 + `r.Velocity.EnableVertexDeformation=1` ② 카메라 위치로 바뀌는 WPO → 플레이에선 끔 ③ 숨쉬기(매 프레임 조금씩 움직임) → `BreathAmount=0` ④ 화면 해상도 자동 낮춤 → 100% 고정 | 고침. 사용자 재확인 [확인 필요] | tech-plan §5-5-5 · 커밋 `9ec7e9c`·`e1a8bf5`·`05b9874` · `DefaultEngine.ini` |
| 카드에 매 틱 재질 값·WPO 움직임 금지 | TSR이 끌거나 뿌옇게 함 | 규칙: 움직임은 C++ 부품 변환으로 · `TalkGlow`도 다 닿으면 재질 값을 안 바꿈 | CLAUDE.md · tech-plan §6 12-02 |
| 외부 glb 재질이 통째로 반투명(BLEND) | 벽이 비침(정수기 12-01, 세탁기·전자레인지 12-02) | 불투명으로 바꿈. 새 모델은 조각별로 따로 세워 확인 | CLAUDE.md · hq-slice-assets §7 |
| 면 겹침 지지직 | 계단 구멍 둘레·창구 등 | 면을 떼어 놓음(구멍 2 cm 넓힘) | building-layout §30·§29 |
| 벽 가장자리 빛 지지직(그림자 맵 넘침) | 빛이 많아 가상 그림자 페이지·픽셀당 빛 부족, 화면 노란 경고 | `MaxPhysicalPages=8192`·`MaxLightsPerPixel=32` + 빛 반경 상한 | `DefaultEngine.ini` · building-layout §29·§30 |
| 시작 몇 초 "Non-Nanite Marking Job Queue overflow" | 개발 빌드 알림 | 정식 빌드엔 안 보인다고 기록 | building-layout §30 |
| 자판기에 실제 상표 | 음료 견본·옆 간판 | 다시 칠하기 [확인 필요] | `ext_props.py` 주석 · building-layout §30 |
| Megaplants 벚나무가 가지만 보임 | 잎 인스턴스 설정 | 여름으로 바꿀 때 활엽수로 대체 | hq-slice-assets §5 · `dev/apply_season.py` |
| 카드가 겹쳐 서 있으면 말풍선이 뒤 카드와 겹침 | — | 남음 | ui-plan §4-5 |
| Slate 글자 줄 긋기(StrikeBrush) 선이 안 나옴 | — | 선을 겹쳐 그려 우회 | ui-plan §4-6 |
| 비디오 메모리 예산 초과 경고 | 2026-12-02 UI 채팅이 편집기 플레이(HQ_Slice) 화면 찍기에서 직접 봄: 화면 위 붉은 글 "Video memory has been exhausted (24~69 MB over budget)". 문서·커밋엔 기록 없음 | 관찰됨 · 원인·패키징에서도 나는지 미확인 | 06-materials·이 인수인계 작성 채팅 |

### 4-3. 성능

| 측정 | 값 | 조건 | 출처 |
|---|---|---|---|
| HQ_Slice 패키징 빌드(Development) | 낮 36 fps(28.0 ms, GPU 21.6 · **렌더 스레드 27.9 ms**) · 밤 44 fps | 1600×900, 다른 채팅 ComfyUI가 GPU 100% 쓰는 중이라 GPU 값 부풀었을 수 있음 | look §15-20 · 커밋 `3d97bd9` |
| Dorm12 편집기 게임 창 | 낮 26~46 → **46~71** · 밤 65~92 (`perf_pass.py` 뒤) | 편집기 -game, 1600×900 | tech-plan §6 12-03 |
| Dorm12 패키징 fps | **없음** | — | review §5-6 |
| 병목 | 렌더 스레드(물체 수) · 그림자 빛 겹침(그림자 끄면 fps 두 배) | 배경 8단계 할 일 | bg-roadmap 8 · tech-plan §6 12-03 |

- 목표 PC 사양·목표 fps는 정하지 않았어요(bg-roadmap 8).

### 4-4. 저장소·재현성 문제

- **외부 에셋이 git에 없어요.** `HQ_Slice`·`Kit_Test`·`Floor2`·`Dorm12`는 다시 받기 전엔 제대로 안 열려요(§6).
- **맵마다 판이 달라요.** `Floor2`·`Kit_Test`는 예전 판, `HQ_Slice`는 덧붙이기만 했어요(building-layout §30, review §5-6).
- **LFS 규칙이 CLAUDE.md와 달라요.** CLAUDE.md는 "큰 그림·소리도 LFS"라고 하지만 `.gitattributes`는 `*.uasset`·`*.umap`만 LFS예요. `png`·`jpg`·`wav`·`glb`는 `binary`로 일반 git에 들어가요(`assets/` 약 360MB). GitHub LFS 한도는 [확인 필요](tech-plan §5-6).
- **커밋 안 된 작업(다른 세션 것, 건드리지 않음):** 2026-12-14 기준 `git status` — `DormHorror/Content/Audio/SW_*.uasset` 31개 수정 · `DormHorror/Content/HQ/Bevel/SM_Bev_*.uasset` 31개 새 파일 · `assets/art_src/char3d/mannequin_charakuru_20261126/tripo_io` 새 폴더. 누가 왜 바꿨는지는 미확인이에요.
- `DefaultEngine.ini`에 엔진이 넣은 것으로 보이는 Android File Server 설정(`SecurityToken` 포함)이 있어요. 게임과 관계없어 보여요. 출처는 미확인이에요.
- `Saved/`가 git 제외라 검사 결과(`Saved/audit_*.json`)·스크린샷·소리 원본(`Saved/AudioSrc/`)·FluidSynth(`Saved/AudioTools/`)은 다른 PC에 없어요.

---

## 5. 실행·테스트 방법

경로는 저장소 루트 기준이에요. `UnrealEditor.exe` = `C:/Program Files/Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe`.

### 5-1. C++ 빌드 (편집기를 닫고)

```
"C:/Program Files/Epic Games/UE_5.8/Engine/Build/BatchFiles/Build.bat" DormHorrorEditor Win64 Development -Project=<절대경로>/DormHorror.uproject -WaitMutex
```

### 5-2. 처음 세팅 순서 (새 PC)

1. `git clone` + `git lfs pull`.
2. C++ 빌드(§5-1).
3. 입력 자산·데이터 표·시험 복도: `UnrealEditor.exe DormHorror/DormHorror.uproject -ExecutePythonScript=DormHorror/Scripts/build_test_corridor.py -unattended`
4. 룩: `-ExecutePythonScript=DormHorror/Scripts/build_look.py` · 키트: `-ExecutePythonScript=DormHorror/Scripts/build_kit.py`
5. 외부 에셋 받기·가져오기(§6-2).
6. 맵 짓기(§5-3).

- CSV를 고치면 3번(`build_test_corridor.py`)을 다시 돌려야 DataTable이 바뀌어요.

### 5-3. 맵 짓기 (두 단계 + 검사)

| 맵 | ① 짓기 | ② 마무리(`-ExecCmds`) |
|---|---|---|
| 회색 상자 | `-ExecutePythonScript=DormHorror/Scripts/build_dorm_blockout.py -unattended` (`DORM_KIT_STYLE`, `DORM_LOOK=toon\|gray`) | 없음 · 찍기·계단 걷기 `-ExecCmds="py DormHorror/Scripts/dev/shoot_blockout.py"` |
| 고퀄 한 칸 | `DORM_PH_DIR=<폴리헤이븐 폴더> -ExecutePythonScript=DormHorror/Scripts/build_hq_slice.py` | `-ExecCmds="py DormHorror/Scripts/finish_hq_slice.py"` → `Saved/audit_HQ_Slice.json` |
| 칸 키트 | `-ExecutePythonScript=DormHorror/Scripts/build_kit_test.py` | `-ExecCmds="py DormHorror/Scripts/finish_kit_test.py"` |
| 2층 | `-ExecutePythonScript=DormHorror/Scripts/build_floor2.py` | `-ExecCmds="py DormHorror/Scripts/finish_floor2.py"` → `Saved/audit_Floor2.json` |
| **1·2층(데모)** | `-ExecutePythonScript=DormHorror/Scripts/build_dorm.py` | `-ExecCmds="py DormHorror/Scripts/finish_dorm.py"` (끝에 `perf_pass.py`) |
| 방 비교 | `-ExecutePythonScript=DormHorror/Scripts/build_room_variants.py` | 없음 |

- HQ_Slice 짓기 환경 변수(CLAUDE.md): `DORM_HQ_CARDS`·`DORM_HQ_DECOR`·`DORM_HQ_SPACES`·`DORM_HQ_SR=0|1|2`(2는 `DORM_HQ_CLEAN_DIR`·`DORM_HQ_FLOOR_DIR` 필요)·`DORM_HQ_FINISH`(+`DORM_HQ_PLASTER_DIR`)·`DORM_HQ_RENO`·`DORM_HQ_PAL`·`DORM_HQ_SOFT`·`DORM_HQ_MOODS`·`DORM_HQ_QUALITY`·`DORM_HQ_Q_SKIP`. 칸 키트·2층·1·2층도 같은 값을 써요.
- 고퀄 한 칸 넘기기 전 확인(look §15-16): ① 짓기 ② 마무리·검사 ③ 걸린 것 가까이 찍기(`DORM_AUDIT_WATCH=<라벨,…>` → json `view` → `shoot_level.py`) ④ `dev/walk_test.py` ⑤ 카드·움직임이면 게임 창 `-game -ExecCmds="py DormHorror/Scripts/dev/motion_card_test.py"`.
- 이미 지은 맵에 덧붙이기: 계절 `MSYS_NO_PATHCONV=1 DORM_SEASON_MAPS="/Game/Maps/…" -ExecutePythonScript=DormHorror/Scripts/dev/apply_season.py` · 형광관 `DORM_TUBE_MAPS="/Game/Maps/…" -ExecutePythonScript=DormHorror/Scripts/dev/add_fluo_tubes.py` · 카드만 `-ExecutePythonScript=DormHorror/Scripts/dev/replace_cards.py`.

### 5-4. 걸어 보기 (사람)

```
DormHorror/walk.bat            # 회색 상자 Dorm_Blockout
DormHorror/walk.bat HQ_Slice   # 고퀄 한 칸 + 카드 6명 (대화·폰·말풍선 확인 장소)
DormHorror/walk.bat Dorm12     # 1·2층 (사감실에서 시작)
DormHorror/walk.bat Floor2
```

- 내용: `UnrealEditor.exe <uproject> /Game/Maps/<이름> -game -windowed -ResX=1600 -ResY=900`. 닫기 Alt+F4.
- 콘솔(~): `DormMood day|night|liminal|auto`.
- 시간대 넘기기는 진행 물건이 있는 `TestCorridor`·`Dorm_Blockout`에서만 돼요.

### 5-5. 자동 확인 (편집기 열린 채)

| 확인 | 명령 |
|---|---|
| 배치 검사 | `DORM_AUDIT_LEVEL=/Game/Maps/Kit_Test -ExecCmds="py DormHorror/Scripts/dev/audit_level.py"` |
| 걷기 시험 | `-ExecCmds="py DormHorror/Scripts/dev/walk_test.py"` (다른 맵 `DORM_WALK_LEVEL=…` · 경로 `DORM_WALK_ROUTES="이름:x,y,z,yaw,초,z>230;…"`) |
| 맵 찍기 | `-ExecCmds="py DormHorror/Scripts/dev/shoot_level.py"` (`DORM_SHOT_LEVEL`·`DORM_SHOT_VIEWS`…) |
| 룩 밝기 | `-game -ExecCmds="t.IdleWhenNotForeground 0,py DormHorror/Scripts/dev/look_shots.py"` → `python -I tools/look/look_metrics.py <Saved/Screenshots/WindowsEditor> <로그> --sheet <jpg>` (낮 목표: 중앙값 L* 50~60 · 공간 차 8 이하 · 뭉개짐 3% 이하 · 바닥 L* 3 이상) |
| 카드 | `shoot_cards_play.py` · `shoot_cards_4view.py` · `shoot_cards_faces.py` · `measure_card_glow.py` |
| UI | `shoot_talk.py` · `shoot_phone.py` · `shoot_bark.py` · `shoot_choice.py` (편집기 창을 앞에) |
| 회색 상자 | `shoot_play.py`(시험 복도) · `shoot_guides.py` · `shoot_light.py` |

- 결과 위치: `DormHorror/Saved/Screenshots/WindowsEditor/` + 로그 태그(`[DormShot]`·`[DormWalk]`·`[DormAudit]`·`[DormLook]` 등).
- `Shot showui` = UI 포함, `HighResShot` = UI 빠짐.
- 소리 확인 = 게임 중 출력 녹음(`unreal.AudioMixerLibrary.start/stop_recording_output`)을 분석(CLAUDE.md).

### 5-6. 패키징 fps 재기 (look §15-20)

- `RunUAT BuildCookRun -map=/Game/Maps/HQ_Slice` → `DormHorror/Saved/StagedBuilds/Windows/DormHorror.exe`
- 재기: `-csvCaptureFrames=900 -csvExitOnCompletion "-ExecCmds=t.MaxFPS 0,r.VSync 0,DormMood day"` → `Saved/Profiling/CSV`
- 쿠킹 약 6분(HQ_Slice만). 정확한 RunUAT 전체 인자는 문서에 없어요(미확인).

### 5-7. 확인 원칙

- 정지 화면 확인은 "관찰"이에요. 조작감·재미·무서움은 사용자가 해 봐야 완료예요(CLAUDE.md).
- 넘기기 전에 원인을 확인하고, 자동 검사·가까이 찍기로 직접 봐요(사용자 메모리 「넘기기 전 원인 확인·직접 검증」).

---

## 6. 외부 에셋과 라이선스

### 6-1. 무엇을 쓰나

| 종류 | 출처·라이선스 | git | 목록 |
|---|---|---|---|
| Megascans(Urban Japanese School 23개 · 표면 10 · 데칼 7 · 사무기기 24 · 건물 모듈 19 · 형광등 · 생활 소품 12) | Fab Standard(개인) · AI 허용 · 표기 의무 없음 | **제외** `Content/Ext/` | `docs/CREDITS.md` · hq-slice-assets §2·§5·§6 |
| Modern Japanese Furniture Pack (Nimikko) | Fab 개인 · **NoAI**(가구 보이는 화면을 AI에 넣지 않음) | 제외 `Content/JapaneseFurniture_Modern/` | 같음 |
| Cicitoon Japanese-style Room | Fab 개인 · 5.5판을 5.8에 · HQ_Slice가 잔디·식물·돌을 씀 | 제외 `Content/JapaneseStyleRoom/` | hq-slice-assets §5 |
| Megaplants Yoshino Cherry · KCISA 한국 전통 문양 데칼 | Fab | 제외 `Megaplant_Library/`·`KTP_Decal/` | 같음 |
| Sketchfab 모델 약 50개 | **CC BY 4.0 — 크레딧 표기 의무** | 제외 `Content/Ext/Models/sf_*` | `docs/CREDITS.md` 표 |
| Poly Haven 모델·표면·HDRI | CC0 | 제외 | 같음 |
| Kenney Furniture Kit · KayKit · Interiors A | CC0 | 제외 `Content/Ext/Toon` | 같음 |
| 소리(발소리·깜빡임·철컥·낮 방) | Freesound **CC0** | 추적 `assets/audio/` | `assets/audio/SOURCES.md` |
| 환경음·음악 | 직접 합성·작곡(FluidSynth LGPL + GeneralUser GS 사운드폰트 "상업 음악 제작 제한 없이") | 추적 | 같음 |
| 방 종이 그림 | 직접 그림(`tools/look/make_room_paper.py`) | 추적 | hq_decor.py 주석 |
| 캐릭터 그림 | 아트 채팅이 만든 그림(원본은 MyGodotGame 저장소 `assets/art_src/dorm/`, 약 1.6GB) → 카드 | 카드만 추적 | CLAUDE.md 「아트 자료」 |

- 권리 규칙: Fab "NoAI" 상품을 AI 입력에 넣지 않음 · Hunyuan3D 안 씀 · Tripo 무료판 결과물은 상업 불가(시험용) (CLAUDE.md, art-bible §5).
- Fab 개인 라이선스는 연 매출·투자 10만 달러 이하용이에요(hq-slice-assets §2).
- 자판기 실제 상표 다시 칠하기, CC-BY 한 줄씩 대조는 아직이에요(review §5-6·§9).

### 6-2. 다시 받는 법 (git 제외분)

`docs/plan/hq-slice-assets.md` §3·§5~§8이 원본이에요. 요약:

1. Fab: fab.com 로그인 → "Add to My Library"(처음 EULA 동의 — 사용자가 해야 함).
2. 가구 팩·Cicitoon·Megaplants·KTP: Epic 런처 → 팹 라이브러리 → "프로젝트에 추가"(Cicitoon은 버전 5.5). 런처가 프로젝트를 못 찾으면 `문서\Unreal Projects\DormHorror` 접합(junction).
3. Megascans: `*_high.glb`(일부 `_mid.glb`) → `DORM_MQ_DIR=<폴더> -ExecutePythonScript=DormHorror/Scripts/import_megascans.py` 또는 `import_ext_assets.py`(`DORM_EXT_MQ`).
4. Poly Haven: 2k jpg·glTF → `DORM_PH_DIR`(짓기) · `DORM_EXT_PH`(가져오기).
5. Sketchfab: 로그인 브라우저에서 받기(서명 링크 약 5분, 빨리 부르면 429) → `sf_<이름>.glb` → `DORM_EXT_SF=<폴더> import_ext_assets.py`. 다시 칠하기 `python -I tools/look/ext_retex.py <폴더>` 먼저.
6. 카툰 키트: `DORM_TOON_DIR=<풀어 둔 폴더> -ExecutePythonScript=DormHorror/Scripts/import_toon_kits.py`.
7. 반실사 정리 텍스처: `export_textures.py` → `tools/look/clean_albedo.py --strength 2` → (`plaster_tone.py`) → `DORM_HQ_CLEAN_DIR` · 회벽 `make_plaster.py` → `DORM_HQ_PLASTER_DIR` · 바닥 `DORM_HQ_FLOOR_DIR`(Poly Haven laminate_floor_02).

- 받기·설치·약관 동의는 사용자 승인이 필요해요(CLAUDE.md, pc-setup §3).
- 전체 크기: hq-slice-assets는 약 2.4GB(11-29 기준), review-20261207은 약 9GB로 적었어요. 2026-12-14에 이 PC에서 재니 git 제외 폴더 합계 약 9 GB예요(06-materials §3).

### 6-3. `.gitignore`·LFS

- `.gitignore`: `DormHorror/Binaries/`·`Intermediate/`·`Saved/`·`DerivedDataCache/`·`.vs/`·`*.sln`·`*.slnx`·`.vsconfig` · 외부 에셋 5폴더 + `Japanese_Furniture.png` · `__pycache__/` · `Content/Maps/Dev_*.umap` · `Build/Windows/FileOpenOrder/` · `.godot/`·`*.tmp`·`.screenshots/`·`/build/`.
- `.gitattributes`: `* text=auto eol=lf` · `*.png`·`*.jpg`·`*.glb`·`*.vrm`·`*.wav`·`*.ogg` = binary(LFS 아님) · **`*.uasset`·`*.umap` = LFS** · `*.bat` = CRLF.
- LFS 파일 704개(`git lfs ls-files`).

### 6-4. 글꼴

- 후보: **Pretendard**(SIL OFL 1.1, UI 톤 C 안의 글꼴) · Noto Sans KR · 도현·주아(Google Fonts판) 등(free-assets §2-5, ui-plan §3).
- **엔진에는 아직 안 넣었어요.** Slate가 엔진 기본 글꼴(`FCoreStyle::GetDefaultFontStyle`)을 써요(`DormBark.cpp` 등, ui-plan §4-4).

---

## 7. 채팅(세션)별 역할 나누기 (문서 기준)

| 채팅 | 맡은 것 | 시작 | 출처 |
|---|---|---|---|
| 기본(기획·회색 상자 판) | 기획·게임 규칙·C++ 뼈대(11-28) | 11-25 | `docs/new-chat-start.md` · tech-plan §5-6 |
| **배경 채팅** | 건물·공간·빛·재질·소품·바깥·이상현상 자리·성능 · 맵 짓기는 이 채팅만 | 11-29~ | `docs/plan/bg-roadmap-20261201.md` 머리말 · tech-plan §6 11-29 |
| **사운드 채팅** (dorm-sound) | 환경음·음악·발소리·깜빡임 소리 · 언리얼을 쓸 땐 먼저 알림 · 맵은 안 지음 | 12-01~ | STATUS 00 · `docs/plan/sound-plan.md` §0 |
| **UI 채팅** | 톤·UI 장치·휴대폰·말풍선·대화 화면(12-02부터 대화도) | 12-01~ | STATUS 00(UI) · `docs/plan/ui-plan.md` §5 |
| **아트 채팅** | 캐릭터 디자인·그림(ComfyUI·GPT)·카드 그림·공포 단계 그림 · 처음엔 MyGodotGame 저장소에서 | 11-20~ | `docs/plan/art-chat-start.md` · tech-plan §5-5-5 |

- 같이 쓰는 것 때문에 생긴 문제: 같은 편집기·스크린샷 폴더(12-02 섞임·저장 실패) · HQ_Slice는 다른 채팅이 손봐서 통째 다시 짓지 않음 · 커밋 안 된 파일이 남음(review §5-6, §4-4).
- 하루 끝 규칙: STATUS "최근 완료"(10줄)·"다음 할 일" 갱신 → 결정은 해당 문서에 → 커밋 → 현재 브랜치에 push(CLAUDE.md).

---

## 8. 정할 수 없었던 것 (미확인)

- 지금 코드가 빌드되는지, 맵이 열리는지(편집기·빌드를 돌리지 않음).
- 커밋 안 된 소리 자산 31개·모서리 메시 31개를 어느 채팅이 왜 바꿨는지.
- "비디오 메모리 예산 초과" 경고의 원인(12-02 편집기 플레이에서 관찰됨).
- GitHub LFS 한도.
- 패키징 명령 전체 인자, Dorm12 패키징 fps.
- 프로젝트에 게임용 블루프린트 자산이 있는지(C++ 클래스를 직접 쓰는 것으로 보임).
