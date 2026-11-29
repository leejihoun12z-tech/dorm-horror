# 서브컬처·카툰 렌더링 건물 내부 참고 자료 (2026-11-29)

사용자 요청: "실버 팰리스 건물 내부 같은 느낌" + 서브컬처 게임 · 카툰 렌더링 · 데포르메 게임의 건물 내부 모델링 자료.
상태: 전부 [후보] 참고. 남의 화면은 저장소에 넣지 않고 링크만 둔다.
지금 화풍: **S06 빛 + S31 셀 셰이딩 [확정]** (look-exploration §12).

---

## 1. 실버 팰리스(Silver Palace)는 어떤 화면인가

| 항목 | 내용 | 출처 |
|---|---|---|
| 만든 곳 | 엘리멘타(앙상블 스타즈 만든 곳) | 인벤 |
| 엔진 | **Unreal Engine 5** (우리와 같음) | Wccftech, Inven Global |
| 장르 | 빅토리아 시대 탐정 오픈월드 액션 RPG. 도시 '실버니아' | RPGamer, Inven Global |
| 출시 | 2026-12-14 글로벌 | Inven Global |
| 미술 | 빅토리아·**아르누보** 자료를 연구해서 자기 화풍으로 다시 그림 (대표 인터뷰) | Inven Global 인터뷰 |
| 렌더링 | 애니 캐릭터 + **꽤 사실적인 빛·그늘**. 순수 셀 셰이딩 쪽은 아님 | Kakuchopurei |
| 기타 | 생성형 AI를 쓰지 않는다고 밝힘 | 인벤(게임스컴 인터뷰) |

**우리가 가져올 점** (관찰, 직접 플레이 안 함):
- **장식 밀도.** 몰딩, 벽지 무늬, 나무 판, 손잡이 같은 작은 장식이 빽빽하다. 상자처럼 보이지 않는 이유가 이것이다.
- **빛은 사실, 사람은 애니.** 실내 빛이 부드럽게 퍼지는(GI) 쪽에 가깝다. 우리 PP_Toon(3단 끊기)보다 덜 끊는다.
- **양식 하나를 깊게.** 빅토리아/아르누보 하나를 정해서 문, 창, 계단 난간까지 같은 문법으로 맞췄다.
  - 우리 기숙사 문법 후보: "낡은 학교 기숙사" — 1980~90년대 한국 기숙사 + 징두리 나무 판 + 인조석 바닥.

→ 확인 필요: 사용자가 말한 "실버 팰리스 느낌"이 **장식 밀도** 쪽인지, **빛**(덜 끊는 셀) 쪽인지, 둘 다인지.

---

## 2. 비슷한 게임: 건물 내부를 볼 곳

| 게임 | 볼 곳 | 왜 참고하나 | 엔진·방식 |
|---|---|---|---|
| **실버 팰리스** | 저택·상점 실내 | 장식 밀도, 사실 빛 + 애니 | UE5 |
| **페르소나 3 리로드** | **이와토다이 기숙사**(라운지·복도·개인실·옥상) | **기숙사 그 자체**. 아늑하고 기능 있는 공간(요리·공부·DVD) | Unreal (P5 엔진 기반 리메이크) |
| 페르소나 5 | 르블랑 다락방, 슈진 학원 | 생활감 있는 좁은 방, 학교 복도 | 자체 엔진 |
| **젠레스 존 제로** | 6번가 상점(Random Play), 실내 | 강하게 과장한 모양, 80~90년대 도시. 소품이 두툼함 | 자체(Unity 기반) |
| 붕괴: 스타레일 | 페나코니 '꿈의 호텔' | 호텔 실내 장식. 20세기 미국 테마파크 + 장식 미술 | Unity |
| 원신 | 집·상점 실내 | "PBR 기반 스타일화" — 빛은 물리, 색과 모양은 그림 | Unity 개조 |
| 이환(NTE) | 상점·식당·집에 끊김 없이 들어감 | 현대 도시 실내, 가구 배치 집 | UE |
| 블루 아카이브 | 동아리방 등 배경 그림 | 밝고 탁 트인 학교 실내 (2D 배경이지만 3D로 다시 만든 팬 작업이 있음) | 2D 배경 |
| **하이파이 러시** | 공장·사무실 실내 | **세계 전체를 셀 셰이딩** + 60fps. 우리 PP_Toon과 가장 가까운 방식 | UE4 디퍼드 툰 |
| 니노쿠니 | 마을 집 실내 | 지브리 그림을 3D로. 셀 셰이딩에서 빛·그늘 맞추기가 가장 어려웠다고 함 | Level-5 |
| **MiSide** | 미타의 아파트 | **귀여운 애니 실내가 점점 이상해지는 공포** — 우리 콘셉트와 가장 가까움 | Unity |

