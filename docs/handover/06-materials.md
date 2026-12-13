# 06. 인수인계 자료 목록

_작성: 2026-12-14 (Claude Code, 인수인계용). 이 파일은 저장소를 직접 살펴 만든 목록이다. 내용(기획·결정)은 01~05 파일에 있다._

결론부터:
- **기획·결정의 원본은 저장소 `docs/`에 다 있다.** 대화 기록은 저장소에 없다. 대화에서 정한 것은 그때그때 문서·커밋 메시지에 옮겨 적는 방식으로 일해 왔다.
- **git으로 안 넘어가는 것이 크다.** 외부 에셋 약 9 GB(구매·무료 다운로드, 재배포 불가)와 캐릭터 그림 원본 약 4.9 GB(다른 저장소)는 따로 옮기거나 다시 받아야 한다.
- **커밋 안 된 로컬 변경이 있다**(2026-12-14 기준, 다른 채팅 작업분). 아래 §4.

---

## 1. 저장소

| 이름 | 위치 | 원격 | 내용 |
|---|---|---|---|
| **dorm-horror** (이 게임) | `C:\Users\leeji\Projects\dorm-horror` | `https://github.com/leejihoun12z-tech/dorm-horror.git` · 브랜치 `main` | Unreal 5.8 프로젝트 + 기획 문서 + 데이터 표 + 도구. 커밋 521개(2026-11-25 ~ 2026-12-08) |
| **MyGodotGame-newgame** (아트 원본) | `C:\Users\leeji\Projects\MyGodotGame-newgame` | `https://github.com/leejihoun12z-tech/MyGodotGame.git` · 브랜치 `ccr-56241330-174p8p` | 원래 던전 게임 저장소. 이 게임 기획이 처음 시작된 곳(`docs/new-game/`). **캐릭터 그림 원본 `assets/art_src/dorm/`(약 4.9 GB, 폴더 105개)** 와 아트 채팅의 문서 미러 |
| MyGodotGame | `C:\Users\leeji\Projects\MyGodotGame` | (같은 원격, 다른 작업 사본) | 던전 게임(별개 프로젝트). 이 게임과 상관없음 |
| dorm-engine-test | `C:\Users\leeji\Projects\dorm-engine-test` | 미확인 | 엔진 고르기 때 만든 시험 프로젝트(Unity `DormLookUnity` · Unreal `DormLookUnreal`). 기록 `docs/plan/engine-test-corridor.md` |

- CLAUDE.md는 원본 그림 크기를 "약 1.6GB"로 적었지만 2026-12-14에 잰 `MyGodotGame-newgame/assets/art_src/dorm`은 **4.9 GB**다(그 뒤로 그림이 늘어남).
- 아트 채팅은 `MyGodotGame-newgame`에서 일하면서 문서를 `docs/new-game/`에 미러했다. dorm-horror의 `docs/plan/`과 같은 이름 파일이 많다. **기준은 dorm-horror `docs/plan/`이다**(`MyGodotGame-newgame/docs/new-game/dorm-horror-plan.md` 머리말: "2026-11-25 이사함 … 기획 문서는 그쪽 `docs/plan/`이 기준이고, 이 폴더는 이사 전 기록"). 다만 아트 채팅은 그 뒤에도 `docs/new-game/`에 미러를 이어 썼고, 일부 아트 문서(`next-art-prep-20261202.md` 등)는 "두 저장소 같음"이라고 적혀 있지만 **`art-bible.md`는 두 사본이 서로 다르다**(11-29 작가 태그 결정은 아트 채팅 사본에만 있음 — 02-cast-art.md). 아트 문서는 두 사본을 비교해 볼 것.

---

## 2. 저장소 안 자료 (git으로 넘어감)

