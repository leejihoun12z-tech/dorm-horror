# 반실사(Stylized Realism) 배경 자료 분석 (2026-11-30) [후보]

> 사용자: "유튜브 영상 더 자세하게 분석하고 관련 영상이나 자료들 더 찾아서 분석해봐".
> 목표: 이환(NTE)·무한대(Ananta)·실버 팰리스 같은 "고밀도 반실사" 배경을 우리 기숙사(UE 5.8, 종이인형 캐릭터)에 맞게 만드는 법.
> 앞 문서: ref-anime-interiors-20261129 · ref-toon-styles-20261130 · look-exploration §15-12(반실사 시험 v1).

## 0. 결론

1. **사용자가 보낸 영상 4편은 반실사 렌더링 강좌가 아니에요.** 무료 에셋 소식 3편과 눈 효과 홍보 1편이에요. 렌더링 기법은 거의 없어요.
2. 그래도 쓸 만한 교훈이 세 개 있어요.
   - **Megascans는 이제 AI 학습까지 허용돼요.** 그러니 "낡은 스캔" 대신 **깨끗한 스캔 표면**을 골라 쓰면 돼요.
   - **Quixel 샘플 환경을 열어 Migrate하면** 프로가 만든 밀도와 조합(묶음 블루프린트·안개 카드)을 그대로 배울 수 있어요.
   - "에셋이 아니라 **요소 간 상호작용**(바람·입자·충돌·실내외 마스크)이 진짜 같음을 만든다"(김예드).
3. 반실사의 실제 기법은 §5 조사에 정리했어요.
   - **배경은 셀로 칠하지 않아요.** PBR + Lumen이고 캐릭터만 툰이에요(이환 Epic 인터뷰·명조 Unreal Fest 공식). 우리 반실사 시험 방향이 맞아요.
   - **"올드함"의 원인은 바탕색(albedo)이에요.** 때 낀 스캔 대신 깨끗한 표면을 쓰고, 남는 스캔은 명암 대비와 잔무늬를 눌러요.
   - **빛은 층으로 쌓아요.** Lumen + 하늘빛 + 반사 위에 그림자·DFAO·국소 보조광·후처리를 얹어요(이환 공식).
   - **색 규칙:** 채도 높은 색은 화면의 10% 아래, 따뜻한 색:차가운 색 = 7:3, 진한 검정 금지(80.lv).
   - **노출:** EV를 −5~+5로 압축해서 밝은 실내 = EV0(ATLUS)으로 둬요.
   - **공포 날:** 배경 채도만 낮추는 방식(P3 리로드 공식)을 그대로 쓸 수 있어요.

## 1. 영상 4편 — 자막 전체를 읽고 정리

> 방법: 내장 브라우저에서 유튜브 "스크립트 표시"를 열어 자막 전문을 읽었어요. 앞서 설명·챕터만 보고 요약했던 걸 바로잡아요.

### 1-1. BBoDX GraphicArena — "퀵셀 메가스캔 전면 무료화, 블렌더에서 사용법" (7분 13초, 한국어)
- **내용**
  - 2026-11-05부터 Megascans 약 23,000개(3D·재질·텍스처·데칼·브러시)가 Fab에서 다시 무료예요.
  - 개인·상업 모두 되고, 언리얼 밖(블렌더·마야·맥스·C4D)에서도 써요.
  - **금지**: 에셋 단독 재판매·재배포, 프로젝트 파일 공유.
  - 영상 속 공지에 "Megascans·Megaplants를 **모델 학습에도 쓸 수 있게** 라이선스가 풀렸다"는 말이 나와요.
  - 받는 법: 무료라도 하나씩 "내 라이브러리에 추가"를 다시 해야 해요. 예전에 받았어도 다시 해야 해요. 깃허브에 한꺼번에 추가하는 스크립트도 있다고 해요.
  - 블렌더로 내보내면 텍스처·디스플레이스먼트까지 자동으로 연결돼요.
- **우리에게**
  - 지금 규칙과 맞아요. 외부 에셋은 git에 안 넣고(=프로젝트 파일 공유 안 함), Megascans는 AI 허용으로 분류해요.
  - **반실사로 가려면 고르는 기준을 바꿔요.** "Urban Japanese School(낡음)" 대신 깨끗한 페인트 회벽, 새 타일, 비닐 장판, 밝은 나무 같은 스캔을 골라요.
  - 한꺼번에 추가하는 스크립트는 남의 코드라 쓰지 않아요. 우리는 이미 Fab API로 필요한 것만 받아요.

### 1-2. Nico Linde — "5 Free Assets for Unreal Engine You MUST HAVE!" (2분, 영어)
- **내용**: 무료 에셋 5개를 소개해요.
  1. Megascans 나무, 그리고 가벼운 대안 Temperate Vegetation: Spruce Forest(바람 애니, 눈 얹기)
  2. City Park Environment(그래픽 부담이 적은 나무, 아주 좋은 물 셰이더)
  3. Epic Zen Garden(새 떼 파티클, 원경용)
  4. M5 VFX Vol2 Fire and Flames(불 90여 종)
  5. 오래된 블루프린트 예제(직접 만든 **안개 판(fog sheet)** 블루프린트)
  - 유료 대안으로 EasyFog(William Faucher)도 소개해요.
- **우리에게**
  - 창밖 원경: 가벼운 나무·새 떼로 "살아 있는 바깥"을 만들 수 있어요(Zen Garden 새는 원경 전용).
  - **안개 판**: 볼류메트릭 포그보다 싸고 연출하기 쉬운 "공기층"이에요. 복도 끝과 창빛 줄기에 써 볼 만해요. 우리 창빛 판(M_LightShaft)과 같은 계열이에요.
  - 불 VFX는 배드엔딩이나 이상현상 후보로만 둬요.

