# 카툰 렌더링 스타일 더 찾기 (2026-11-30) [후보]

> 사용자: "카툰렌더링 스타일 더 찾아봐" + 유튜브 4개
> 조사만 했어요. 받기·설치·로그인·구매는 하지 않았어요.
> 앞 문서와 겹치는 건 링크만 걸어요: `ref-anime-interiors-20261129.md`(§3 방법, §4 에셋), `free-assets-20261129.md`(Fab 무료 750개).

## 0. 결론 먼저

1. **영상 4개는 카툰 렌더링 영상이 아니에요.** Megascans 무료화 2개, UE 무료 에셋 1개, 눈 효과 1개예요. 오히려 실사 쪽이에요.
2. **방이 낡은 실사처럼 보이는 원인은 셰이더가 아니라 스캔 에셋이에요.** 후처리를 바꿔도 크게 안 바뀌어요.
   - 무료 툰 셰이더 Toon Studio Lite 제작자도 "실사 에셋에서는 효과가 약하다"고 적었어요.
   - 그래서 **에셋을 평면색·로우폴리 한 벌로 바꾸는 것**이 본체예요.
3. **추천 조합 1위 = 지금 셀 룩(S06+S31) 유지 + CC0 로우폴리 한 벌로 방·학교 공간 갈아 끼우기**예요(§4).
4. **밤 공포용 스타일 후보 = 망가 스크린톤·해칭 겹치기**예요. 무료 Concept Art Shader Pack으로 바로 시험할 수 있어요.
5. **규칙 주의 2개**
   - **Toon Studio Lite**: Fab 표시가 "AI 사용 불가(NoAI)"이면서 **"AI로 만듦: 예"**예요. 우리 규칙(AI로 만든 팩 안 씀)과 부딪혀요. 앞 문서(ref-anime-interiors §4-2)에는 이 표시가 빠져 있어요. [확인 필요]
   - **Quaternius**는 CC0가 아니에요. 자체 라이선스 QAL v1.0이에요(2026-08-28 갱신). 상업 사용은 되고 표기도 필요 없어요. 에셋만 따로 재배포하는 건 금지예요.

---

## 1. 영상 4개 요약

자막 전문은 읽지 않았어요. 페이지의 제목·설명·챕터만 봤어요.