### 2-1. 시작할 때 읽을 것
| 파일 | 역할 |
|---|---|
| `HANDOVER.md` (저장소 맨 위) | 이 인수인계 묶음의 목차 |
| `CLAUDE.md` | AI 작업 가이드: 작업 방식·엔진 규칙·**실행·확인 명령 전부**. Codex용 `AGENTS.md`로 옮겨 쓸 수 있음 |
| `docs/STATUS.md` | 지금 단계·다음 할 일·최근 완료(10줄). 매 작업 끝에 갱신해 왔음 |
| `docs/STATUS-history.md` | 최근 완료에서 밀려난 옛 기록 |
| `docs/new-chat-start.md` | 새 채팅 시작 안내 |
| `docs/pc-setup.md` | PC 준비 |
| `README.md` | 저장소 소개 |

### 2-2. 기획 문서 `docs/plan/` (75개 + 폴더 2개)
분야별로 묶음(파일 이름 끝 숫자 = 작성일 2026-MM-DD):

- **게임 전체**: `dorm-horror-plan.md`(전체 기획) · `game-flow.md`(하루 흐름·일차·장르 곡선) · `dorm-horror-concept.md`(컨셉·공포 연출·음악 방향) · `setting-bible.md`(세계관·다 정하지 않는 원칙) · `market-and-concepts.md` · `similar-games-analysis.md` · `horror-intensity-analysis-20261120.md` · `design-hooks-research-20261121.md` + `design-hooks-research/` · `concepts-user-20261120.md` · `vibe-board-20261127.md` · **`review-20261207.md`(전체 검토, 사용자 결정 대기 D1~D7)** · `fantasy-news-reporter.md`(별개 아이디어인지 01 참고)
- **구현 방식**: **`tech-plan.md`(엔진·구조·결정 기록 §6)** · `engine-test-corridor.md`
- **건물·배경**: `building-layout.md` · `bg-roadmap-20261201.md` · `look-exploration-20261127.md` · `env-style-direction.md` · `env-production-plan.md` · `hq-environment-plan.md` · `hq-slice-assets.md`(외부 에셋 받는 법) · `map-anomaly-and-quality.md` · `free-assets-20261129.md` · `model-wishlist-20261202.md` · `ref-anime-interiors-20261129.md` · `ref-stylized-realism-20261130.md` · `ref-toon-styles-20261130.md` · `ref-womens-dorm-20261129.md`
- **UI**: `ui-plan.md`
- **소리**: `sound-plan.md` · `ref-night-music.md`
- **캐릭터·아트**: `art-bible.md` · **`cast-horror-proposal-20261207.md`(출연진 메인 6명·공포 단계 — 최신)** · `cast-rooms.md` · `char-roster-20261203.md` · `next-art-prep-20261202.md` · `art-production-plan-20261201.md` · `art-chat-start.md` · `paper-puppet-production.md` · `main6-cards-20261130.md` · `main5-picks-20261127.md` · `main-cast-body-20261129.md` · `night-mutation-stages-20261126.md` · `night-mutation-cast-20261127.md` · `night-stage-illust-20261128.md` · `expr-process-review-20261201.md` · `keep-style-change-pose-20261201.md` · `ai-face-keep-plan.md` · `style-models-loras-20261120.md` · `subculture-model-research.md` · `artist-mix-candidates-20261129.md` · `stage1-design-v2-20261129.md`
- **캐릭터 옛 단계(기록용)**: `char-*` · `roster-*` · `redesign-27-20261125.md` · `occult-*` · `animal10-cards-20261125.md` · `final-occult-animal-list-20261125.md` · `full-candidates-20261128.md` · `scout-picks-20261126.md` · `cast-school-20261121.md` · `base-girl-20261125.md` · `backhead-mouth-20261125.md` · `cursedoll-hachishaku-20261125.md` · `inhuman-hair-plan-20261125.md` · `master-base-candidates.md` · `illust-2d-fx-20261128.md` · `unique-design-research/`
- **3D 캐릭터 시험(종이인형 방향으로 중단 후보)**: `char3d-pipeline.md` · `char3d-method-research-20261126.md` · `char3d-test-01-mannequin.md` · `ai-3d-pipeline.md`