데포르메 쪽 공통점(ZZZ·니노쿠니·하이파이 러시):
- 소품을 실제보다 **크고 두툼하게**(문손잡이, 못, 경첩, 틀).
- 직선을 살짝 **기울이거나 휘게** 해서 손으로 그린 느낌.
- 작은 디테일 대신 **큰 덩어리 + 굵은 테두리(베벨)**.
- 우리 모듈 키트의 Toon 손잡이(베벨 3cm, 틀 14cm, 부품 수 적음)가 이미 이 방향이다 (building-layout §24).

---

## 3. 모델링·렌더링 자료 (방법)

### 3-1. 발표 (스튜디오)
- **하이파이 러시 "3D Toon Rendering in Hi-Fi RUSH"** (GDC 2024, Tango) — 세계 전체를 툰으로 칠하는 디퍼드 렌더러, UE4.
  - [GDC Vault](https://gdcvault.com/play/1034330/3D-Toon-Rendering-in-Hi) · [80.lv 요약](https://80.lv/articles/the-making-of-hi-fi-rush-s-3d-toon-rendering-style)
- **원신 "Crafting an Anime Style Open World"** (GDC 2021) — 애니 화풍을 고른 이유와 미술 기둥, 오픈월드 제작 흐름.
  - [GDC Vault](https://gdcvault.com/play/1027538/-Genshin-Impact-Crafting-an)
- **원신 렌더링 "From Mobile to Console"** (Unite Seoul 2020, 슬라이드) — "PBR 기반 스타일화", "멋진 기술이 우리 화풍에 맞는 건 아니다".
  - [슬라이드(Docswell)](https://www.docswell.com/s/UnityJapan/KWRPQ5-210617-unity-dojo20211mihoyozhenzhongyi)
- **붕괴: 스타레일 페나코니 비하인드** (컨셉·환경 아티스트 영상) — [Siliconera](https://www.siliconera.com/honkai-star-rail-penacony-video-shows-behind-the-scenes/)
- Orbitals (레트로 애니풍 UE 렌더링, Epic 기술 블로그) — [unrealengine.com](https://www.unrealengine.com/tech-blog/stepping-inside-a-retro-anime-inspired-game-a-look-into-the-rendering-of-orbitals)

### 3-2. 실내 만들기 과정 (80.lv 등)
- 낡은 일본 교실 UE4 (모듈식 실내) — [80.lv](https://80.lv/articles/making-an-old-japanese-classroom-in-ue4) ← **우리 복도·방 키트와 가장 비슷한 방식**
- 블루 아카이브 방을 3D로 (애니풍 방, 소품 많음) — [80.lv](https://80.lv/articles/detailed-anime-inspired-room-recreated-in-3d-with-blender) · [게임 장면 다시 만들기](https://80.lv/articles/recreating-a-game-scene-with-large-number-of-assets-in-blender-substance-3d-painter-zbrush)
- 애니풍 UE5 환경 (학교·신전) — [80.lv](https://80.lv/articles/developer-shows-how-this-amazing-anime-style-ue5-environment-was-built)
- 사실 + 애니 섞은 UE5 장면 — [80.lv](https://80.lv/articles/check-out-this-atmospheric-ue5-scene-blending-realism-anime-style)
- 빅토리아 판타지 실내 (Blender + Substance) — [ArtStation](https://kinanarts.artstation.com/projects/rlxg5m) ← 실버 팰리스 쪽 장식
- 하울의 움직이는 성 실내 UE4 (지브리, 생활감·어지러움) — [80.lv](https://80.lv/articles/recreating-howl-s-moving-castle-interior-in-ue4)
- 꿈같은 방 디오라마 (소품 많은 방, 일찍 엔진에 넣어 크기 맞춤) — [80.lv](https://80.lv/articles/dreamy-room-stylized-diorama-breakdown)
- 과장 비율·기운 모양 블록아웃 (강의) — [LinkedIn Learning](https://www.classcentral.com/course/linkedin-learning-3ds-max-stylized-environment-for-animation-29326) · 스타일화 소품 만들기 [80.lv](https://80.lv/articles/how-to-build-a-stylized-game-prop)

### 3-3. Unreal 셀 셰이딩
- 물리 기반 셀 셰이딩 UE5 (흔한 방식의 약점 + 새 방법, 프로젝트 파일) — [80.lv](https://80.lv/articles/tutorial-physically-based-cel-shading-in-unreal-engine-5) ← **다음 PP_Toon 개선 후보**
- 후처리 셀 셰이딩 (우리 PP_Toon과 같은 계열) — [80.lv](https://80.lv/articles/tutorial-cel-shading-with-post-process-material-in-ue4)
- UE5 스타일화 렌더링 (셀 + 후처리 + 외곽선) — [Epic 커뮤니티](https://forums.unrealengine.com/t/community-tutorial-unreal-engine-5-stylized-rendering/620785)
- 엔진 개조형 툰 셰이딩 모델 (참고만, 엔진 바꾸기는 안 함) — [포럼](https://forums.unrealengine.com/t/ue5-anime-toon-cel-shading-model-works-with-launcher-engine-versions/544226)

### 3-4. 한국어 강의 (유료, 참고)
- 인프런 "애니메이션 스타일 배경" — Blender + Substance, 방 전체 + 소품 모델링 — [inflearn](https://www.inflearn.com/course/anime-environment-ma)
- 패스트캠퍼스 게임 배경 패키지 — [fastcampus](https://fastcampus.co.kr/dgn_online_GameBG)
- 결제는 사용자 결정.

### 3-5. 살 수 있는 자산 (참고)
- Fab "Stylized Japanese Anime Room" (UE5) — [Fab](https://www.fab.com/listings/06f6c0ff-1c27-4916-9aee-cc6c573e82bf)
- Unity 애니풍 일본 아파트 실내 — Unity 전용이라 바로 못 씀.
- 규칙: Fab "NoAI" 상품은 AI 입력에 넣지 않음 (art-bible §5). 구매는 사용자 승인.

---

## 4. 우리 기숙사에 쓰기 (추천) [후보]

1. **재질이 먼저다 (이미 다음 할 일).** 목표 화면과의 차이는 대부분 재질과 장식이다.
   - 복도: 징두리 나무 판, 걸레받이, 몰딩, 인조석 바닥.
   - 방: 나무 바닥, 커튼, 게시물.
2. **장식 키트 늘리기.** 실버 팰리스처럼 "양식 하나 + 장식 반복". 모듈 키트에 붙일 부품:
   - 천장 몰딩, 벽 칠 경계선, 게시판, 스피커, 콘센트, 스위치, 소방 배관, 방 문 앞 신발장.
   - 같은 부품을 Toon/Real 두 벌로 (§24 약속 그대로).
3. **데포르메 규칙 정하기.** Toon 쪽은:
   - 손잡이·경첩·틀은 1.5~2배로 두툼하게.
   - 가구 모서리는 둥글게.
   - 가끔 살짝 기울이기(문틀 1~2°). 공포 날에는 기울기를 늘리는 장치로도 쓸 수 있음.
4. **빛 손잡이.** 실버 팰리스·원신 쪽(사실 빛 + 애니)과 하이파이 러시 쪽(전부 셀) 사이를 PP_Toon 하나로 오갈 수 있다.
   - 단계 경계를 더 부드럽게 하거나, 단계 수를 줄이면 된다.
   - 시안 두 장을 찍어서 사용자가 고른다.
5. **공포 쪽 참고는 MiSide.** 귀엽고 아늑한 실내가 조금씩 틀어지는 방식이 우리 "카툰 → 현실 바꿔 끼우기"와 맞닿는다.

다음 행동 후보:
- (a) 사용자: 위 게임 중 "이 장면" 고르기.
- (b) 재질 작업.
- (c) 빛 손잡이 시안 2장 (덜 끊는 셀 vs 지금).
