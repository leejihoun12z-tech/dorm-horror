# 서브컬처·카툰 렌더링 건물 내부 참고 자료 (2026-11-29, v2)

사용자 요청:
- 1차: "실버 팰리스 건물 내부 같은 느낌" + 서브컬처·카툰 렌더링·데포르메 게임 실내 모델링 자료
- 2차: "더 많이 자세하게 + 관련 에셋 + 비슷한 스타일 내는 방법"

원칙:
- 상태: 전부 [후보] 참고. 남의 화면은 저장소에 넣지 않고 링크만 둔다.
- 영상·화면은 직접 보지 않았다. 웹 글·발표 자료·상품 페이지 기준이다.
- [미확인]은 출처가 약하거나 못 찾은 것이다.

지금 화풍:
- **S06 빛 + S31 셀 셰이딩 [확정]**
- Unreal v1 = 후처리 PP_Toon(3단 명암, 외곽선) (look-exploration §12)

---

## 0. 한눈에 (결론)

1. **애니 게임 대부분은 배경을 셀 셰이딩하지 않는다.**
   - 원신·명조·실버 팰리스 쪽은 "PBR 바탕 + 단순한 칠 + 장면별 색 보정 + 안개"다.
   - 배경까지 완전히 툰으로 칠한 건 하이파이 러시 정도다.
2. **우리 화면이 밋밋한 이유는 셰이더보다 재질·창빛·빛 고리다.** 조사 결과도 같은 결론이다.
3. **UE 5.8에 Substrate Toon BSDF가 [실험 기능]으로 있다.**
   - 우리 설치본에 `Engine/Shaders/Private/Substrate/SubstrateToonBSDF.ush`가 있는 것을 확인했다.
   - 재질마다 툰을 걸 수 있다. 지금 후처리 방식(BaseColor로 나누기)을 대신할 후보다.
4. **실버 팰리스 실내의 비결은 "양식 하나를 깊게 + 사람이 사는 밀도"다.** 렌더링 방식은 공개된 게 없다.
5. 한국 80~90년대 기숙사 에셋은 없다.
   - 일본 애니 학교·편의점 팩을 고쳐 쓴다.
   - 한국 느낌(간판·가전·게시물)은 직접 만든다.

---

## 1. 실버 팰리스(Silver Palace) 자세히