### 2-3. 그림 `docs/plan/img/` (폴더 36개)
비교 시안·확인 스크린샷. 결정할 때 사용자에게 보여 준 그림이 여기 있다.
- 배경·룩: `look_*`, `light_moods_20261127`, `graybox_20261128`, `blockout_20261129`, `building_2026112*`·`building_2026120*`, `engine_test_20261128`, `vibe_20261127`, `kv_mock_20261127`
- 캐릭터: `cast6_20261207`, `horror_stage_20261207`(공포 단계 시안·카드 모음), `main5_20261127`, `deform_styles_20261127`, `mannequin_*`, `style3_test_20261127`
- 종이인형 빌보드: `billboard_mock_20261127`, `directional_mock_20261127`, `paper_puppet_*`, `signature_mock_20261127`, `night_glow_20261202`
- UI: `ui_tone_20261201`, `ui_exp_20261201`, `ui_exp2_20261201`, `ui_set_20261201`, `ui_bark_20261202`, `ui_talk_20261202`

### 2-4. 코드·데이터·자산
| 위치 | 내용 |
|---|---|
| `DormHorror/` | Unreal 프로젝트(`DormHorror.uproject`, `walk.bat`) |
| `DormHorror/Source/DormHorror/` | C++ 25개 파일(`DormHorror.Build.cs` 포함 · 게임 모드·플레이어·HUD·카드·휴대폰·말풍선·대화·하루 진행·깜빡임) — 04 참고 |
| `DormHorror/Scripts/` + `Scripts/dev/` | 편집기 Python: 맵 짓기·자산 가져오기·찍기·검사 |
| `DormHorror/Config/` | `DefaultGame.ini`(자산 경로·작업값 다수), `DefaultEngine.ini`(SM6·Lumen) |
| `DormHorror/Content/` | Unreal 자산(Git LFS). 로컬 9.0 GB 중 외부 에셋 폴더는 git 제외(§3) |
| `data/*.csv` (8개) | 내용 원본: `day_phases` · `interactables` · `props` · `phone_messages` · `patrol_checks` · `barks` · `bark_replies` · `dialogue` |
| `assets/` (359 MB) | `characters/cards/`(카드 PNG 108개) · `characters/mannequin*`(3D 시험) · `audio/`(음악·환경음·발소리 + `SOURCES.md`) · `textures/`(lut·macro·room_paper) · `art_src/char3d/` |
| `tools/` | `art`(공포 단계 카드 처리) · `audio`(작곡·소리 자르기) · `char`(3D 마네킹 시험) · `dev`(평면·카드 만들기) · `look`(룩 측정·텍스처 정리·ComfyUI 실행) · `ui`(UI HTML 시안 `tone_mock`·`exp_mock` + 찍기 스크립트) |
| `docs/CREDITS.md` · `assets/audio/SOURCES.md` | 외부 자료 출처·라이선스 |
| `docs/handover/` | 이 인수인계 묶음 |

---

## 3. 별도로 전달해야 하는 파일 (git에 없음)