### 1-3. Boundless Entertainment — "Unlock Thousands of Free Assets in Unreal Engine" (7분 44초, 영어)
- **내용**
  - Fab 플러그인을 켜고 Quixel 크리에이터 페이지에서 "무료" 필터를 걸어요. Quixel이 공개한 **샘플 환경 프로젝트**(Dark Ruins, City Sample, Electric Dreams)를 받아 열어요.
  - 그 안의 메시나 **묶음 블루프린트**(여러 스캔을 한 덩어리로 묶은 것)를 오른쪽 클릭 → Asset Actions → **Migrate**로 우리 프로젝트에 옮겨요.
  - 강조점
    - 프로 환경을 열어 보면 "도달해야 할 디테일 수준"이 보여요.
    - 같은 좋은 에셋을 섞어 다시 쓰면 돼요. 바위 50종은 필요 없어요.
    - 안개 카드(fog card)도 쓰여요.
- **우리에게**
  - **묶음 블루프린트(또는 Packed Level Actor)** 방식이 우리 방 키트에 그대로 맞아요. 침대 세트·책상 세트·세면 세트를 한 덩어리로 묶어 방마다 반복해요.
  - 2인실 28칸을 채울 때 이렇게 해야 해요. 지금은 스크립트로 하나씩 놓고 있어요.
  - 샘플 환경을 열어 밀도와 빛 세팅을 보는 공부는 반실사 기준을 잡는 데 좋아요. 받기는 승인이 필요해요(용량이 커요).

### 1-4. 세계관 설계자, 김예드 — "에셋이 문제가 아닙니다. 4분 만에 끝내는 시네마틱 설경의 공식(Easy Snow)" (3분 39초, 한국어)
- **내용**: 유료 Fab 에셋 Easy Snow(약 23,347원, NoAI 표시) 홍보 겸 튜토리얼이에요.
  - 카메라 센트릭: 카메라가 보는 곳에만 입자 밀도를 모아서 최적화해요.
  - 바람·**드리프트**: 겹겹이 날리는 층으로 공간 깊이를 만들어요.
  - **충돌**: 눈이 지형·건물에 튕겨요. "유령처럼 뚫는 눈"을 없애요.
  - **난기류**: 건물을 지나는 바람에 소용돌이를 넣어요.
  - **적설**: 월드 재질을 동기화하고 재질 노드로 대상별로 쌓이게 해요.
  - **마스크**: 실내·실외를 갈라 실내엔 눈이 안 들어오게 해요.
  - 핵심 주장: "같은 에셋을 써도 가짜 같다면 기술이 아니라 **표현의 안목**, 요소 간 상호작용의 문제다."
  - 에셋 출처로 국가유산청(KHS)·한국문화정보원(KCISA) Fab 에셋을 써요.
- **우리에게**
  - 배경이 낡은 일본 학교로 보이는 문제의 다른 반쪽이 **상호작용 부족**이에요. 커튼이 흔들리지 않고, 먼지 입자가 없고, 창빛 속 먼지도, 바깥 날씨도 없어요.
  - 창밖 날씨는 앙상한 벚나무에 마른 잔디, 초겨울이라 **밤 눈**이 공포와 잘 맞아요. 예: "눈 오는 밤 점호".
    - 실내외 마스크로 창 안쪽에는 안 들어오게 해요.
    - Easy Snow는 유료라 승인이 필요하고, NoAI라 게임에만 써요. UE 기본 Niagara로 단순하게 만들 수도 있어요.
  - KHS·KCISA 에셋은 창밖 한국 건물·소품 후보예요. KHS의 상업 사용 조건은 [확인 필요]예요(ref-toon-styles §3 메모).

## 2. 영상에서 바로 가져올 할 일(우선순위)
1. **깨끗한 스캔으로 바꿔 끼우기**: Megascans에서 페인트 회벽, 새 테라초·타일, 비닐 장판, 밝은 원목을 골라 고퀄 한 칸 벽·바닥만 교체해요. 반실사 시험 v2에 써요.
2. **공기층**: 복도 끝과 창빛에 안개 판(fog card), 창빛 속 먼지 입자(Niagara 단순)를 넣어요.
3. **상호작용**: 커튼에 약한 바람 흔들림(정점 애니), 밤 창밖 눈(실내 마스크)을 넣어요.
4. **묶음 단위 배치**: 방 세트를 Packed Level Actor·블루프린트로 묶어 방마다 반복해요(28칸 대비).
5. (승인 후) Quixel 샘플 환경 하나를 열어 빛·밀도 기준을 잡아요.

## 5. 관련 자료 조사 (게임별 제작 방식 · UE5 기법 · 깨끗한 에셋 · 한국어 자료)
> 아래는 따로 맡긴 조사 결과를 정리해 붙여요.

표시: **[공식]** = 개발사·Epic 발표/인터뷰 · **[2차]** = 기사·위키·커뮤니티 · **[추정]** = 화면을 보고 짐작
이 문서는 `docs/plan/ref-anime-interiors-20261129.md`(v2)를 잇는다. 거기 있는 원신·명조 LUT·하이파이 러시·블루 프로토콜·블루 아카이브 내용은 되풀이하지 않는다.

---

### 5-0 결론 5줄

1. **이 장르는 배경을 셀로 칠하지 않는다.** 배경은 PBR + Lumen/레이트레이싱이고, 캐릭터만 툰이다. 이환·명조가 공식으로 밝혔다. 우리 "배경 셀 끔"(DORM_HQ_SR) 방향이 맞다.
2. **"오래돼 보이는" 원인은 빛이 아니라 바탕색(albedo)이다.** 때 낀 스캔 대신 깨끗한 표면을 쓴다. 남는 스캔은 명암 대비와 잔무늬를 눌러 단순하게 만든다. Megascans는 11-05부터 전부 무료이고, AI 사용도 허용됐다.
3. **빛은 "층"으로 쌓는다.** 이환은 Lumen·스카이 라이트·반사를 바탕에 깐다. 그 위에 그림자 3종, DFAO·접촉 그림자, 국소 보조광, 후처리를 얹는다(공식). 거기에 노출 고정, 로컬 노출, 강한 블룸을 더한다. 진한 검정은 쓰지 않는다.
4. **애니 느낌은 색 설계에서 나온다.** 채도 높은 색은 화면의 10% 아래로 둔다. 따뜻한 색과 차가운 색은 7:3으로 나눈다. 그늘은 하늘색이고 밝은 픽셀이 많다. 장면마다 LUT를 쓴다(명조 공식).
5. **밀도는 "좁은 곳에 정보를 꽉"이다.** 젠레스 존 제로의 방식이다(공식). 사는 흔적을 남긴 소품과 게시물을 넣는다. P3R은 이야기가 진행될수록 배경 채도를 머티리얼로 낮췄다(공식). 우리 "공포 날" 연출에 그대로 쓸 수 있다.