| 항목 | 내용 | 출처 |
|---|---|---|
| 개발 | **Silver Studio** (중국, Happy Elements 자회사) | [Gematsu](https://www.gematsu.com/companies/happy-elements/silver-studio) |
| 퍼블리셔 | Elementa (싱가포르, Happy Elements 자회사). 한국 지사 엘리멘타 코리아(대표 이재현) | [Gematsu](https://www.gematsu.com/companies/happy-elements/elementa) |
| 엔진 | **Unreal Engine 5** (우리와 같음) | [디지털데일리](https://www.ddaily.co.kr/page/view/2026090211070249051) · [Wccftech](https://wccftech.com/silver-palace-is-a-new-victorian-inspired-f2p-open-world-gacha-game-powered-by-ue5/) |
| 출시 | 2026-12-14 글로벌 | [Inven Global](https://www.invenglobal.com/articles/28009/silver-palace-to-launch-globally-on-december-14) |

1차 문서의 "엘리멘타가 개발"은 틀렸다. 앙상블 스타즈와는 모회사가 같다.

### 1-1. 미술 방향 (이재현 대표 인터뷰, 2026-08-13)
- 빅토리아·**아르누보** 자료를 연구해 자기 화풍으로 다시 그렸다. 유럽 도시를 직접 찾아가 건축·장식·거리를 조사했다.
- **스팀펑크의 기름때·큰 톱니·스모그는 일부러 뺐다.** 밝고 깨끗한 빅토리아를 택했다.
- 공을 들인 순서: **구도 → 건축 → 실내 장식 → 거리 소품**
- 목표: "사람이 실제로 사는 도시의 일상"
- 출처: [Inven Global Labs](https://labs.invenglobal.com/articles/24774/silver-palace-wraps-up-2nd-cbt-planning-to-participate-in-offline-events-in-korea)

### 1-2. 개발진 서신 (2차 CBT 뒤, 2026-08-22)
- "풍경, 조명, 환경 디테일로 더 입체감 있는 실버니아"를 만들겠다고 했다.
- **"입장 가능한 실내 공간을 더 확대할 예정"** → 테스트 때는 실내가 적었다.
- 성능 최적화가 아직 많이 필요하다고 인정했다.
- 출처: [인벤 게시판 전문](https://www.inven.co.kr/board/party/6546/104)

### 1-3. 볼 실내와 기타
- 볼 실내: 전당포, 심문실, 부검실. "엽서 속 도시" 같다는 평. [Inven Global](https://www.invenglobal.com/articles/23395/silver-palace-fleshes-out-its-mystery-production-and-core-depth)
- 렌더링 평: "애니 화풍 + 사실적인 그늘·빛". [Kakuchopurei](https://www.kakuchopurei.com/2025/05/silver-palace-action-rpg-announced-pre-registration/)
- [미확인]
  - Lumen, 툰, 외곽선 같은 렌더링 방식은 공개된 게 없다.
  - "생성형 AI 안 씀"은 커뮤니티 글에만 있다.

### 1-4. 우리가 배울 점
- **양식 하나를 정하고 끝까지 같은 문법.**
  - 우리 후보: "밝고 깨끗한 80~90년대 한국 기숙사"
    - 나무 징두리
    - 인조석 바닥
    - 크림 벽
    - 철제 창틀
    - 손글씨 게시물
  - 실버 팰리스가 스팀펑크의 때를 뺐듯, 낮(카툰 날)에는 때를 빼고 공포 날에 때를 넣는다.
- **순서를 지킨다.** 구도(복도 시선) → 건축(벽·문·창 키트) → 실내 장식 → 소품.
  - 우리는 건축까지 왔다. 다음은 실내 장식이다.

---

## 2. 참고 게임 실내 (확장)

| 게임 | 볼 실내 | 배울 점 | 엔진 | 출처 |
|---|---|---|---|---|
| **실버 팰리스** | 전당포·심문실·저택 | 양식 하나 + 사는 밀도 | UE5 | §1 |
| **페르소나 3 리로드** | **이와토다이 기숙사** 라운지·복도·개인실·옥상 | 기숙사 그 자체. 요리·공부·DVD 같은 기능 있는 공간. 리뷰 하나는 "원작이 덜 화려해서 더 사는 곳 같았다"고 비판 | Unreal | [Push Square](https://pushsquare.com/news/2023/10/get-a-taste-of-iwatodai-dorm-life-in-persona-3-reload) · [Inverse](https://inverse.com/gaming/persona-3-reload-review) |
| **블루 아카이브** | 교실·카페·동아리방 | **캐릭터가 서는 가운데는 단순, 둘레만 촘촘. 소품 하나만 아주 공들임**(책 제목까지 읽힘). 평평한 색 + 보색 + 트림 시트 | Unity [확인 필요] | [4Gamer NDC25](https://www.4gamer.net/games/519/G051983/20250625011/) |
| **Gal*Gun 2** | 1인칭 애니 학교 복도·교실 | **1인칭 애니 학교**의 크기 감과 밝은 색 | UE4 [약한 근거] | [Destructoid](https://vip-develop.destructoid.com/?p=214150) |
| **Fear the Spotlight** | 밤 학교 | 베이지 게시판 교실 ↔ 숨은 복도 대비. 학교 공포에 가장 가까움 (로우폴리 + VHS) | [미확인] | [Kotaku](https://kotaku.com/blumhouse-games-first-release-is-a-low-poly-high-school-1851677264) |
| **MiSide** | 미타의 아파트 | 귀여운 애니 실내가 점점 이상해지는 공포. 우리 "카툰→현실 바꿔 끼우기"와 닮음 | Unity | [80.lv](https://80.lv/articles/miside-an-indie-psychological-horror-game-with-a-cute-anime-art-style) |
| AI: 솜니움 파일 | 수사 현장 실내 | 실내 전체가 3D, 서서 둘러보며 아무거나 눌러 봄 → 1인칭 조사 감 | Unity | [RPG Site](https://www.rpgsite.net/review/9010-ai-the-somnium-files-review) |
| 명조(Wuthering Waves) | 도시·폐허 실내 | 툰의 중심은 **그라데이션**. 장면마다 LUT. 캐릭터 밝기를 환경 빛에 커브로 맞춤 | UE4 개조 | [Epic 인터뷰](https://www.unrealengine.com/en-US/developer-interviews/exploring-the-post-apocalyptic-charm-of-asg-open-worlds-in-wuthering-waves) · [Automaton](https://automaton-media.com/en/column/even-from-a-developers-perspective-wuthering-waves-use-of-unreal-engine-is-borderline-perverse-a-ue4-game-decked-out-in-custom-technology/) |
| 젠레스 존 제로 | 6번가 상점 실내 | 강하게 과장한 모양, 두툼한 소품, 80~90년대 도시 | Unity | [Game Developer](https://gamedeveloper.com/design/level-design-postmortem-sixth-street-zenless-zone-zero-) |
| 붕괴: 스타레일 | 페나코니 꿈의 호텔 | 호텔 장식(미국 테마파크 + 장식 미술) | Unity | [Siliconera](https://www.siliconera.com/honkai-star-rail-penacony-video-shows-behind-the-scenes/) |
| 원신 | 집·상점 | PBR 기반 스타일화. 실내·실외 앰비언트 분리 | Unity 개조 | §3-1 |
| 그랑블루 판타지 리링크 | 마을 | 물리 빛보다 일러스트 빛. **멀수록 채도·밝기를 낮춤** | 자체 [확인 필요] | [CGWORLD](https://cgworld.jp/article/202405-cgw309-relink02.html) |
| 테일즈 오브 어라이즈 | 마을 | 앞은 사실, 뒤는 수채 + 안개 필터(아트모스피어 셰이더) | UE4 | [Wccftech](https://wccftech.com/tales-of-arise-graphics-remakes/) |
| 드래곤 퀘스트 XI | 마을 집 실내 | 데포르메 실내 소품 밀도 | UE4 | [Epic](https://www.unrealengine.com/ja/spotlights/how-dragon-quest-xi-came-to-life-with-unreal-engine-4) |
| 하이파이 러시 | 공장·사무실 | 세계 전체 툰. 데칼 라이트, 빛 새는 것 막기 | UE4 | §3-1 |
| 니노쿠니 | 마을 집 | 지브리 그림을 3D로. 셀에서 빛·그늘 맞추기가 가장 어려웠다고 함 | Level-5 | [Engadget](https://www.engadget.com/2012/12/29/behind-the-scenes-of-ni-no-kunis-art-style/) |
| 이환(NTE) | 상점·식당·집 | 끊김 없이 들어가는 현대 도시 실내, 가구 배치 집 | [미확인] | [GameWith](https://gamewith.net/nte/75405) |
| 아난타 | 건물 출입, 중간층 | 도시 건물에 실제로 들어감 (2027-01-15) | [미확인] | [PlayStation](https://www.playstation.com/en-ca/games/ananta/) |
| 스노우브레이크 | 기지 숙소 | 꾸미는 숙소 공간 [확인 필요] | UE4 | [Epic Store](https://store.epicgames.com/p/snowbreak-containment-zone-abc820) |

**못 찾은 것**
- 엔진이나 실내 출처를 못 찾은 게임: 명일방주 엔드필드, 스트리노바, 아주르 프로밀리아, 우마무스메 기숙사, 아틀리에, 궤적, 트릭컬, 림버스
- 위 게임들은 표에서 뺐다.

---

## 3. 비슷한 스타일 내는 방법

### 3-1. 다른 게임은 배경을 어떻게 칠하나

**원신** — [Unite 슬라이드](https://www.docswell.com/s/UnityJapan/KWRPQ5-210617-unity-dojo20211mihoyozhenzhongyi)
- "PBR 기반 스타일화"다. 에너지 보존을 일부러 깨고, 재질마다 빛 모델을 손본다.
- 쓰는 것: 부드러운 그림자, AO 볼륨, 볼류메트릭 안개, 따로 계산한 빛줄기, **실내·실외 앰비언트 분리**, LUT
- ACES는 "화풍에 안 맞아" 뺐다.

**명조** — [gcores](https://www.gcores.com/articles/181970) · [17173](https://news.17173.com/content/03312024/163004235_1.shtml)
- 장면마다 분위기 LUT를 만든다.
- 안개 판과 후처리로 그라데이션을 낸다.
- 대비를 세게, 보색을 많이 쓴다.

**하이파이 러시** — [GDC 2024](https://gdcvault.com/play/1034330/3D-Toon-Rendering-in-Hi) · [80.lv](https://80.lv/articles/the-making-of-hi-fi-rush-s-3d-toon-rendering-style) · [gcores 정리](https://www.gcores.com/articles/182264)
- 2톤 툰이다.
- **데칼 라이트**: 미술 감독이 그린 빛 모양 텍스처 7장으로 3D 빛을 2D처럼 보이게 한다.
- 클립 볼륨으로 빛이 옆방에 새지 않게 막는다.
- GI는 창가에만 골라서 쓴다.

**블루 프로토콜** (CEDEC2021) — [GameBusiness](https://www.gamebusiness.jp/article/2021/09/13/19051.html)
- 툰 재질에서 **포인트 라이트·하늘빛·간접광은 법선을 무시한다.** 입체 그늘이 생기지 않게 하려는 것이다.
- 그림자 색은 BaseColor의 색상을 옮겨서 만든다.
- → **우리 빛 고리를 고치는 직접 힌트다.**

**Orbitals** — [Epic 기술 블로그(한국어)](https://www.unrealengine.com/ko/tech-blog/stepping-inside-a-retro-anime-inspired-game-a-look-into-the-rendering-of-orbitals)
- 옛 셀 애니를 재현했다. 3단 명암이다.
- 단계별 색을 에셋마다 지정한다.
- 그림자 단계 안에 하이라이트를 둔다.
- 노이즈로 경계를 흔든다.

**Epic Japan 정리** (Valkyrie Elysium 등) — [Docswell](https://www.docswell.com/s/EpicGamesJapan/5DEVPV-2023-12-01-082936)
- 배경 외곽선은 깊이 + 셰이딩 모델로 그린다.
- 다색 그림자는 후처리로 낸다.
- Kuwahara·포스터화 필터는 비용과 들쭉날쭉함 때문에 출시작에서 거의 뺐다.
- Lumen에서 스타일 재질이 어떻게 보이는지 확인해야 한다.

### 3-2. 재질 (우리에게 가장 급함)

**"큰 그라데이션 + 모서리 하이라이트 + 큰 디테일만"** — 비용 낮음~중간
- 순서:
  1. 바탕색
  2. 넓고 옅은 그라데이션
  3. 모서리를 밝게
  4. 때 칠
- 작고 시끄러운 디테일은 넣지 않는다.
- 효과: 단색 면에 명암 정보가 생겨 3단 밴드가 산다.
- 만드는 법: UE 재질 함수로 만들고 Python으로 붙인다.
- 출처: [80.lv](https://80.lv/articles/working-on-stylized-interior-silhouettes-materials-lighting/)

**트림 시트 1장 + 반복 깨기** — 비용 중간
- 나무 요소 전부를 트림 시트 한 장으로 칠한다.
- 크기와 때 무늬를 겹쳐 반복을 숨긴다.
- 블루 아카이브도 이 방식이다.
- 출처: [80.lv 오두막](https://80.lv/articles/building-a-stylized-mountain-cabin-with-modular-assets-and-custom-shaders/) · [빙수 가게](https://80.lv/articles/crafting-stylized-dreamy-shaved-ice-cream-shop-with-substance-3d-ue5)

**블루 아카이브 3D 배경 2.5명 (NDC 2025)** — [4Gamer](https://www.4gamer.net/games/519/G051983/20250625011/) · [GameSpark](https://www.gamespark.jp/article/2025/07/09/154835.html)
- 만들기 전에 목적부터 정해 작업량을 줄인다.
- 단순한 곳과 복잡한 곳을 나눈다.
- 텍스처는 Substance Designer 절차 텍스처로 만든다.
- **1인 개발에 가장 맞는 발표다.**

**AI 텍스처 (상업 쪽이 비교적 안전)** — 비용 낮음~중간
- 순서:
  1. Substance 3D Sampler의 Text to Texture(Firefly)로 이음매 없는 텍스처를 만든다.
  2. Image to Material로 재질 맵을 뽑는다.
  3. Blur Slope로 잔 노이즈를 없앤다.
  4. 색 수를 줄인다.
  5. 모서리를 살린다.
- 결과: 손그림풍 테라조와 나무가 나온다.
- 주의:
  - 학습 자료가 라이선스된 것이라는 건 Adobe의 주장이다.
  - 요금제의 상업 사용 조건을 확인해야 한다.
- 출처: [Adobe](https://helpx.adobe.com/substance-3d-sampler/features-and-workflows/generative-workflows.html) · [80.lv](https://80.lv/articles/adobe-s-substance-3d-sampler-4-4-sources-texture-imagery-from-prompts)
- 다른 길: 우리 ComfyUI로 타일 텍스처를 만든다. 모델 라이선스 확인이 필요하다.

### 3-3. 빛

**빛 고리 없애기** — 비용 낮음
- 원인 추정: 포인트 라이트가 거리 제곱으로 어두워지는 것을 3단으로 자르면 둥근 등고선이 생긴다.
- 방법:
  1. **밴드는 주 빛(해·창빛)에만 건다.** 천장 등은 부드럽게 더한다(블루 프로토콜 방식).
  2. 천장 등을 rect light로 바꾸고 광원 크기를 키운다. [직접 시험 필요]
  3. 빛 모양을 직접 그린다(하이파이 러시 데칼 라이트).

**창빛 줄기** — 비용 낮음
- 높이 안개의 볼류메트릭 안개를 켠다. 해에 산란 값을 준다.
- 창마다 따뜻한 빛을 두고 먼지 입자를 띄운다.
- 막히면 가짜 빛 카드를 쓴다.
- 주의: light function과 안개가 어긋나는 버그 보고가 있다(UE-220404). 5.8에서 시험해야 한다.
- 출처: [Epic 문서](https://dev.epicgames.com/documentation/unreal-engine/volumetric-fog-in-unreal-engine) · [80.lv 지브리 장면](https://80.lv/articles/creating-a-cozy-ghibli-inspired-scene-in-unreal-engine-5)

**노출 고정** — 비용 낮음
- EV100 최소와 최대를 같게 묶는다.
- 효과: 화면마다 밴드 경계가 흔들리는 것을 막는다.
- 출처: [80.lv NPR 환경](https://80.lv/articles/learn-how-to-make-a-fantasy-npr-environment-in-ue5)

**거리별 색** — 비용 낮음
- 멀수록 채도·밝기를 낮춘다(그랑블루·어라이즈 방식).
- 우리 PP_Toon에 깊이로 걸 수 있다.

**색 (신카이 느낌)**
- 해 질 녘 빛, 블룸, 할레이션
- 블룸 뒤에 LUT를 건다.
- 출처: [분석 글](https://colorculture.org/your-name-cinematography-analysis/)

### 3-4. 툰 셰이딩 방식 고르기

| 방식 | 비용 | 장점 | 단점 | 판단 |
|---|---|---|---|---|
| 지금 PP_Toon (후처리) | — | 이미 됨, 한 곳에서 조절 | BaseColor 나누기라 안개·반투명·빛 고리에 약함 | 유지하며 다듬기 |
| **Substrate Toon BSDF** (5.8 실험) | 중간 | 재질마다 툰(바닥 반사 툰, 빌보드는 툰 없음), 모든 빛·Lumen GI와 함께 동작, 디더링·해칭 | 실험 기능. Blendable GBuffer 필요. Python 재질 코드 수정 | **브랜치에서 방 하나 시험** |
| 물리 기반 셀 셰이딩 (Jumpeter) | 중간 | 엔진 빛 그대로 + 이미지 기법 | 프로젝트 파일 라이선스 [미확인] | 참고 |
| 엔진 포크 셰이딩 모델 | 높음 | 완전 제어 | 엔진 업데이트마다 다시 적용 | 비추천 |
| Toon Studio Lite (Fab 무료, 5.8 전용) | 낮음 | 액터 하나, 3가지 프리셋, 약 1ms | NoAI 표시. **Fab에 "AI로 만듦: 예" 표시 → AI 생성 팩 금지 규칙과 충돌, 쓰지 않음**(ref-toon-styles §, 11-30 확인) | ~~PP_Toon과 나란히 비교~~ |

출처:
- [UE 5.8 릴리스 노트](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes)
- [Substrate NPR 튜토리얼](https://forums.unrealengine.com/t/community-tutorial-create-a-material-with-substrate-npr-shading-in-unreal-engine-5-8/2729374)
- [Jumpeter](https://80.lv/articles/tutorial-physically-based-cel-shading-in-unreal-engine-5)
- [Toon Studio Lite](https://forums.unrealengine.com/t/rafasc-toon-studio-lite-free-toon-shader-ue5/2848674)

외곽선:
- 깊이 + 법선 Sobel을 쓰고, 거리에 따라 두께를 바꾼다.
- 캐릭터 빌보드는 **Custom Stencil**로 뺀다.
- 출처: [Tom Looman](https://tomlooman.com/ue4-outline-post-process)

### 3-5. 데포르메 모델링 규칙
- 모서리는 자연스러운 것보다 크게 깎는다. 다만 만화처럼 보일 정도까지는 가지 않는다. 보여 주고 싶은 물건은 과장한다. [80.lv](https://80.lv/articles/creating-neo-s-apartment-diorama-in-blender)
- 소품은 조금 크게 만들고, 사람 크기 모델 옆에서 맞춘다. 같은 모델을 다시 쓴다. [80.lv](https://80.lv/articles/herbalist-s-cabin-stylized-modeling-and-props-creation-tips)
- 면을 살짝 울퉁불퉁하게 해서 빛과 반사를 고르지 않게 한다. 회색 상자를 일찍 엔진에 넣는다. [80.lv](https://80.lv/articles/working-on-stylized-interior-silhouettes-materials-lighting/)
- 길티기어 Xrd: 2D와 3D의 어긋남을 하나씩 찾아 고친다. 셀 셰이더에 맞춰 모델을 만든다. [GDC 2015 슬라이드](https://www.ggxrd.com/Motomura_Junya_GuiltyGearXrd.pdf)
- 우리 키트 Toon 손잡이(베벨 3cm, 틀 14cm, 부품 적게)가 이미 이 방향이다(building-layout §24).

### 3-6. 발표·강좌 목록

| 제목 | 행사 | 핵심 | 링크 |
|---|---|---|---|
| 블루 아카이브 2.5명 3D 배경 | NDC 2025 | 목적 먼저, 단순/복잡 나누기, SD 절차 텍스처 | [4Gamer](https://www.4gamer.net/games/519/G051983/20250625011/) |
| 3D Toon Rendering in Hi-Fi RUSH | GDC 2024 | 디퍼드 툰, 환경 포함 60fps | [GDC Vault](https://gdcvault.com/play/1034330/3D-Toon-Rendering-in-Hi) |
| Genshin: Crafting an Anime Style Open World | GDC 2021 | 애니 화풍 기둥, 파이프라인 | [GDC Vault](https://gdcvault.com/play/1027538/-Genshin-Impact-Crafting-an) |
| GuiltyGearXrd's Art Style | GDC 2015 | 2D→3D 어긋남 고치기 | [슬라이드](https://www.ggxrd.com/Motomura_Junya_GuiltyGearXrd.pdf) |
| UE Stylized Rendering Insights from Japan | Epic 2023 | 스타일화 종류, 툰 + Nanite·Lumen | [Epic](https://dev.epicgames.com/community/learning/talks-and-demos/7evy/unreal-engine-stylized-rendering-insights-from-japan) |
| UE5 Graphics: Deep Insights From Japan | Unreal Fest Seoul 2025 | UE5 그래픽 노하우 | [Docswell](https://www.docswell.com/s/EpicGamesJapan/K6E4V7-2025-10-14-222925) |
| Lumen으로 아름다운 라이팅 (스퀘어에닉스) | Unreal Fest Tokyo 2025 | 빛을 보는 눈 | [GameBusiness](https://www.gamebusiness.jp/article/2025/12/27/25892.html) |
| 그랑블루 리링크 배경 3D | CGWORLD 2024 (기사) | 거리별 채도, 연출 목적 구름 | [CGWORLD](https://cgworld.jp/article/202405-cgw309-relink02.html) |
| 낡은 일본 교실 UE4 (모듈식) | 80.lv | 우리 키트와 가장 비슷한 방식 | [80.lv](https://80.lv/articles/making-an-old-japanese-classroom-in-ue4) |
| 애니풍 방 다시 만들기 | 80.lv | 블루 아카이브 방, 소품 많음 | [80.lv](https://80.lv/articles/detailed-anime-inspired-room-recreated-in-3d-with-blender) |
| 빅토리아 판타지 실내 | ArtStation | 실버 팰리스 쪽 장식 | [ArtStation](https://kinanarts.artstation.com/projects/rlxg5m) |
| 애니메이션 스타일 배경 (유료) | 인프런 | Blender + Substance, 방 전체 + 소품 | [인프런](https://www.inflearn.com/course/anime-environment-ma) |

---

## 4. 에셋 (사서 쓰거나 참고)

알아 둘 점:
- 가격은 Fab 페이지에 보인 원화(세금 별도)다.
- 정확한 지원 UE 버전과 등급별 가격은 구매 화면에서만 보인다. **아무것도 사거나 받지 않았다.**
- **"NoAI"** = Fab 페이지의 "Allows usage with AI: No"
  - 게임에 넣는 건 괜찮다.
  - 이 자산이 찍힌 화면을 ComfyUI 가이드에 넣으면 안 된다. 화풍 시안을 뽑을 때는 빼야 한다(art-bible §5).
- Fab 표준 라이선스는 상업 게임에 쓸 수 있다.
- Unity Asset Store 에셋도 다른 엔진에 써도 된다고 Unity가 밝힌다. 조건은 파일을 재배포하지 않는 것이다. 단, 별도 EULA가 붙은 상품은 따로 확인한다. [Unity 지원](https://support.unity.com/hc/en-us/articles/34387186019988-Can-I-use-assets-from-the-Asset-Store-with-other-engines)

### 4-1. 실내 팩

| 이름 | 가격 | AI 표시 | 엔진 | 적합 | 이유 |
|---|---|---|---|---|---|
| [Modular Japanese School – Corridor & Rooftop](https://www.fab.com/listings/65f7d744-1db1-4e2d-8dbb-4f02e29e806a) | 5,595원 | NoAI | UE | **상** | 애니 복도. 푸른·흰 팔레트, 광택 바닥, 모듈 벽·창 |
| [Cartoon anime Japanese school (LIZI)](https://www.fab.com/listings/8941f2ec-cee6-4c0c-9823-48f95584cd19) | 20,013원 | AI 허용 | UE 5.1+ | **상** | 모듈 벽, 교실·복도, 소품 약 200개, 낮·저녁·밤 조명 |
| [Japanese Convenience Store (Anime Stylized)](https://www.fab.com/listings/5d46ae7b-a849-49fb-b455-86c3dd00fead) | 53,374원 | NoAI | UE | **상(매점)** | 선반·냉장고·계산대, 외곽선 후처리 포함. 간판만 한글로 |
| [Stylized Modular Bedroom Interior](https://www.fab.com/listings/983c3782-7fc1-4a27-b704-d01a584a00b4) | 2,793원 | NoAI | UE5 | 중 | 침대·책장 등 25개. 방 가구 싼 시험 |
| [Stylized Anime Interior Environment](https://www.fab.com/listings/06f6c0ff-1c27-4916-9aee-cc6c573e82bf) | 11,998원 | NoAI | UE5 호환 | 중 | 다다미 방. 사감실·옛 별관 참고 |
| [ELVIS 주공아파트](https://www.fab.com/listings/053d1da5-df6a-4e56-bfff-2875d2c70e4a) | 28,015원 | AI 허용 | FBX·glTF | 중 | **90년대 한국 아파트** — 창밖 풍경. 실내 포함 여부 [확인 필요] |
| [School Classroom (MikyMiky)](https://www.fab.com/listings/7c64d6a4-3d15-4936-8570-f634bc1e30be) | 33,353원 | AI 허용 | UE 5.3 | 하~중 | 실사풍. 나중 Real 세트 참고 |
| [PSX Japanese Classroom](https://www.fab.com/listings/ab1c10e8-03f7-4072-94d8-beca048f0890) | 6,660원 | NoAI | FBX | 하 | 형광등·스피커·시계 모양 참고 |
| [School Interior Pack (Lazaris)](https://www.fab.com/listings/1a1fcd9a-22e3-44a1-915a-0a840ed44e16) | 26,680원 | **AI 생성물** | UE5 | 하 | 품질·권리 확인 필요 → 비추천 |

### 4-2. 셰이더·하늘

| 이름 | 가격 | 적합 | 메모 |
|---|---|---|---|
| [Toon Studio Lite](https://www.fab.com/listings/099d8e6a-1b27-4f97-99ce-fb9649b99408) | 무료 | 중 | **UE 5.8 전용**. PP_Toon과 비교용 |
| [Ultimate Celshading PBR](https://www.fab.com/listings/6da1ee48-bc22-4a44-8e02-a8ca53677026) | 133,455원 | 보류 | C++ 소스, 물체별 밴드. Substrate 미지원. 비쌈 |
| [Cel Shader Pro](https://www.fab.com/listings/5e93dcf3-36d1-42bf-9e10-cb529d9f1f78) | 40,027원 | 하 | 리뷰 불만(명암 1단) |
| [Stylized Dynamic Sky](https://www.fab.com/listings/75c76ecf-a0ef-43dc-b9d0-184fc1c53550) | 33,353원 | 중 | 24시간 순환, 해·하늘빛 자동. 창밖 하늘 |

### 4-3. BOOTH (일본)

출품자마다 규약이 다르다. VRChat·MMD 전용인 게 많다.

| 이름 | 가격 | 상업·게임 | 적합 |
|---|---|---|---|
| [教室：イラスト調](https://booth.pm/ja/items/8603553) | ¥2,000 (시험판 무료) | 상업·게임 안 오브젝트 가능, 재판매 금지 | 중 — 그림풍 마감 참고 |
| [教室セット](https://booth.pm/ja/items/5567933) | ¥800 | 영리 가능, 전체 규약 [확인 필요] | 중 — 실사풍, Real 참고 |
| [学園寮 시리즈](https://booth.pm/ja/items/7334233) | ¥388~600 | 게임 가능, 텍스처 재사용 금지 | 하 — 클립 스튜디오 형식이라 옮기기 어려움 |

### 4-4. Unity Asset Store

| 이름 | 가격 | 적합 |
|---|---|---|
| [Anime-Style Japanese Apartment Interior](https://assetstore-fallback.unity.com/packages/3d/props/interior/anime-style-japanese-apartment-interior-289423) | $30 | 중 — 설명이 비어 있음 [확인 필요] |
| [Anime Convenience Store](https://assetstore.unity.com/packages/3d/props/interior/anime-convenience-store-198243) | $30 | 중 — 2021년 판 |

### 4-5. 무료 (CC0 / CC BY)

| 이름 | 라이선스 | 적합 |
|---|---|---|
| [Kenney Furniture Kit](https://www.kenney.nl/assets/furniture-kit) | CC0, 140개 | 중 — 단순한 모양이라 Toon 가구 바탕으로 좋음 |
| [Sketchfab Anime Class Room](https://sketchfab.com/3d-models/anime-class-room-4faa1d57304d446995bc3a01af763239) | CC BY 4.0 (크레딧) | 중 — 비율·창 구성 참고. 21.7만 삼각형이라 무거움 |
| KayKit 가구 | CC0 | 중 |
| Quaternius 가구 | **QAL v1.0**(상업 가능·표기 불필요·재배포 금지 — CC0 아님, 11-30 확인) | 중 |

텍스처:
- 테라조·벽지·징두리용 스타일화 무료 자료는 거의 없다.
- 셀 셰이딩에는 단순한 색면 텍스처가 맞다. 그래서 **UE 재질로 직접 만들거나 Sampler·ComfyUI로 뽑는 게 빠르다.**

### 4-6. 에셋 추천 순서
1. ~~Toon Studio Lite~~ — "AI로 만듦: 예" 표시라 [폐기] (11-30).
2. **Kenney Furniture Kit** (CC0): 방 가구 상자를 바로 바꾼다.
3. **Corridor & Rooftop** (5,595원): 애니 복도 기준 그림. 싸다.
4. **LIZI 애니 학교** (20,013원): 소품 200개. AI 허용이라 화풍 시안에도 쓸 수 있다.
5. **애니 편의점** (53,374원): 매점을 거의 그대로 만든다.

구매는 사용자 승인. 1·2번은 무료지만 내려받기 전에 확인한다.

---

## 5. 우리 기숙사 적용 계획 [후보]

| 순서 | 할 일 | 비용 | 근거 |
|---|---|---|---|
| 1 | **빛 고리 + 노출 고정**: 밴드는 해·창빛에만, 천장 등은 부드럽게 + rect light. EV100 고정 | 낮음 | 블루 프로토콜, 하이파이 러시 |
| 2 | **창빛 줄기**: 볼류메트릭 안개 + 창 빛 + 먼지 | 낮음 | 원신, 지브리 장면 |
| 3 | **재질 3종**: 나무 바닥·징두리·인조석. "큰 그라데이션 + 모서리 + 큰 디테일만" 재질 함수 | 중간 | 80.lv, 블루 아카이브 NDC |
| 4 | **장식·밀도**: 걸레받이·몰딩·게시판·포스터 데칼·소품. "가운데 단순, 둘레 촘촘, 소품 하나만 공들임" | 중간 | 블루 아카이브, 실버 팰리스 |
| 5 | **Substrate Toon 시험**: 브랜치에서 방 하나를 PP_Toon과 나란히 찍기 | 중간 | UE 5.8 |
| 6 | 에셋 시험: Toon Studio Lite 비교, Kenney 가구, (승인 후) 애니 복도 팩 | 낮음 | §4 |

공포 쪽 연결:
- 카툰 날: 실버 팰리스처럼 깨끗하고 밝게. 때 없음.
- 공포 날: 때 데칼, 기운 문틀, 꺼진 빛을 Real 세트와 함께 바꿔 끼운다(§24 약속).