| 무엇 | 위치(이 PC) | 크기 | 왜 git에 없나 | 넘기는 법 |
|---|---|---|---|---|
| 외부 에셋: Megascans·Fab 등 | `DormHorror/Content/Ext/` | 6.5 GB | 재배포 불가·용량 (`.gitignore`) | 같은 계정으로 다시 받기 — `docs/plan/hq-slice-assets.md`. **없으면 HQ_Slice·Kit_Test·Floor2·Dorm12 맵이 비어 보이거나 짓기 실패** |
| 외부 에셋: Japanese Style Room | `DormHorror/Content/JapaneseStyleRoom/` | 1.4 GB | 같음 | 같음 |
| 외부 에셋: KTP Decal | `DormHorror/Content/KTP_Decal/` | 504 MB | 같음 | 같음 |
| 외부 에셋: Megaplant Library | `DormHorror/Content/Megaplant_Library/` | 456 MB | 같음 | 같음 |
| 외부 에셋: Japanese Furniture Modern | `DormHorror/Content/JapaneseFurniture_Modern/` | 194 MB | 같음 | 같음 |
| Poly Haven 등 원본 폴더 | 맵 짓기 환경 변수 `DORM_PH_DIR`·`DORM_MQ_DIR`·`DORM_HQ_FLOOR_DIR`·`DORM_HQ_CLEAN_DIR`·`DORM_HQ_PLASTER_DIR`·`DORM_TOON_DIR`가 가리키는 폴더 | 미확인 | 내려받은 원본 | 실제 경로는 미확인 — 04의 실행 방법과 `hq-slice-assets.md` 참고 |
| 캐릭터 그림 원본 | `MyGodotGame-newgame/assets/art_src/dorm/` | 4.9 GB | 다른 저장소·용량 | 그 저장소째 넘기기(브랜치 `ccr-56241330-174p8p`) |
| 편집기 산출물 | `DormHorror/Saved/`(검사 json·스크린샷·로그), `Binaries/`, `Intermediate/`, `DerivedDataCache/` | — | 다시 만들 수 있음 | 안 넘겨도 됨(빌드하면 생김) |
| AI 메모 | `C:\Users\leeji\.claude\projects\C--Users-leeji-Projects-dorm-horror\memory\` (`MEMORY.md` · `korean-everywhere.md` · `verify-before-handoff.md`) | 작음 | Claude Code 전용 | 내용은 03의 "개발자 취향"에 옮겨 적음 |

---

## 4. 커밋 안 된 로컬 변경 (2026-12-14 `git status` 기준, 63개)

이 인수인계 작업과 상관없는, **다른 채팅이 하다 만 것**이다. 건드리지 않았다.
- `DormHorror/Content/Audio/SW_*.uasset` 31개 수정 — 소리 자산 다시 가져오기 흔적으로 보임(내용 미확인).
- `DormHorror/Content/HQ/Bevel/SM_Bev_*.uasset` 새 파일 여러 개 — 모서리 깎기 메시(`Scripts/hq_quality.py`가 만듦, look §15-20). 커밋할지 버릴지 미확인.
- 그 밖 목록은 `git status`로 확인할 것.

---

## 5. 접근하지 못해 확인할 수 없는 자료

| 무엇 | 왜 |
|---|---|
| 채팅 대화 원문(Claude Code 데스크톱 세션들: 기획·아트·배경·사운드·UI 채팅) | 저장소에 없음. 이 인수인계를 쓴 UI 채팅은 자기 대화만 안다. 다른 채팅의 결정은 문서·커밋 메시지에 남은 만큼만 반영 |
| ChatGPT(이미지 생성) 작업 기록·프롬프트 원문 | 저장소 밖. 일부 프롬프트·방식은 아트 문서에 요약돼 있음 |
| ComfyUI 작업 환경·모델 파일 | 이 PC 설정 — `style-models-loras-20261120.md`·`tools/look/run_comfy_*.py`에 단서만 |
| Fab·Megascans·Sketchfab·Freesound·OpenGameArt 계정과 구매 내역 | 계정 정보 없음. 받은 목록과 라이선스는 `docs/CREDITS.md`·`assets/audio/SOURCES.md` |
| Notion·Google Drive 등 외부 문서 | 이 게임 자료가 있는지 미확인(저장소에 링크 없음) |
| 판매 계획(가격·스토어 페이지·출시일) | 문서에서 찾은 것만 01에. 나머지 미확인 |
| `DormHorror/Saved/` 안의 사용자 걸어 보기 스크린샷 원본 | 사용자가 대화에 붙인 그림은 저장소에 없음(일부만 `docs/plan/img/`에 옮겨짐) |