---

### 5-1 게임별 배경 제작 방식

| 게임 | 엔진 | 배경 셰이딩 | 캐릭터 | 텍스처·재질 | 빛·GI | 후처리·색 | 밀도·장식 | 출처 |
|---|---|---|---|---|---|---|---|---|
| **이환 NTE** (Hotta) | UE5 (UE4→5) [공식] | PBR. "스타일화된 초현실 현대 도시" [공식] | 툰(NPR) [2차] | PCG로 건물·도로·식생 생성 [공식]. 손그림인지 스캔 정리인지는 미공개 | **Lumen + 스카이 라이트 + 반사**로 간접광 바탕. CSM·DF·화면 공간 그림자를 겹쳐 선명~부드러운 그림자. 볼류메트릭 구름·안개·빛 그림자. **DFAO·접촉 그림자·국소 보조광·라이트맵·후처리**로 다듬음 [공식] | WYSIWYG로 바로 고침 [공식]. 경로 추적 모드(PC) [2차] | 메시 수만 개, 패스트푸드점·편의점 실내에 들어감 [공식] | [Epic 인터뷰 2026-04-27](https://www.unrealengine.com/developer-interviews/crafting-the-urban-open-world-of-nte-neverness-to-everness-with-ue5-across-pc-playstation-5-and-mobile) · [한국어 번역(아카)](https://arca.live/b/nevernesstoeverness/169023671) |
| **아난타** (Naked Rain/NetEase) | **Unity 개조** (프로듀서→인벤) [2차 1곳] | 실사에 가까운 도시 + 셀 캐릭터 [공식: TechRadar 서면 인터뷰] | 셀 셰이딩 [공식] | PCG 도시 생성, 오브젝트 백만 단위 [2차: 游戏葡萄 2023] | 수만 개 광원의 야경 시스템 [2차]. "레이트레이싱 세계" + DLSS 4.5 [공식: 넷이즈 사이트] | 미공개 | 건물 대부분에 들어감. 업데이트 때마다 도시 밀도를 높임 [2차: TGS 인터뷰] | [TechRadar 2025-12-03](https://www.techradar.com/gaming/ananta-developer-interview) · [Kultur 요약](https://kultur.jp/ananta-tgs-interview/) · [游戏葡萄](https://news.qq.com/rain/a/20230824A08K4200) |
| **실버 팰리스** (Silver Studio) | UE5 [공식] | 미공개. "애니 화풍 + 사실적인 그늘·빛" [2차] | 툰 [추정] | 기름때를 일부러 뺀 밝은 빅토리아 (v2 문서) | Nanite·Lumen·VSM·HW RT [2차 위키]. 날씨·비·안개에 레이트레이싱 [공식: Animespiegel] | 미공개 | 구도→건축→실내→소품 순서 (v2) | [Animespiegel 2026-09-11](https://animespiegel.de/interview-silver-palace/) |
| **명조** (Kuro) | UE4.26 개조 + Lumen 이식 | 배경 PBR, 캐릭터·식생 NPR [2차: UFSH2023 정리] | 툰. **GI는 HSV로 채도·명도를 제한**, 노멀을 카메라 쪽으로, 자기 그림자는 뺌 [공식] | "손그림 느낌을 내려고 엔진 물리 기능을 아껴 씀(샘플 수 제한)" [공식] | HW Lumen GI·반사 2ms, RT 그림자 [공식] | **장면마다 LUT**. 가짜 볼류메트릭 안개 판으로 그라데이션 [공식] | — | [UF Tokyo 2025 슬라이드](https://www.docswell.com/s/EpicGamesJapan/58W89L-UE_UFT2025_KUROGAMES) · [영상 31:46](https://www.youtube.com/watch?v=9npJMgz4gAE) · [Epic 인터뷰](https://www.unrealengine.com/developer-interviews/exploring-the-post-apocalyptic-charm-of-asg-open-worlds-in-wuthering-waves?lang=zh-CN) |
| **젠레스 존 제로** | Unity | PBR 기반 [추정] | 툰 | "공간을 넓히지 않고, **좁은 곳에 정보를 꽉**" · 포스터 수백 장, 상품·방송 설정까지 [공식] | — | — | 소품마다 "주민이라면 언제 여기서 뭘 할까?"를 묻고 배치 [공식] | [Animedia 인터뷰 번역(gcores)](https://www.gcores.com/articles/192638) |
| **원신** | Unity 개조 | "PBR 기반 스타일화". 광원·그림자가 바뀌어도 틀어지지 않으려고 PBR을 씀 [공식] | 툰 | 손그림 텍스처 + 반사를 눌러 실사 느낌을 줄임 [2차 분석] | 실내·실외 앰비언트를 따로 둠(interior mesh 마스크) [공식] | 미술팀 금지어: **"더럽다·검다·죽었다·탔다·지글거린다"** [공식] | — | [Unity 2021 발표 정리](https://mp.weixin.qq.com/s/Mq7sx1W7kqX-eb42p9Kzbw) · [GameRes 분석](https://www.gameres.com/901203255.html) |
| **P3 리로드** (ATLUS) | UE4 | 비실사. "데포르메와 리얼리티의 알맞은 비율" [공식] | 툰 | 바닥 타일을 잘게 만들어 스케일 감을 맞춤 [공식] | 시간대마다 라이트맵 서브레벨. 창 모양 마스크를 단 스포트라이트로 창틀 그림자를 가짜로 냄 [공식] | 외곽선 후처리. **이야기가 진행될수록 배경 채도만 낮춤**(머티리얼 기능, 캐릭터는 그대로) [공식] | 기숙사 부엌·옥상·개인실 | [CGWORLD 2024-04-24](https://cgworld.jp/article/202404-cgw308-p3r.html) · [파미통 2023-11-29](https://www.famitsu.com/news/202311/29325647.html) |
| **Extraordinary Ones: Mirage** (NetEase) | 자체 엔진 Messiah | **배경은 사진에 가깝게**, 애니 특징은 얼굴·머리·눈에만 [공식] | 얼굴 노멀 이동, 피부는 PBR + 색 조작 | 표준 PBR 파이프라인 → 외주 가능 | 디퍼드 + 로컬 라이트 | **게임 안 룩데브 도구**(참조 구 + 환경 전환) [공식] | 현대 도시·실내 100개 이상 | [GDC 2022 추정](https://www.gdcvault.com/play/1027597/Technical-Artist-Summit-Finding-Harmony) · [한국어 번역](https://techartnomad.tistory.com/645) |
| 몬길: STAR DIVE (넷마블) | UE5 | — | PBR 기반 커스텀 + 머티리얼만으로 애니 감성 [공식] | — | 캐릭터 쪽: 스카이 라이트 큐브맵 색을 BaseColor에 overlay로 섞어 배경과 맞춤 [공식] | — | — | [UF Tokyo 2026 기사](https://gamemakers.jp/article/2026_11_05_149525/) |

**공통점(종합) [추정]**
- 캐릭터 = 툰, 배경 = PBR 위에 빛 연출과 색 보정. 이환·명조·Mirage·원신 모두 같다.
- 배경을 "애니"로 만드는 손잡이는 셋이다. **(1) 바탕색을 단순하고 깨끗하게 (2) 그늘이 검지 않게 (3) 장면별 색 보정.**
- 실사 스캔을 그대로 쓴 흔적은 안 보인다. 다만 "스캔을 정리해서 썼는지"는 어느 회사도 밝히지 않았다.

---

### 5-2 UE5 기법 자료

적용도 = 우리 기숙사 방(UE 5.8, 1인칭, 실내) 기준. ★3 = 바로 씀.

| 자료 | 날짜·길이 | 핵심 | 적용도 |
|---|---|---|---|
| [80.lv — Anime Art: Vibrant Scenes in UE5](https://80.lv/articles/anime-art-analysis-how-to-create-vibrant-scenes-in-unreal-engine-5) (Yan Ru) | 2025-06-04 글 | ① 채도 높은 색은 화면의 10% 아래 ② 따뜻한 색:차가운 색 = 7:3 ③ 밝은 픽셀(220~250)을 충분히. 진한 검정은 없음 ④ **로컬 노출**: 그림자 대비 0.6~1.0, 디테일 강도 0.9~1.0 ⑤ 블룸은 강하게, 가능하면 Convolution ⑥ 하늘빛은 파랑 또는 청록 | ★★★ 값이 구체적이다. 우리 후처리 볼륨에 바로 넣는다 |
| [Unreal Fest — 라이팅 팁(기무라, 스퀘어에닉스)](https://unrealsummit16.cafe24.com/2025/unrealfest2025/replay/Day2_Yoichi_Kimura_Lighting_Tips_How_to_Understand_Light_feat_Why_CG_Artists_Don%E2%80%99t_Care_about_Light.pdf) · [도쿄판](https://image.docswell.com/s/EpicGamesJapan/ZRED3E-UE_UFT2025_SQEX) | 서울 2025-08-26 · 도쿄 2025-11-15 | ① 노출 고정(Min=Max EV100) ② 화이트밸런스는 기본값, 색은 **빛 색으로** 만든다 ③ 광원 크기(Source Radius)로 그림자 경도 ④ 같은 라이트를 그대로 복사하지 말고 색·크기를 흔든다 ⑤ 검은 판으로 빛을 **빼기** ⑥ 톤매핑을 정한 뒤 빛을 만진다 ⑦ 5.5+ Lumen Hit Lighting | ★★★ 한국어 PDF가 있다 |
| [ATLUS — 아티스트만으로 만드는 에셋 확인 환경](https://www.docswell.com/s/EpicGamesJapan/KPGD92-UE_UFT2025_ATLUS) · [영상](https://youtu.be/hViFIuguO8M) | 2025-11-15 | ① 스타일 게임은 물리 EV(맑은 날 EV14)가 안 맞는다 → **EV를 −5~+5로 압축** ② 밝은 실내 = EV0, 이때 Emissive 1 = 화면 1 ③ 맑은 날 해 80lux, 실내 5lux 같은 표 ④ 날씨·시간 프리셋 방에서 에셋을 확인 | ★★★ 우리 형광등·창빛 값의 기준표로 쓴다 |
| [명조 레이트레이싱 (UF Tokyo 2025)](https://www.docswell.com/s/EpicGamesJapan/58W89L-UE_UFT2025_KUROGAMES) · [4Gamer 정리](https://www.4gamer.net/games/634/G063420/20251117029/) | 2025-11-15 · 31:46 | ① 캐릭터 GI는 HSV로 채도·명도를 제한한다 ② 캐릭터는 자기 그림자를 빼고 장면 그림자만 받는다 ③ 노멀을 카메라 쪽으로 눕혀 부드러운 간접광 ④ 한쪽 면 판으로 빛을 가리는 트릭 | ★★ 빌보드 캐릭터에 쓴다(그림자 끄기, 간접광 색만) |
| [Fortnite 애니 트레일러 메이킹 (Polygon Pictures)](https://www.docswell.com/s/EpicGamesJapan/59M311-UE_UFT25_PP) · [영상](https://www.youtube.com/watch?v=vG_S6qu-jPY) | 2025-11 | **UE 배경을 그림(美術) 톤에 가깝게:** ① 노이즈 텍스처로 색 얼룩 ② Material Layer로 색을 겹침 ③ 모서리에 손그림 하이라이트 ④ 그늘 안에 그라데이션 ⑤ AO·얼룩 마스크는 Substance로 손으로 그림 | ★★★ "깨끗한데 밋밋하지 않게" 만드는 방법 그대로다 |
| [Stylized Rendering Insights from Japan (Epic)](https://docswell.com/s/EpicGamesJapan/5DEVPV-2023-12-01-082936) | 2023-12-01 | ① 툰은 머티리얼 / 셰이딩 모델 / 후처리 중 골라야 하고, 대부분 엔진을 개조한다 ② VSM·Lumen을 쓰면 Nanite가 유리하다 ③ 스타일 재질이 Lumen 장면에서 맞는지 확인 ④ Emissive만으로 빛을 내면 늦게 따라온다 | ★★ 원칙 확인용 |
| [UE5 Graphics Deep Insights From Japan](https://unrealsummit16.cafe24.com/2025/unrealfest2025/replay/Day1_Noriaki_UE5_Graphics_Deep_Insights_From_Japan.pdf) | 2025-08-25 | Lumen 비용 측정, 작고 센 Emissive는 빛이 들쭉날쭉, VSM·VT·TSR 주의점 | ★★ 성능 기준 |
| [80.lv — First Love (Shinkai풍, UE5.3)](https://80.lv/articles/transforming-first-love-into-3d-environment-with-japanese-aesthetics) | 2024-11-20 | ① 빛 비율과 **옅은 그늘색**만으로 애니 느낌(셰이더 개조 없음) ② 해는 흰빛, 하늘빛에 청록을 살짝 ③ 간접광·스카이 라이트를 올리고 볼류메트릭 산란으로 대비 유지 ④ (선택) 화면 분할 평균색으로 디테일 줄이는 후처리 | ★★★ 우리 S06 빛 방향과 같다 |
| [80.lv — Kitchen 1930 (Kubas)](https://80.lv/articles/detailed-breakdown-of-kitchen-1930-scene) | 2015 (고전) | **"albedo의 명암 대비를 줄여라. 화면 대비는 물체가 아니라 빛과 그늘에서 나온다."** 생성기 텍스처는 손으로 덧칠 | ★★★ 우리 "오래돼 보임"의 직접 처방 |
| [80.lv — Optimal Likeness (Vandenbussche)](https://80.lv/articles/working-with-materials-textures-to-achieve-optimal-likeness) | 2024-01-30 | 넓은 면은 재질 4종 + 트림 1장. Ben Cloward 재질 레이어링. 먼 배경에만 Kuwahara(깊이로 제한) | ★★ 창밖에만 Kuwahara |
| [William Faucher — Lighting Interiors in UE5](https://www.youtube.com/watch?v=0GYyHDuaPcg) | 2023-10-30 · 약 20분 | 경로 추적을 "정답"으로 두고 비교. VSM과 HW RT 그림자 비교. **벽을 안·밖 두 겹**으로, 숨긴 빛 차단판("Influence Lumen when hidden") | ★★★ 방 Lumen 새는 빛 고치기 |
| [Hi-Fi Rush 툰 렌더링 (GDC 2024)](https://www.youtube.com/watch?v=gdBACyIOCtc) | 2024-07-08 영상 | 실내는 "처음엔 그늘" 상태에서 빛 층을 더함. **그림자색 3D 텍스처 볼륨**, 앰비언트 큐브맵 볼륨 | ★ 셀 배경 쪽(참고만) |
| Substrate Toon BSDF (UE 5.8 실험) — [몬길 TA 검증](https://gamemakers.jp/article/2026_11_05_149525/) | 2026-11-05 기사 | "생각보다 쓰기 쉽다". 엔진을 고치지 않고 기존 빛 시스템을 씀. 얼굴 SDF 그림자 조절은 부족 | ★ 배경 셀을 끈 지금은 캐릭터 쪽에서만 볼 가치 |
| [GDC — Anime Style + PBR (NetEase)](https://www.gdcvault.com/play/1027597/Technical-Artist-Summit-Finding-Harmony) | GDC 2022 추정 · [영상](https://www.youtube.com/watch?v=VjiLwjiqN2k) | 셀 셰이딩이 현대 도시 환경 디자인을 막았다 → 배경 PBR로 바꿈. **애니 판정은 얼굴·머리·눈이 정한다.** 룩데브 맵으로 캐릭터×환경을 검사 | ★★ "배경 실사 + 빌보드" 근거 |

**텍스처 단순화 방법 정리 [추정, 위 자료 종합]**
- 실행 중 Kuwahara 후처리는 비싸고 지글거린다. 출시작은 대부분 뺐다(Epic Japan, v2 §3-1).
- 대신 **가져올 때 한 번만** 텍스처를 처리한다. 순서:
  1. 양방향(bilateral) 필터 또는 Kuwahara로 잔무늬를 지운다.
  2. 명암 대비를 줄인다(levels).
  3. 때 색(갈색·회색)의 채도를 낮춘다.
  4. 팔레트 색 쪽으로 색상을 당긴다.
  5. 노멀 세기를 0.3~0.5로 낮춘다.
  6. 거칠기를 평평하게 고른다.
- 그 위에 큰 그라데이션, 모서리 하이라이트, 얼룩 마스크를 얹는다(Polygon Pictures 방식).

---

### 5-3 깨끗한 반실사 에셋 출처

규칙: AI로 만든 팩은 안 쓴다. NoAI 에셋은 게임 안에는 쓰지만, AI 입력(ComfyUI 시안)에는 넣지 않는다. 전체 목록은 `free-assets-20261129.md`를 본다. 아래는 **"깨끗한 현대 실내"만** 새로 골랐다.

| 출처 | 항목 | 라이선스 | AI 여부 | 쓸 곳 |
|---|---|---|---|---|
| **Megascans (Fab)** | [Fresh Plaster](https://www.fab.com/listings/fe79b8de-1e58-4e11-b160-206b4224a80d) · [Wall Plaster](https://www.fab.com/listings/c2a25ffe-92bb-466d-8321-33bab26f275a) (태그 Clean·Smooth) | Fab Standard, 무료(2026-11-05부터 전체) | 스캔이다. **"Allows usage with AI: Yes"**, 11월 약관이 AI 학습까지 허용 | 크림 벽 칠 바탕 |
| Megascans (Fab) | [Vinyl Parquet](https://www.fab.com/listings/44a9d83e-3ffc-4594-9f7e-8da8a05b3e56) (Clean·Interior) · [Rhombus Hexagon Rosewood Parquet](https://www.fab.com/listings/b8074312-5bde-43d4-93df-4ad0c63314ee) (Polished) | 같음 | 같음 | 방 마루(비닐 장판 느낌) |
| Megascans (Fab) | [Parking Garage Concrete Floor](https://www.fab.com/listings/fc44fa07-c010-42c4-bd86-44c8f794208f) (Clean·Polished) · [White Ceramic Tiles](https://www.fab.com/listings/2cabb880-1929-4e69-9a72-5c148c8a45a8) (태그에 Dirty → 정리 필요) | 같음 | 같음 | 계단실·화장실 |
| Megascans 정보 | [Quixel 공지](https://quixel.com/news/update-megascans-are-going-free-again) | 단독 재배포 금지. 게임 안 사용 OK | 스캔 원본. AI 생성 아님 | **AI 입력도 가능해졌다** → 시안 화면 제한이 풀림 |
| **Poly Haven** | `beige_wall_001`(매트 베이지 칠) · `plaster_grey_04` | CC0 | AI 아님(직접 스캔·제작) | 벽 |
| Poly Haven | `laminate_floor_02`·`_03` · `plank_flooring_04` · `herringbone_parquet` · `rectangular_parquet` · `diagonal_parquet` | CC0 | AI 아님 | 방 바닥 |
| Poly Haven | `granite_tile` · `marble_mosaic_tiles` · `grey_cartago_01~03` | CC0 | AI 아님 | 1층 현관·로비 |
| ambientCG | Plaster / PaintedPlaster / Tiles / WoodFloor 계열 | CC0 | 사진·절차 생성. 개별 ID는 [확인 필요] | 대체·혼합용 |
| **Sketchfab** (API로 라이선스 확인) | [Single Room Dorm Room](https://sketchfab.com/3d-models/single-room-dorm-room-208a50596ef4493d95443f967c8cf0f2) (1.57만 면, 미국 대학 기숙사) | CC BY | API에 NoAI 표시 없음 → 페이지 확인 [확인 필요] | 1인실 배치 참고·가구 |
| Sketchfab | [Minimalistic Modern Bedroom](https://sketchfab.com/3d-models/minimalistic-modern-bedroom-4f3db3cb57bd4bce886f7b9a13273a2f) (8.4만) | CC BY | 같음. **텍스처에 빛이 구워져 있음** → Lumen에선 바탕색을 다시 만들어야 함 | 침구·소품 |
| Sketchfab | [Master Black&White Bedroom](https://sketchfab.com/3d-models/master-blackwhite-bedroom-4a2ea32c65dd48fe991f17473c92ede4) (19만, PBR 60장, 빛 굽지 않음) | CC BY | 같음 | 깨끗한 PBR 가구 기준 |
| Sketchfab | [Dorm Room Shared Room](https://sketchfab.com/3d-models/dorm-room-shared-room-interior-6fb162fa270443f797496170160b352e) (10만, 정돈된 2인실) | CC BY | 같음 | 2인실(이미 목록에 있음) |
| Fab 무료 (기존 목록) | Free Furniture Pack(Next Level 3D) · Apartment Tech Props(Dekogon) · ArchViz Interior(Epic) | Fab Standard | **NoAI** → 게임만, 시안 화면 X | 현대 가구·전자기기·실내 빛 교본 |
| Fab 무료 (기존 목록) | Home Interior(Olga Chekunova) · 48 Cozy Interior Props | Fab Standard | AI 허용 | 소품 |

**뺄 것**
- 이름에 Old·Dirty·Worn·Moldy·Flaked가 들어간 표면은 낮(평상) 화면에서 뺀다. 공포 날 데칼과 혼합용으로만 남긴다.
- AI로 만든 팩: 기존 목록의 금지 항목 그대로.

---

### 5-4 한국어 자료

| 자료 | 형태·날짜 | 핵심 | 비용 |
|---|---|---|---|
| [라이팅 팁(기무라) 한국어 PDF](https://unrealsummit16.cafe24.com/2025/unrealfest2025/replay/Day2_Yoichi_Kimura_Lighting_Tips_How_to_Understand_Light_feat_Why_CG_Artists_Don%E2%80%99t_Care_about_Light.pdf) | 언리얼 페스트 서울 2025 | 노출 고정·빛 색으로 색 만들기·빛 빼기 | 무료 |
| [에셋 리뷰 환경(ATLUS) 세션 소개](https://epiclounge.co.kr/unrealfest2025/index.php) | 서울 2025-08-26 | 위 §2 ATLUS와 같음(서울 발표본) | 무료(다시 보기는 에픽 라운지) |
| [<몬길> 다이내믹 라이팅 시퀀스](https://epiclounge.co.kr/unrealfest2025/index.php) (넷마블몬스터 박상혁) | 서울 2025-08-25 | 서브컬처 게임 모듈 배경 라이팅, SDF 캐릭터 라이팅 | 무료 |
| [카툰 렌더링 일곱 개의 벽](https://epiclounge.co.kr/unrealfest2026/session.php?id=d1-t2-s4) | 서울 2026-08-20 | UE 5.6 포크. 구역별 라이팅, 머리카락 자기 그림자 끄기 | 무료 |
| [<몬길> 전학 온 TA의 서브컬처 분투기](https://epiclounge.co.kr/unrealfest2026/schedule.php) (안원철) | 서울 2026-08 | 엔진 개조 없이 머티리얼로 서브컬처 감성. 스카이 라이트 색 섞기 | 무료 |
| [GDC "Anime Style + PBR" 한국어 번역](https://techartnomad.tistory.com/645) | 블로그 2025-11-19 | 배경 실사 + 애니 얼굴, 룩데브 파이프라인 | 무료 |
| [이환 Epic 인터뷰 한국어 번역](https://arca.live/b/nevernesstoeverness/169023671) | 아카라이브 2026-04-28 | 라이팅 층 구성(§1) | 무료 |
| [80.lv — 80년대 한국 아파트(박운주)](https://80.lv/articles/creating-80s-style-korean-apartment-with-realityscan-ue5) | 2023-05-02 (영문, 한국 작가) | 오후 4~5시 해, 2700K 식탁등 + IES, LUT, Slope·Toe로 검정을 덜 어둡게 | 무료 |
| [러셀 — 한국풍 가상공간 UE5](https://fastcampus.co.kr/dgn_online_russell) | 패스트캠퍼스 33시간 | 데칼·Saturation 파라미터·후처리로 한국 거리 밀도 | 유료(실사 쪽) |
| [안콜 — 실사&스타일라이즈 배경](https://coloso.co.kr/products/gamegraphic-ancallclass) · [유튜브 ANCALL3D](https://www.youtube.com/@ANCALL3D) | Coloso 65강 | 트림 시트·타일맵, 스타일라이즈 텍스처링 | 유료 / 유튜브 무료 |
| [김누들 — 캐주얼 배경](https://coloso.co.kr/products/gamegraphic-kimnoodle) | Coloso 37강 | **실사 텍스처 → 캐주얼 텍스처 변환(Designer)**, 텍스처 단순화 | 유료. 강의 일부는 AI 텍스처(Sampler)라 그 부분은 규칙 확인 |

---

### 5-5 우리 방에 적용할 단계별 할 일 (우선순위 순)

1. **표면 갈아 끼우기 (바탕색이 1순위)** — 방·복도의 때 낀 스캔을 §3의 깨끗한 표면으로 바꾼다. 벽은 Fresh Plaster나 beige_wall, 마루는 Vinyl Parquet나 laminate_floor_02를 쓴다. 기존 `import_ext_assets.py`에 목록만 더한다. 확인: 같은 자리 DORM_HQ_SR 전/후 2장.
2. **텍스처 정리 스크립트 (`tools/look/clean_albedo.py`)** — 가져올 때 한 번만 처리한다. ① 양방향 필터 ② 명암 대비 0.6배 ③ 때 색 채도 낮추기 ④ 팔레트 쪽으로 색상 당기기. 노멀·거칠기 세기는 마스터 재질 파라미터로 둔다(노멀 0.4, 거칠기 범위 좁게). 근거: Kubas, Polygon Pictures.
3. **노출·EV 기준표 고정** — ATLUS 방식을 쓴다. 밝은 실내 = EV0, 형광등 Emissive 1 = 1. 맑은 낮 창빛은 EV+3~+4 상당, 밤 복도는 EV−2~−3. 기준은 C++/데이터 표에 둔다. Min=Max EV100으로 고정한다.
4. **후처리 프리셋 "SR_Day"** — 아래 값을 넣는다. 확인: 화면 히스토그램(밝은 픽셀 비율·검정 비율)을 `shoot_light.py`로 찍는다.
   - 로컬 노출: 그림자 대비 0.8, 디테일 강도 0.95
   - Convolution 블룸
   - 스카이 라이트 청록 쪽
   - 톤매퍼를 정한 뒤 LUT 1장
5. **빛 층 다시 쌓기 (이환 구성)** — 아래 층을 순서대로 쌓는다. 확인: 같은 자리에서 층을 하나씩 켠 5장.
   - Lumen + 스카이 라이트 + 반사(창 쪽 Hit Lighting 시험)
   - 그림자: VSM + 접촉 그림자
   - DFAO
   - 창가에 국소 보조광 1~2개, 숨긴 빛 차단판 포함
   - 방 벽을 두 겹으로 만들어 빛 새는 것 막기(Faucher)
6. **색 설계 규칙 문서화** — 채도 높은 색 10% 아래, 따뜻한 색:차가운 색 = 7:3, 진한 검정 금지(최저 명도 바닥값). look-exploration에 [작업값]으로 적는다. 소품 색도 이 규칙으로 고른다.
7. **밀도·사는 흔적 (ZZZ 방식)** — 방 한 칸만 "좁은 곳에 정보를 꽉" 채운다. 손글씨 게시물, 생활 소품 수칙, 이름표, 달력처럼 기숙생 설정이 읽히는 소품을 넣는다. 가운데(빌보드가 서는 곳)는 비우고 둘레만 촘촘하게(블루 아카이브). 소품은 깨끗한 Sketchfab CC BY를 쓴다.
8. **빌보드 맞추기 + 공포 날 손잡이** — 아래 둘을 MPC로 묶는다. 확인 맵은 "룩데브 방" 하나에 참조 구 + 빌보드 + 프리셋 빛으로 만든다(ATLUS·NetEase 방식).
   - 빌보드: 그림자는 받지 않고, 스카이 라이트 색만 overlay로 섞는다(몬길). 간접광은 HSV로 제한한다(명조).
   - 공포 날: 배경 채도와 깨끗함을 낮춘다(P3R 방식). 때 데칼도 켠다.

**모름 / 확인 필요**
- 이환·실버 팰리스의 텍스처 제작법(손그림인지 스캔 정리인지)은 공개되지 않았다.
- 아난타 엔진(Unity 개조)은 인터뷰 한 곳에만 나온다.
- Sketchfab 모델의 NoAI 표시는 공개 API에 없다. 받기 전에 각 페이지에서 확인한다.
- Mirage GDC 발표 연도는 추정이다(2022).


---

## 6. 반실사 실내 키트 후보 — Fab 유료·무료 (2026-11-30, 사용자 "반실사쪽으로 좀 찾아봐") [후보]

조사 방법: Fab에서 기숙사·학교·아파트·복도·화장실 키워드로 32개를 고르고, 상세 정보(개인 가격·NoAI·AI 생성 여부)와 첫 미리보기를 한 장에 모아 봤다(미리보기 그림은 저장소에 넣지 않음, 링크만).
가격은 오늘 개인(Personal) 가격. 할인 때 많이 내려간다(예: Japanese School Dormitory는 11-29에 ₩12,008 → 오늘 ₩40,027).

**결론**
- 사기 전에 **무료부터**: §5-3 깨끗한 표면(Megascans·Poly Haven)으로 반실사 v2를 먼저 찍는다. 그래도 "모양"이 낡아 보이면 그때 산다.
- 산다면 1순위 **Public Hallway Pack**(복도) — 때·손상 정도를 손잡이로 조절 → "낡았지만 다 고친 건 아닌 건물"(§15-8)에 바로 맞음. AI 입력 허용이라 시안 화면에도 쓸 수 있음.
- 2순위 **Japanese Studio Apartment 1 – Single Woman's Apartment**(방 소품·색감) — 따뜻한 색 벽·생활감, "여자 방 색감" 열린 문제의 참고가 됨.
- 3순위 **Japanese School Dormitory – Modular**(건물 뼈대·치수) — 할인 때 사기(₩12천대였음).

| # | 키트 | 개인 가격 | AI 입력 | 맞는 점 | 걸리는 점 | 링크 |
|---|---|---|---|---|---|---|
| A | **Public Hallway Pack** (평점 4.9·46) | ₩40,027 | 허용 | 모듈 복도·방화문·라디에이터, **손상·때 층 조절** | 서양 공공건물 느낌(문·몰딩) | [Fab](https://www.fab.com/listings/10d1b483-4a61-4025-80be-4ce025a64035) |
| B | **Japanese Studio Apartment 1 – Single Woman** (Nimikko) | ₩40,027 | NoAI | 깨끗한 바탕색, 노란 벽·러그·생활 소품 | 원룸(주방 포함) — 기숙사 방으로 줄여 써야 | [Fab](https://www.fab.com/listings/9c51c5f6-37e6-4336-b450-8cf1392b096d) |
| C | **Japanese School Dormitory – Modular** (Nimikko) | ₩40,027 (할인 때 ₩12천) | NoAI | 방 100·샤워·세탁·라운지, 실제 기숙사 바탕 | 외관은 회색 콘크리트, 실내 색은 수수함 | [Fab](https://www.fab.com/listings/c19be8fd-6524-43cf-b45b-8f41e3451135) |
| D | Japanese School Infirmary (Nimikko) | ₩26,680 | NoAI | 청록 벽·커튼 칸막이 — 색 포인트 좋음 | 보건실 한 칸 | [Fab](https://www.fab.com/listings/83d03d9d-5838-4da4-b639-ff6264b6c804) |
| E | Japanese School Restroom (Nimikko) | ₩20,006 | NoAI | 타일 화장실·세면대 → 샤워실·화장실 칸 | 남자 소변기 포함(빼면 됨) | [Fab](https://www.fab.com/listings/1ff5907d-bc02-418e-90aa-42fe4383282f) |
| F | Interior Toolkit (평점 4.9·127) | ₩40,027 | 허용 | 밝고 깨끗한 범용 실내 모듈 | 서양 주택풍, 기숙사 특색 없음 | [Fab](https://www.fab.com/listings/0371aa66-9c47-46cd-9ff2-0a6e70bd2498) |
| G | Modular Apartment Interior (Replex) | ₩40,027 | 허용 | 깨끗한 현대 아파트 | 모델하우스 느낌 | [Fab](https://www.fab.com/listings/f257f3e3-afd9-47cb-951e-97acff2dda05) |
| H | Anime Classroom Asset Pack | ₩33,353 | NoAI | **애니풍 반실사 그대로**(주황 노을빛 교실) — 룩 참고 | 교실뿐 | [Fab](https://www.fab.com/listings/9430d946-2992-4004-a1bd-8249f37ec377) |
| I | Dormitory / Bedroom 90s (SGH) | ₩40,027 | NoAI | 2층 침대·90년대 방 — 밤 공포 날 쪽 | 어둡고 낡음 = 지금 문제와 같은 방향 | [Fab](https://www.fab.com/listings/7eb383ed-01f9-4172-81a7-ef4c00250b71) |
| J | ELVIS Old Korean apartment pack 01 | ₩50,704 | NoAI | 한국 아파트 단지 외관 → 창밖 풍경 | 실내 없음 | [Fab](https://www.fab.com/listings/aeb3373c-f625-4d7d-bd21-0870fa388de6) |
| K | Asian Dormitory Prop Pack | ₩0 표시(검색엔 $14.99) [확인 필요] | NoAI | 신발장·우편함 소품 | 소품만 | [Fab](https://www.fab.com/listings/42bf28af-4c79-4646-a393-d2249f037347) |
| L | Japanese Classroom – Realistic | ₩26,680 | NoAI | 밝은 교실, 깨끗한 바탕 | 교실 | [Fab](https://www.fab.com/listings/0899a9a3-e060-4c2e-b6c2-e8d6cd8e78e8) |

**뺀 것**
- AI 생성 표시: Apartment Interior Modular Kit, Post Soviet Hospital Corridor → 규칙상 제외.
- 비싸거나 범위가 넓음: Japanese School Mega Pack ₩200,189, Student Apartment Interior(Leartes) ₩120,108 — 지금 단계엔 과함.
- 장르가 다름: 한식당·편의점 2종·호텔 로비·애니 도시 외곽·모던 원룸류(22·23·24·26·27·30·31) — 기숙사와 거리 멂.

**주의**
- NoAI 키트(B·C·D·E·H·I…)는 게임 안에는 쓰되 ComfyUI 시안 화면에 넣지 않는다.
- 유료 키트 텍스처도 반실사 쪽으로 가려면 §5-5 ② 바탕색 정리는 똑같이 필요하다. 키트는 "모양·치수·바탕색이 깨끗한 출발점"을 사는 것.
- 구매는 사용자 승인 후에만.