| # | 영상 | 채널 · 날짜 · 길이 | 보여 주는 것 | 우리에게 |
|---|---|---|---|---|
| 1 | [이제 블렌더에서도 무료! 메가스캔 전면 무료화](https://www.youtube.com/watch?v=-BqAF2wC6Eo) | BBoDX GraphicArena · 2026-11-23 · 7:13 | Megascans 약 23,000개가 11-05부터 Fab에서 다시 무료예요. 상업 사용 가능. 이제 언리얼 밖(블렌더 등)에서도 써요. 에셋만 따로 재판매·재배포는 금지예요. Fab → "내 라이브러리에 추가" → 블렌더로 내보내기 과정이에요. | **카툰 아님.** 이미 받는 중이에요. 팁 하나: "예전에 받았어도 다시 라이브러리에 추가하라"고 해요. |
| 2 | [5 Free Assets for Unreal Engine You MUST HAVE!](https://www.youtube.com/watch?v=TYO7hvdk3v0) | Nico Linde · 2023-03-19 · 1:59 | 무료 에셋 5개: Megascans Trees·Spruce Forest, City Park Environment Collection, Epic Zen Garden, M5 VFX Fire and Flames(Niagara), Blueprints. 유료 추천 EasyFog. | **카툰 아님.** 2023년 영상이라 지금도 무료인지 확인이 필요해요. 쓸 곳은 창밖 공원 정도예요. |
| 3 | [Unlock Thousands of Free Assets in Unreal Engine](https://www.youtube.com/watch?v=YhJGuB5fCfU) | Boundless Entertainment · 2025-04-16 · 7:44 | Fab 플러그인 설치 → Quixel 에셋 찾기 → Quixel 환경 샘플 보기 → **Migrate로 다른 프로젝트에 옮기기** | **카툰 아님.** Migrate는 샘플 프로젝트에서 우리 프로젝트로 옮길 때 써요. |
| 4 | [4분 만에 끝내는 시네마틱 설경 (UE5 Easy Snow)](https://www.youtube.com/watch?v=6WSEo9KP3aU) | 세계관 설계자, 김예드 · 2025-12-29 · 3:39 | 유료 플러그인 [Easy Snow](https://www.fab.com/listings/4fda5b2e-c44d-4df5-b7e2-afb7f2d6ed35)(William Faucher, 23,347원, NoAI)로 눈 장면을 만들어요. 순서: 카메라 중심 최적화 → 바람·흩날림 → 충돌 → 난기류 → 쌓인 눈 재질 → 마스크로 실내·실외 나누기. 배경은 국가유산청(KHS)·한국문화정보원(KCISA) Fab 무료 에셋이에요. | **카툰 아님.** 겨울 밤 창밖 눈 연출 후보예요 [후보]. KHS Fab 에셋에는 "상업용이면 출처 표기"라는 안내가 있어요. 앞 문서의 "한국 공공 3D는 영리 금지"와 달라요. 받기 전에 규약 전문을 확인해야 해요 [확인 필요]. |

**정리**: 사용자가 원한 "카툰 스타일" 자료는 영상에 없어요. 아래 §2·§3은 따로 찾은 거예요.

---

## 2. 카툰 렌더링 스타일 후보

- 판단 기준: 낮 = 아늑한 애니, 밤 = 무서움. 손전등이 먹어야 해요. 수칙 종이 글자가 읽혀야 해요.
- **핵심 관찰: "카툰 느낌"의 대부분은 셰이더가 아니라 텍스처와 모양에서 나와요.** 그래서 어떤 스타일이든 에셋을 함께 바꿔야 해요.

| # | 스타일 | 한 줄 설명 | 대표작 | UE5에서 하는 법 | 비용 | 낮 | 밤 |
|---|---|---|---|---|---|---|---|
| 1 | **애니 배경 셀** (지금 S06+S31) | 3단 명암 + 외곽선 + 평면색 텍스처 | 블루 아카이브, 페르소나 3 리로드(UE) | 후처리(PP_Toon) + **평면색 텍스처** | 이미 됨 | 상 | 중 (손전등 따로 다듬어야 함) |
| 2 | **PBR 스타일화** | 셀은 약하게. 단순한 칠 + 장면별 LUT + 안개 | 원신, 명조(UE4 개조), 스타레일 | 재질 + LUT, 후처리는 약하게(우리 슬라이더 "중간") | 중 | 상 | **상** (실사 손전등 공포가 남음) |
| 3 | **그래픽 툰** | 평면색 + 굵은 선, 빛 번짐 막기 | 하이파이 러시(UE4) | 후처리 + 재질 + 데칼 라이트 | 중상 | 상 | 하 (너무 밝고 경쾌함) |
| 4 | **손그림 텍스처 툰** | 빛·그림자를 텍스처에 그려 넣음. 노멀맵 없음 | WoW류, 손그림 소품 팩 | 언릿에 가까운 재질 + 손그림 텍스처 | 높음 (텍스처를 다 다시 그림) | 상 | 중 (그려 넣은 빛과 손전등이 부딪힘) |
| 5 | **연필 손그림 공포** | 흑백 연필 그림을 3D에 그대로 입힘 | Mundaun (엔진 [미확인]) | 텍스처가 본체. 후처리는 종이 질감 정도 | 높음 | 하 | **상** |
| 6 | **망가 스크린톤·해칭** | 그림자를 망점·빗금으로 칠함 | 공포 만화(이토 준지류), 스파이더버스(망점) | 후처리: [Concept Art Shader Pack](https://www.fab.com/listings/af214474-9ba1-430f-9bdf-24010ab7673d)(무료), [망점 가이드](https://martinwiddowson.artstation.com/blog/Lzz01/improving-on-my-guide-for-screen-space-halftones). 또는 Substrate Toon의 디더 | 낮음~중 | 하 | **상** (이상현상 때만 켜기) |
| 7 | **페인터리(붓 자국)** | 쿠와하라 필터로 그림처럼 뭉갬 | 아케인, 지브리풍 UE 시연 | 후처리 [Kuwahara](https://github.com/noxtgm/kuwahara-filter)(CC0) + 외곽선 따로 | 낮음 | 중 | 중 |
| 8 | **뫼비우스 선** | 평면색 + 가는 잉크선, 그림자 거의 없음 | Sable (Unity) | 후처리 외곽선 + 언릿에 가까운 재질 | 중 | 중 | 하 |
| 9 | **1비트 디더** | 흑백 점만으로 그림 | Return of the Obra Dinn (Unity) | 후처리 ([튜토리얼](https://forums.unrealengine.com/t/community-tutorial-1-bit-dithering-post-process-shader-tutorial-easy-level/767864)) | 낮음 | 하 | 중 (회상·악몽 장면만) |
| 10 | **PSX 저해상도** | 로우폴리 + 낮은 해상도 + 정점 흔들림 | Fear the Spotlight, Crow Country | 후처리 + 재질 | 낮음 | 하 | 상 |
| 11 | **디오라마·인형의 집** | 과장된 비율, 장난감 같은 재질, 좁은 강한 빛 | 리틀 나이트메어(UE 4.13) | 모델링·빛이 본체. 후처리는 약간 | 중상 | 중 | **상** |
| 12 | (방법) **Substrate Toon BSDF** | 재질마다 명암 단계. Lumen 빛과 함께 동작. 외곽선은 따로 | UE 5.8 실험 기능 | 재질 (Toon Profile) | 중 | — | — |

스타일별 메모
- **1·2번이 낮의 바탕**이에요. 우리 슬라이더(실사↔셀)가 이미 1↔2 사이를 움직여요.
- **6번(스크린톤)은 종이인형 빌보드와 잘 붙어요.** "만화 속 공포"라는 우리만의 콘셉트가 될 수 있어요. 낮에는 끄고, 이상현상 때 화면 일부만 톤으로 바꾸는 식이에요.
- **11번(디오라마)도 종이인형극과 맞아요.** 리틀 나이트메어 미술감독은 옛 공포 영화와 애니 「아키라」를 참고했다고 밝혔어요([Epic 인터뷰](https://www.unrealengine.com/en-US/developer-interviews/how-little-nightmares-ii-plumbs-the-depths-of-adolescent-angst)).
- **7번(페인터리)은 1인칭 이동에 위험해요.** 움직일 때 뭉갬이 출렁여서 어지러울 수 있어요. 수칙 종이 글자도 뭉개져요. 정지 화면용이에요.
- **5번(연필)** 제작자는 "연필로 그리면 재질이 추상적이 돼서 공포에 맞는다"고 했어요([Shacknews](https://www.shacknews.com/article/119313/mundauns-creator-discusses-the-folklore-pencil-art-and-more)). 다만 텍스처를 전부 손으로 그려야 해요.
- **12번(Substrate Toon)**: 외곽선은 해 주지 않아요. 깊이·법선 외곽선 후처리를 그대로 써야 해요([설명 글](https://www.strayspark.studio/blog/substrate-toon-shader-ue5-8-tutorial)). 시험 계획은 ref-anime-interiors §5 그대로예요.

---

## 3. 무료(또는 거의 무료) 카툰·데포르메 에셋

표시
- **AI 열**: "허용" = AI 입력 가능(CC0·CC-BY 포함), "NoAI" = 게임에는 쓰되 ComfyUI 시안에 넣지 않음, "AI 생성" = 안 씀.
- itch.io의 "No generative AI was used" 표시는 "AI로 만들지 않음"이라는 뜻이에요. AI 입력 허용 여부와는 별개예요.
- ★ = 앞 문서에 없던 새 항목

### 3-1. 한 벌로 쓰기 좋은 팩 (일관성 우선)

| 이름 | 링크 | 라이선스 · 가격 | AI | 모양·텍스처 | 맞음 | 메모 |
|---|---|---|---|---|---|---|
| ★ **School Classrooms Asset Pack** (styloo) | [itch](https://styloo.itch.io/classroom-asset-pack) | **CC0** · 최소 $2.50 (세일, 원가 $5) | 허용 · AI로 안 만듦 | 로우폴리, FBX·GLTF·blend | **상** | 모듈 벽·바닥·창·문 + 방 7개(교실·컴퓨터실·**식당**·**교장실**·과학실·**화장실**·미술실). 식당·사감실·화장실에 바로 대응. 무료가 아니라서 결제는 사용자 승인 필요. 한 댓글에 "흰색뿐, UV 없음"이라는 지적이 있어요 → 우리 M_DormSurface로 칠하면 오히려 맞아요 [확인 필요] |
| ★ **Interiors A** (loafbrr) | [itch](https://loafbrr.itch.io/interiors-a) | **CC0** · 원하는 만큼(0원 가능) | 허용 · AI로 안 만듦 | 모듈 233개 + 문 9 + 계단 33, 1K·2K 텍스처, 6.7만 삼각형 | 중상 | 사무실·집 모듈 키트. 복도·계단·사감실 벽 키트로 좋아요 |
| **KayKit Furniture Bits** | [itch](https://kaylousberg.itch.io/furniture-bits) | **CC0** · 무료판 있음 | 허용 | 로우폴리 50개+, **그라데이션 텍스처 1장** | 중 | 침대·소파·책상·스탠드. 텍스처 한 장이라 색 바꾸기 쉬움. 귀여움이 강함 |
| **Kenney Furniture Kit** | [kenney](https://kenney.nl/assets/furniture-kit) | **CC0** · 무료 | 허용 | 파일 140개, 단순 평면색 (2018) | 중 | 부엌·욕실 포함. 우리 Toon 키트 손잡이(베벨)와 결이 같아요 |
| Quaternius Ultimate House Interior · Furniture | [quaternius](https://quaternius.com/) | **QAL v1.0** (CC0 아님) · 무료 | [확인 필요] — QAL에 AI 문구 없음 | 로우폴리 평면색 | 중 | 상업 가능, 표기 불필요, 재배포 금지 |
| ★ Low Poly House Interior (paolo.mercoglia) | [Sketchfab](https://sketchfab.com/3d-models/62b1714ef66f4e0d9f42dcd12efb3f52) | CC-BY (표기) | 허용 | 7.3만 면, 2층 집 전체(부엌·거실·침실 2·욕실 2) | 중 | 한 작가가 집 전체를 만들어 결이 같아요 |
| ★ Stylized School Asset Pack (Hatty) | [itch](https://hattylaird.itch.io/stylized-school-asset-pack) | 페이지 문구 "개인·상업 사용 가능", 라이선스 이름 없음 · 원하는 만큼 | AI로 안 만듦 · 입력 허용 [확인 필요] | 로우폴리 "칠한 느낌" 소품 40개 | 중 | 책상·책장·종이 더미·필기구. 벽·바닥 없음 |

### 3-2. 방 하나·소품 (Sketchfab CC-BY, API로 라이선스 확인)

| 이름 | 링크 | 면 수 | 맞음 | 메모 |
|---|---|---|---|---|
| ★ **Cozy Modern Bedroom** (dylanheyes, 좋아요 686) | [링크](https://sketchfab.com/3d-models/ea25adc53f514eaba9dd043f5eac9c77) | 1.7만 | 상 | 밤 배경 방, 텍스처에 빛을 구워 넣음. **같은 작가의 Modern Bathroom**(free-assets 문서에 있음)과 한 벌 |
| ★ Japanese Classroom (emmy7426172132) | [링크](https://sketchfab.com/3d-models/54bdec1baa5c4855a45a4f956d947960) | 1.3만 | 중상 | "게임용 애니풍 교실". 가벼움 |
| ★ School Anime (ani111) | [링크](https://sketchfab.com/3d-models/e110fb9da7404951889d750fce0b11ea) | 0.7만 | 중 | 비주얼 노벨 배경용 "2D→3D". 하츠네 미쿠 태그 → 캐릭터 들어 있는지 확인 [확인 필요] |
| ★ Japanese Classroom (Tian96, 좋아요 1,782) | [링크](https://sketchfab.com/3d-models/2a1e3b294c1e4e91bed794bfa520c4f4) | 32.6만 | 중 | 품질 좋음, 무거움(2018) |
| ★ Stylized Hand-Painted room (OzerGokmen) | [링크](https://sketchfab.com/3d-models/53f5744bfe89424995eed0cce43fb427) | 1.5만 | 중 | 손그림 텍스처(§2-4번 스타일) 기준 그림 |
| ★ Cartoon bathroom (yuliay) | [링크](https://sketchfab.com/3d-models/dcb7185ebd334b64ab793dcc6bc7aa4c) | 1.1만 | 중 | 트림 텍스처 공부용 욕실 소품 |
| ★ Stylized Japanese Classroom Storage (suzuart) | [링크](https://sketchfab.com/3d-models/863b981b96ca4b73bfdaa17b79572ffd) | 0.5만 | 중 | 교실 수납장 |
| ★ Dorm Room (jsabbott) | [링크](https://sketchfab.com/3d-models/1f5659089f0e40e1a4df535daa098c5a) | 1.5만 | 하 | 로우폴리 기숙사 방(2016). 배치 참고 |
| Anime stylized room free (CGlads) · Anime Class Room (ani111) · LowPoly Stylized Classroom | free-assets §2-2, §4-5 | — | — | 앞 문서에 있음 |

Sketchfab 주의
- **애니 원작 팬아트 방은 CC-BY여도 상업 게임에 쓰지 않아요.** 원작 디자인 권리가 남아요. 예: 아냐 방, 이치고 방, 나데코 방, 도라에몽 방.
- ★ Toon Livingroom(canakdemir)은 Freepik 벡터 그림을 보고 만들었다고 적혀 있어요. 디자인 권리가 애매해요 [확인 필요].

### 3-3. Fab 무료 (앞 문서 free-assets §1-1에 있음)

| 이름 | AI | 메모 |
|---|---|---|
| Cute Furniture FREE (ithappy) · Interiors FREE – Cozy Cartoon (Mnostva) | NoAI | 로우폴리 카툰 가구 |
| Stylized Library — 48 Cozy Interior Props | 허용 | 손그림풍 책·소품. 시안에도 넣을 수 있음 |
| Stylized House Interior (Kitchen, StylArts) · Isometric – Interiors | NoAI | 툰 부엌·실내 |

- Fab 무료 중 "애니 학교·기숙사 방" 팩은 이번에도 못 찾았어요. 애니풍 팩은 전부 유료예요(ref-anime-interiors §4-1).
- 새로 확인한 유료 팩: [PSX Japanese Classroom](https://www.fab.com/listings/ab1c10e8-03f7-4072-94d8-beca048f0890) 6,660원 NoAI(공포 PSX풍, 귀신 아이 모델 포함) · [Stylized bedroom](https://www.fab.com/listings/3246cb17-ff27-4926-9881-240b0832fa0d) 49,370원 NoAI(복고 침실, "공포·인생 시뮬" 대상) · ★ [Japanese Classroom (BitSoft, itch)](https://bitsoft.itch.io/japanese-classroom) $3.49, 상업 가능, AI 학습 금지, 7.6만 삼각형.

### 3-4. 무료 셰이더

| 이름 | 링크 | 가격 | AI | 내용 | 맞음 |
|---|---|---|---|---|---|
| ★ **Concept Art Shader Pack** (Lukas Schmidt) | [Fab](https://www.fab.com/listings/af214474-9ba1-430f-9bdf-24010ab7673d) | **무료** | NoAI · AI로 안 만듦 | 후처리 묶음: 외곽선, 해칭 여러 종, 잉크·인쇄 느낌, 툰, 붓 자국, 픽셀, 종이 질감 | **상 (밤 스크린톤 시험용)** — UE4 시절 판. UE 5.8 동작 [확인 필요]. 새 판 v2는 46,704원 |
| ★ Kuwahara filter (noxtgm) | [GitHub](https://github.com/noxtgm/kuwahara-filter) | 무료 | 허용 (**CC0**) | 페인터리 후처리 | 중 (정지 화면·회상용) |
| Toon Studio Lite (RafaSC) | [Fab](https://www.fab.com/listings/099d8e6a-1b27-4f97-99ce-fb9649b99408) | 무료 | NoAI · **AI로 만듦: 예** | 액터 하나, 툰·외곽선·애니 소프트 3종, UE 5.8 전용 | **보류** — 우리 규칙과 부딪힘 |

### 3-5. 그 밖
- **Unity 전용 팩**: Unity는 Asset Store 에셋을 다른 엔진에서 써도 된다고 밝혀요(재배포 금지, 별도 EULA 상품은 따로 확인. ref-anime-interiors §4). 다만 `.unitypackage`는 재질을 다시 만들어야 해요.
- **BOOTH**: 대부분 VRChat·MMD 전용 규약이에요. 이번에도 무료이면서 게임 사용을 분명히 허용한 애니 방은 못 찾았어요.
- **Tiny Treats** (CC0): 귀여운 야외 집·부엌 세트예요. 화풍이 너무 동화풍이라 대역으로만 써요.
- **styloo "House interior asset pack"**은 3D가 아니라 2D 픽셀 그림이에요. 제외해요.

---

## 4. 추천 상위 3개 조합

### 1위. 지금 셀 룩 유지 + CC0 로우폴리 한 벌로 갈아 끼우기 [추천]
- **스타일**: §2-1 애니 배경 셀(S06+S31 [확정] 그대로). 슬라이더는 셀 쪽으로 조금 옮겨요(0.5 → 0.6~0.7 [작업값]).
- **에셋**
  - 학교·공용 공간: **styloo School Classrooms (CC0, $2.50)** — 식당·교장실(→ 사감실)·화장실·교실
  - 벽·계단 키트: **Interiors A (CC0)**
  - 방 가구: **KayKit Furniture Bits / Kenney (CC0)**
  - 색은 우리 M_DormSurface 팔레트(크림·푸른 벽·나무색)로 다시 칠해요.
- **왜**
  - 스캔 디테일이 사라져서 "낡은 실사" 느낌이 바로 빠져요.
  - CC0라 크레딧 부담이 없고, ComfyUI 시안에도 넣을 수 있어요.
  - 한 작가 세트라 모양 결이 같아요.
  - 우리 Toon 키트(베벨 3cm, 부품 적게)와 결이 같아요.
- **약점**: 귀여움이 너무 강할 수 있어요. 비율(침대·책상 높이)을 우리 기숙사 치수에 맞춰야 해요.

### 2위. PBR 스타일화(중간) + 애니 학교 팩 + 스캔 텍스처 평면화
- **스타일**: §2-2(원신·블루 아카이브식). 지금 "중간" 슬라이더 그대로예요.
- **에셋**
  - Sketchfab: Japanese Classroom (emmy), Cozy Modern Bedroom + Modern Bathroom (dylanheyes 한 벌) — CC-BY
  - 유료 후보(앞 문서): Corridor & Rooftop 5,595원(NoAI), LIZI 애니 학교 20,013원(AI 허용)
  - 이미 받은 Megascans는 텍스처 색을 평균 내서 단순하게 바꿔요. 지난 결론("애니 느낌은 텍스처 스타일라이즈가 본체")과 같아요.
- **왜**: 애니 게임 실내 품질의 실제 기준이에요. 밤 손전등 공포도 실사에 가깝게 남아요.
- **약점**: 작가가 여럿이라 결을 맞추는 손이 많이 가요. 유료 팩은 결제 승인이 필요해요.

### 3위. 낮 = 1위 조합, 밤·이상현상 = 망가 스크린톤 겹치기 [기발함 후보]
- **스타일**: 낮은 §2-1. 이상현상이 생기면 화면 일부나 전체를 §2-6(스크린톤·해칭)으로 바꿔요. 빛은 §2-11(디오라마식 좁은 강한 빛)이에요.
- **도구**: Concept Art Shader Pack(무료, NoAI)으로 먼저 감을 봐요. 맞으면 PP_Toon에 망점·빗금 단계를 직접 넣어요(C++/재질, 외부 의존 없음).
- **왜**
  - 종이인형 빌보드 + 만화 톤 = "만화책 속 기숙사 공포"라는 우리만의 그림이 돼요. 사용자가 원한 "기발한 콘셉트"와 이어져요.
  - 비용이 낮아요. 후처리 한 단계예요.
- **약점**: 낮과 밤의 화풍 차이가 커서 어색할 수 있어요. 사람 플레이로 확인해야 해요.

### 다음 할 일 (제안)
1. 사용자 고르기: 1위·2위·3위 중 어느 방향으로 시험할지.
2. 받기 승인: KayKit·Kenney·Interiors A·Concept Art Shader Pack(무료). styloo는 $2.50 결제라 따로 승인.
3. 같은 2인실 한 칸을 고른 조합으로 다시 채우고, 낮·밤 같은 자리에서 찍어 비교해요(`shoot_level.py`).
4. 문서 고칠 것
   - ref-anime-interiors §4-2: Toon Studio Lite에 "AI로 만듦: 예" 추가
   - ref-anime-interiors §4-5: "KayKit / Quaternius CC0" → KayKit = CC0, Quaternius = QAL

---

## 출처 (주요)
- 영상: 각 유튜브 페이지 설명·챕터 (2026-11-30 열람)
- Fab: [Concept Art Shader Pack](https://www.fab.com/listings/af214474-9ba1-430f-9bdf-24010ab7673d) · [Concept Art Shader 2](https://www.fab.com/listings/2ef21b5b-ea32-42dd-bb0e-0b76e9496a4b) · [Toon Studio Lite](https://www.fab.com/listings/099d8e6a-1b27-4f97-99ce-fb9649b99408) · [Easy Snow](https://www.fab.com/listings/4fda5b2e-c44d-4df5-b7e2-afb7f2d6ed35) · [Stylized Anime Shader](https://www.fab.com/listings/42bcb5e2-7491-44a3-905d-ff8aae2b9852)(46,700원, 일부 AI 사용 → 비추천)
- 라이선스: [Quaternius QAL](https://quaternius.com/license.html) · [KayKit](https://kaylousberg.itch.io/furniture-bits) · [Kenney](https://kenney.nl/assets/furniture-kit) · [styloo](https://styloo.itch.io/classroom-asset-pack) · [loafbrr](https://loafbrr.itch.io/interiors-a)
- 스타일: [Toon Studio Lite 포럼](https://forums.unrealengine.com/t/rafasc-toon-studio-lite-free-toon-shader-ue5/2848674) · [Substrate Toon 설명](https://www.strayspark.studio/blog/substrate-toon-shader-ue5-8-tutorial) · [Mundaun 인터뷰](https://www.shacknews.com/article/119313/mundauns-creator-discusses-the-folklore-pencil-art-and-more) · [리틀 나이트메어 II 인터뷰](https://www.unrealengine.com/en-US/developer-interviews/how-little-nightmares-ii-plumbs-the-depths-of-adolescent-angst) · [망점 가이드](https://martinwiddowson.artstation.com/blog/Lzz01/improving-on-my-guide-for-screen-space-halftones) · [1비트 디더 튜토리얼](https://forums.unrealengine.com/t/community-tutorial-1-bit-dithering-post-process-shader-tutorial-easy-level/767864)
