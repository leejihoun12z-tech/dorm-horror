# 작가 태그 섞기 후보 (2026-11-29, [후보] · 시험 전)

사용자 11-29: 「여러 명을 약하게 섞는 것만 허용 · 인기 많은 작가 리스트」. 규칙은 art-bible 결정 기록 11-29.
- 태그는 Anima가 아는 이름표(대니부루식)로 씀. 모델이 실제로 아는지는 한 명씩 시험해서 확인.
- 사용 전 확인: 그 작가가 AI 사용을 공개적으로 거부했으면 뺌 [확인 필요 — 시험 전에 한 명씩].
- 우리 방향 = 다정한 미인 · 무광 · 진한 두 단 그림자 · 굵고 고른 선(베스트 = 잠옷 모히토 · 팔척 P1-1).

| 묶음 | 태그 | 그림체 특징 | 우리에게 가져올 것 |
|---|---|---|---|
| A 부드러운 셀·일상 | ningen mame | 차분한 색 · 일상 옷 · 귀여운 얼굴 | 무광 · 생활감 패션 |
| | kantoku | 맑은 눈 · 부드러운 칠 | 눈 · 얼굴 |
| | torino aqua | 깔끔한 애니 셀 | 또렷한 셀 그림자 |
| | sho (sho lwlw) | 가는 선 · 부드러운 색 | 선 정리 |
| B 성숙한 미인·몸매 | tiv | 어른스러운 미인 · 몸매 | 마망·정실 같은 성숙한 얼굴과 몸 |
| | mochizuki kei | 성숙한 몸 · 단순한 그림자 | 몸 비율 · 간단한 명암 |
| | mignon | 깔끔한 선 · 성숙한 얼굴 | 얼굴형 |
| | ciloranko | 진한 색 · 성숙함 | 진한 그림자 |
| C 분위기·채색 | hiten | 물감 느낌 채색 · 밝음 | 칠의 질감 |
| | rella | 차가운 분위기 · 칠 | 분위기 |
| | lack | 판타지 · 파스텔 | 장식 |
| | as109 | 어두운 분위기 | 밤 단계(3·4) |
| | kawacy | 강한 대비 · 연출 | 밤 단계(3·4) |
| | fuzichoco | 장식 많은 판타지 | (장식 과다 — 낮은 비중) |

## 시험 순서
1. 한 명씩: 팔척 P1-1 밑그림 고정 + 태그 1개(세기 1.0) → 모델이 아는지·어떤 느낌인지.
2. 섞기 3안 (한 명당 0.2~0.4, 지금 L5 0.4 바탕):
   - 섞기 ① 다정한 미인 = tiv · ningen mame · torino aqua
   - 섞기 ② 성숙한 셀 = mochizuki kei · mignon · kantoku
   - 섞기 ③ 분위기 = tiv · hiten · rella
3. 결과가 한 작가와 닮으면 그 비중을 줄임 → 고른 섞기로 여러 장 → 20~30장 골라 우리 로라.

## 대표 그림 (2026-11-29 사용자 「각 대표 이미지 · 내가 고를게 · 더 다양하게」, 사람 고르기 전)
후보 36명 + 태그 없음 = 37장 · 같은 팔척 글·같은 시드·로라 없음 · 태그 하나만 · 우리 모델로 새로 그림.
- 1판 전신 `assets/art_src/dorm/artist_reps_20261129/` — 절반쯤 한 장에 두 명으로 나옴.
- 2판 `artist_reps_bust_20261129/_sheet_1.jpg`·`_sheet_2.jpg` — 상반신으로 지시했으나 대부분 전신으로 나옴 · 한 명씩은 나옴 → 고르기용.
- 같이 돌린 로라 섞기 2차 `style_mix2_20261129/_sheet.jpg` — 차이 작음(Nya 모델 쪽만 조금).

- 11-29 사용자 「너무 작아서 안 보여」 → 크게 보는 고르기 사이트 https://claude.ai/artifact/EZuySaA1d63uiX883HPMYo (전신·상반신 두 장 나란히 · 누르면 원래 크기 · 고른 것 저장 = db `artist_picks`) · 자료 도구 `tools/dorm_comfy/build_artist_reps_site.py`

## 2판 — 요즘 작가 · civitai (2026-11-29 사용자 「다 별로 · 너무 올드 · 00~10년대 그림 · 아줌마 같아」 → 「아직 뽑지 말고 작가 리스트·대표 그림 먼저」 · 「아니마 별로야? civitai에서도」)
- 1판 36명은 대부분 2000~2010년대 작가 → [폐기]. 아줌마 느낌 원인 짐작(시험 전): 얼굴 글 「motherly smile · half-lidded eyes」 · 두 번째 단계의 「dark moody · muted colors」 · 옛 작가 명단. 원인 시험 `tools/dorm_comfy/gen_modern_test.py`(V0 지금 · V1 얼굴 젊게 · V2 연도 태그 · V3 옛 그림 부정어 · V4 더 젊게)는 사용자 「아직 뽑지 말고」로 멈춤(V0 한 장만 나옴).
- 고르기 사이트 https://claude.ai/artifact/1rXVhjSnHxM4zYJekHVLRv — 단부루 2024-01~2025-10 달마다 인기 그림(전체 이용가·약간 아슬, 1girl) 1,890장 → 인기 3달 이상 · 첫 그림 2016년 이후 · 그림 150장 이상 = 104명 (`style_survey_20261129/danbooru_artists_2024_2025.json`) · 대표 그림 = 세이프부루 링크(남의 그림은 받지 않음) · 고른 것 db `artist_picks2`.
- civitai(11-29): 아니마는 지금 애니 기본 모델 중 받은 수 최상위(아니마 기본 31.7만 · 아니마 기반 모델 다수) → 「아니마가 별로」라기보다 글·채색 단계·작가 명단 쪽이 유력 [확인 필요 — 시험 전]. 새 기본 모델 MOSS Image(10월)도 나옴. 후보 모델 27 · 작가 하나를 베끼지 않은 그림체 로라 16 (`style_survey_20261129/civitai_models_loras.json`) · 「그림 판매」 허용(✓)만 게임에 씀 — AnimaYume · One obsession · AnimaIka · Kirazuri · MossYume 등은 ✗. 고른 것 db `civ_picks`.
- 작가 한 명 그림으로 학습한 civitai 로라(예: shexyo · ratatatat74 · yd · meion · ningenmame style)는 「남의 그림 학습 금지」 규칙과 같은 문제 → 안 씀 [작업값].
- 11-29 사용자 「하나하나 들어가서 보기 불편 · 작가마다 대표 그림 3장」 → 보기 페이지 `tools/dorm_comfy/style_survey_20261129/artist_viewer.html`(작가마다 2024년 뒤 점수 높은 2장 + 최신 1장 · 단부루 그림을 받지 않고 주소로만 불러옴 · 단부루는 참조 주소 없는 요청을 막아서 파일로 열면 안 보임 → `python -m http.server 8794 --bind 127.0.0.1`로 열기) · 고른 것 = 그 크롬 창 localStorage `picks`(사이트에서 고른 8명 미리 표시)
- 11-29 사용자 고름 10명: shexyo · leviathan (hikinito0902) · hood (james x) · re0n · rucarachi · hintobento · deyui · nia (nia4294) · ratatatat74 · mochitsuki karen (1판에서 ebora · reus · nvl은 다시 뺌).
- 11-29 사용자 「X·픽시브에서 · 19 포함 · 최신 · 인기 · 그외 3장씩 · 작가 더 많이 · 안 고른 작가는 빼고 새 작가만」 → 보기 페이지 3판: 고른 10명 + 새 작가 246명. 단부루 2024-01~2025-10 달마다 인기 그림 모든 등급 24,118장에서 다시 추림(인기 3달 이상 · 첫 그림 2016년 뒤 · 그림 150장 이상 · 성우 태그·영상 작가 뺌). 그림 = 최신 1 · 2024년 뒤 인기 1 · 창작(없으면 그외 인기) 1 · 영상은 정지 그림으로 바꿈 · 미성년으로 보이는 태그(loli 등)·고어는 뺌. X·픽시브는 남의 사이트 밖에서 그림을 못 불러와서(픽시브 참조 차단 · X 로그인) 단부루에 올라온 같은 그림을 쓰고, 그림마다 원래 X·픽시브 글 · 작가마다 X·픽시브 계정 주소를 붙임. 모든 등급으로 모으니 19 그림 위주 작가가 많아짐(19 그림 비율 약 90%). 도구 `style_survey_20261129/collect_artists.py` · `gen_viewer.py` · `viewer_tpl.html`.
- 11-29 사용자 「다 골랐어」 → 고른 작가 17명 = 앞서 고른 10명 그대로 + 새 7명: suujiniku · xipa · gainoob · hermityy · flasso · ushikani kassen · plentyofempty. 다음 = 작가마다 AI 공개 거부 확인 → 거부한 작가는 뺌 → 원인 시험(V0~V4)·모델 비교·약하게 섞기는 그리기 전에 사용자 확인.
- 11-29 AI 공개 거부 확인(프로필 소개 · pixiv · X(fxtwitter) · Bluesky · fanbox · Patreon · 링크 모음 — 로그인 없이): **거부 4명 = 뺌** — leviathan (hikinito0902) X 「🚫AI」 · re0n pixiv 「Do not use my illustration for any AI-train」 · rucarachi X 「🚫AI」 · gainoob pixiv·X 「🚫NO AI」 (re0n·gainoob은 pixiv 소개 직접 다시 확인). **애매 1명** — mochitsuki karen Bluesky 「🚫AI不使用 / AI not used」(학습 금지 문구는 아님 · 반AI 쪽으로 보임 → 빼는 쪽 추천). 나머지 12명은 거부 표시를 못 찾음(= 허락이 아님 · 로그인해야 보이는 X 고정글 · Skeb 설정 · 404 계정 3개는 못 봄): shexyo · hood (james x) · hintobento · deyui · nia (nia4294) · ratatatat74 · suujiniku · xipa · hermityy · flasso · ushikani kassen · plentyofempty.

## 3판 시험 그림 (2026-11-29 사용자 「그려」, 정지 그림만 · 사람 고르기 전)
보기 페이지 http://127.0.0.1:8794/pick12/ (이 세션 서버 · 좋아요 = 크롬 localStorage `likes12`) · 그림 `assets/art_src/dorm/modern_test_20261129/` · `artist_pick12_20261129/` (`_sheet_S.jpg` · `_faces_S.jpg` · `_sheet_X.jpg`) · 도구 `gen_modern_test.py` · `gen_artist_pick12.py` · `sheet_grid.py`.
- **원인 시험 V0~V4**(작가 태그 없음 · 시드 2): 얼굴 글에서 「motherly smile · half-lidded eyes」를 뺀 V1부터 덜 늙어 보이고, V4(21살 얼굴 · 작은 얼굴 · 큰 눈 · 연도 태그 · 옛 그림·나이 든 얼굴 부정어)가 가장 젊음 → 아줌마 느낌의 큰 원인 = 얼굴 글 [작업값, Claude 눈 판단]. 아니마 기본 그림체는 여전히 밋밋한 AI 그림 느낌.
- **한 명씩 12장**(V4 글 + 태그 1개 · 세기 1.0 · 무릎 위): 모델이 다 알아봄. deyui·hermityy = 밝고 부드러움 · hood·suujiniku = 또렷한 셀 · hintobento·ushikani kassen = 부드러운 칠 · xipa·plentyofempty = 굵은 선 · ratatatat74 = 갸름하고 성숙 · shexyo = 태닝·글자 새어 나옴(부정어로 막음) · flasso = 모자 그늘로 얼굴이 어두움.
- **약하게 섞기 6안**(3~5명 · 각 0.3~0.5 · 시드 2): 안끼리 차이가 작음 — 세기가 약하면 아니마 기본 쪽으로 돌아감. 시드 2는 피부가 더 짙게 나옴.
- 모델 비교(Nova Anime AM 5.44GB · Hassaku Anima 3.9GB · Nova Anime XL 6.46GB · 셋 다 그림 판매 ✓)는 내려받기 허락 전이라 안 함.

## 4판 — 고른 두 작가 다시 + 모델 비교 (2026-11-29 사용자 「plentyofempty · hermityy 고름 · 잘 안 뽑힌 것 같아 다시 · 모델도 받아 봐」, 정지 그림만 · 사람 고르기 전)
보기 페이지 http://127.0.0.1:8794/two/ (좋아요 = 크롬 localStorage `likes_two`) · 그림 `assets/art_src/dorm/artist_two_20261129/` (`_sheet_<모델>.jpg`) · 도구 `gen_artist_two.py`.
- 안 = P(plentyofempty 1.0) · H(hermityy 1.0) · M(둘 다 0.7) × 시드 4 · 832×1216 → 1.5배(1248×1824) 세기 0.4로 다시 그림 · 얼굴·손 묘사 글 + 손·가방 둘 부정어.
- 받은 모델(11-29, civitai, 로그인 없이): Hassaku (Anima) v1.3 `diffusion_models/hassakuAnimaV1_3.safetensors` 4.2GB · Nova Anime AM v7.0(아니마 2.9B) `diffusion_models/NovaAnimeAMV70.safetensors` 5.8GB · Nova Anime XL IL v19 `checkpoints/NovaAnimeILV190.safetensors` 6.9GB.
- **사용 조건 [확인 필요]:** civitai 표시는 셋 다 「그림 판매 ✓」인데, **Nova 두 모델 설명 글에는 「손대지 않은 생성 그림은 상업 사용 금지(손본 것은 가능)」**라고 적혀 있음 → 게임에 쓰려면 반드시 손보는 단계(우리 로라·리터치)를 거쳐야 함. Hassaku는 「License: Anima」(바탕 모델과 같음).
- Claude 눈 판단 [작업값]: **아니마** = 두 작가 차이가 가장 잘 보임(P 굵은 먹선·흑백 대비 · H 부드럽고 밝음) · **Hassaku** = 자체 그림체가 강해 P·H·M이 거의 같아짐(광택 있는 옷 · 깔끔) · **Nova AM** = 얼굴이 가장 어리고 귀여운 가챠 그림체 · 작가 차이 약함 · 키 큰 몸 비율이 줄어듦 · **Nova XL** = 글을 덜 따름(빨간 눈 · 짧은 원피스 · 밀짚모자 · 모자 뒤 햇무늬 · 가방 둘) · 작가 차이 약함.

## 5판 — pick12 좋아요 + Hassaku·아니마 (2026-11-29~30 사용자 「pick12에서 고른 것도 했어?」 → 「아니마로도 같이」, 정지 그림만 · 사람 고르기 전)
- 사용자 좋아요(크롬 localStorage): pick12 = V0 시드 2 · V3 시드 1 · xipa 한 명 · 섞기 B·D·E·F(모두 시드 2) / two = Hassaku plentyofempty 시드 1~4 · Nova XL hermityy 시드 2·3. (4판은 사용자가 보낸 그림 두 장만 보고 만들어 pick12 좋아요를 빠뜨렸음.)
- 안(세기 올림): B hood .8 · suujiniku .6 · xipa .5 / D plentyofempty .7 · xipa .7 · hood .5 / E ratatatat74 .8 · nia .6 · shexyo .5 / F deyui · hood · hintobento · suujiniku · hermityy 각 .5 / X xipa 1.0 × 시드 4 × Hassaku·아니마 · 1.5배 키워 다시 그림 → `assets/art_src/dorm/artist_mix5_20261129/` (`_sheet_hassaku.jpg` · `_sheet_anima.jpg`) · 보기 http://127.0.0.1:8794/mix5/ (좋아요 `likes_mix5`) · 도구 `gen_artist_two.py --set5`.
- Claude 눈 판단 [작업값]: Hassaku = 세기를 올려도 다섯 안이 비슷함(Hassaku 자체 그림체가 덮음) · 아니마 = 안마다 차이가 보임(X xipa = 굵은 선·평평한 색 · E = 붉은 피부 톤 · D = 색이 옅고 얼굴 대비 약함) · **xipa가 들어간 안은 가슴이 둥근 풍선 모양으로 커짐**(자연스러운 모양 규칙과 어긋남 → 쓰면 xipa 세기를 낮추거나 부정어 보강).

## 지금까지 고른 것 전체 (2026-11-30 사용자 「mix5·two 다 선택 · 지금까지 고른 것 리스트업」) · 모음 그림 `assets/art_src/dorm/liked_all_20261130.jpg`
- 작가 17명(보기 페이지 고르기): 쓸 수 있음 12 = shexyo · hood (james x) · hintobento · deyui · nia (nia4294) · ratatatat74 · suujiniku · xipa · hermityy · flasso · ushikani kassen · plentyofempty / AI 거부로 뺌 4 = leviathan · re0n · rucarachi · gainoob / 애매해서 뺌 1 = mochitsuki karen.
- 그림 좋아요 13장: 원인 시험 V0 시드 2 · V3 시드 1 / pick12 xipa 한 명 · 약한 섞기 B·D·E·F(시드 2) / two Hassaku·plentyofempty 시드 3 · Nova XL·hermityy 시드 2·3 (Hassaku plentyofempty 시드 1·2·4는 사용자가 좋아요를 다시 뺌) / mix5 Hassaku·B 시드 3 · 아니마·B 시드 4 · 아니마·xipa 시드 3.
- 겹치는 것: 섞기 B(hood · suujiniku · xipa)가 세 번(약한 섞기 · Hassaku · 아니마) · xipa가 한 명·B·D로 다섯 번 · 모델은 아니마 7 · Hassaku 2 · Nova XL 2.

## 6판 — 팔척 전신 · 아니마 + 섞기 B (2026-11-30 사용자 「그려」, 정지 그림만 · 사람 고르기 전)
- 섞기 B = hood (james x) .8 · suujiniku .6 · xipa .4 (풍선 가슴 때문에 xipa를 .5 → .4로 낮추고 「balloon · spherical · round breasts」 부정어 1.3) · 팔척 H2 옷·몸 · P1 손 모음 · 전신 · 시드 10 · 1.5배 키워 다시 그림 → `assets/art_src/dorm/hachi_b_20261130/` (`_sheet.jpg` · `_faces.jpg`) · 보기 http://127.0.0.1:8794/hb/ (좋아요 `likes_hb`) · 도구 `gen_hachi_b.py`.
- 시드 31415는 두 명으로 나와 `_reject/`로 빼고 42424로 다시 그림.
- Claude 눈 판단 [작업값]: 얼굴은 젊고 요즘 느낌(앞머리 · 또렷한 눈) · 손 모음은 대부분 괜찮음 · 가슴은 여전히 크고 둥근 편인 장(16180 · 77777)이 있음 · 키 큰 느낌은 한 장으로는 약함(이전과 같음).
- 11-30 사용자가 그림 5장을 골라 보냄(글 없음): mix5 Hassaku·B 시드 3 · mix5 아니마·B 시드 4 · 원인 V0 시드 2(작가 태그 없음) · two Nova XL·hermityy 시드 3 · 6판 아니마·B b_11111. 공통 = 일자 앞머리 · 부드러운 미소 · 늘씬한 몸 · 흰 바탕. 모델은 셋(아니마 3 · Hassaku 1 · Nova XL 1)으로 갈림.

## 7판 — 세 방향 더 (2026-11-30 사용자 「세 방향 다 더」, 정지 그림만 · 사람 고르기 전)
- 방향 A 아니마 + B · H Hassaku + B · N Nova XL + hermityy × 자세 4(손 모음 · 모자 챙 · 가방 끈 · 손 흔들기, 표정 다르게) × 시드 3 · 전신 · 1.5배 키워 다시 그림 → `assets/art_src/dorm/hachi_3dir_20261130/` (`_sheet_A/H/N3.jpg`) · 보기 http://127.0.0.1:8794/d3/ (좋아요 `likes_d3`) · 도구 `gen_three_dir.py`.
- Nova XL 1차(N)는 가방 둘 · 가방 글자 · 머리 뒤 햇무늬 · 바닥 깔개, 2차(N2 · 부정어 무게 1.3~1.4)는 색이 형광으로 탐 → 사용자 「둘 다 너무 별로」 → 둘 다 `_reject/`. 3차(N3) = 아니마 글의 무게를 1.1로 낮추고 부정어는 무게 없이 → 깨끗해짐(머리는 여전히 아주 길고 손을 벌리는 자세가 많음).
- 아니마·Hassaku는 자세를 대략만 따름(모자 챙을 잡지 않고 옆에 손).
- 11-30 사용자 「이것도 그림체 별로야」(N3 Nova XL 다시 그린 판) → **Nova XL + hermityy 방향 [폐기]**. 남은 방향 = 아니마 + B · Hassaku + B.

## 결정 (2026-11-30 사용자 「Hassaku로 정해」)
- **그림체 = Hassaku (Anima) v1.3 + 섞기 B (hood (james x) .8 · suujiniku .6 · xipa .4)** [작업값 — 사람 고름 · 다른 캐릭터 맞춰 보기 전]. 이유: 사용자 「아니마 + B · Hassaku + B 둘 다 괜찮은데 큰 차이 없음」 → Hassaku를 고름(Claude는 아니마를 추천했음 — 섞기 비율 조절이 쉽고 로라를 붙이기 쉬움).
- 남는 일: 우리 그림체 로라는 Hassaku 위에서 학습 → Hassaku에 묶임(다른 모델로 옮기면 다시 학습). 사용 조건 = Anima 라이선스(바탕 모델과 같음).
- 다음: 같은 그림체로 다른 메인 캐릭터(뒤통수 입 · 쏙독새 · 초롱아귀) 한 명당 2장 → 유지되면 팔척부터 여러 장 → 20~30장 골라 우리 로라.
- 11-30 맞춰 보기: 뒤통수 입 · 쏙독새 · 초롱아귀 × 시드 2 (Hassaku + B · 832×1216 한 번) → `assets/art_src/dorm/main_hassaku_20261130/_sheet.jpg` · 도구 `gen_main_hassaku.py`. Claude 눈 판단: 그림체가 세 명 모두 고르게 유지됨 · 초롱아귀 피부가 다시 짙은 갈색(태닝 자국이 아니라 피부색) · 쏙독새 깃털 결 머리가 깃털 장식으로 나옴(11-29 1단계와 같은 문제) · 사람 확인 전.
- 11-30 사용자 「좋은데 퀄이 너무 높아서 AI 느낌이 세다」 → 비교 4장(뒤통수 입 · 시드 24680): 지금 / ① 글 바꾸기(셀 2~3단 명암 · 평평한 색 · 굵은 선 + 광택·그러데이션·잔 묘사 부정어) / ② CFG 3 · 24단계 / ①+② → `assets/art_src/dorm/less_ai_20261130/_compare.jpg` · `_compare_face.jpg` · 도구 `gen_less_ai.py`. Claude 눈 판단: **차이가 작음** — ①은 피부 명암이 조금 단순해졌지만 머리 광택·잔 묘사는 그대로, ②는 거의 같음, ①+②는 자세가 바뀜(카미솔을 잡아 내림). Hassaku 자체 그림체가 글을 덮음(5판과 같은 결론) → 글·설정만으로는 부족, 로라·후처리 쪽이 필요 [작업값].
- 11-30 2차 비교(사용자 「딱히 차이가 없어 보이는데」, 같은 그림 3장 · `gen_less_ai.py --round2` → `less_ai_20261130/_compare2.jpg` · `_compare2_face.jpg`): **로라 A 선 위주(minimalist lineart) 0.4 = 차이가 가장 큼** — 광택이 줄고 선이 가늘고 색이 옅어져 덜 매끈함, 대신 롱스커트가 미니스커트로 바뀌고 몸이 가늘어짐 · 로라 B 평평한 색 0.4 = 거의 같음 · 후처리(색 24개 · 어두운 선 굵게) = 얼굴·머리가 뭉개져 실패(지금 방식은 못 씀). Claude 눈 판단, 사용자 확인 전.
- 11-30 사용자 「로라 A도 별로 · 외곽선 두께 · 러프하게 그리는 글 넣거나 다른 방식」 → 3차 4장(`--round3` → `less_ai_20261130/_compare3.jpg` · `_compare3_face.jpg`): Hassaku 굵은 외곽선 = 선만 굵어지고 머리 광택 그대로 · Hassaku 러프 = 잔머리·선이 조금 거칠어짐 · Hassaku 굵은 선 + 러프 = 선이 굵고 거칠어져 매끈함이 줄어듦 · **아니마 굵은 선 + 러프 = 가장 손그림 같음**(글을 잘 따름 — Hassaku는 글을 덮음), 대신 미완성 스케치 같고 머리 장식이 큰 칼날처럼 나옴. Claude 눈 판단, 사용자 확인 전.
- 11-30 사용자 「러프 다듬기 · 지금 러프 세기가 너무 강함」 → 4차 3장(아니마 + B · `--round4` → `less_ai_20261130/_compare4.jpg` · `_compare4_face.jpg`): 선만 손그림 · 러프 약하게 · 러프 중간 — 셋 다 광택이 빠진 깔끔한 손그림 애니 느낌 · 「러프 중간」이 선의 손맛이 가장 보이면서 스케치처럼 지저분하지 않음 [Claude 눈 판단]. 남은 결함 = 머리 장식이 칼날처럼 나옴(캐릭터 글 「claw clip」을 발톱·칼로 읽는 것으로 보임 — 부정어로는 안 고쳐짐 → 다음에 「pearl hair clip」으로 바꿔 볼 것).
- 11-30 사용자 「선만 손그림 ~ 러프 약하게 이 정도」 → 메인 4명 × 두 단계(아니마 + B · 시드 24680 · 832×1216 한 번) → `assets/art_src/dorm/main_rough_20261130/_sheet.jpg` · 도구 `gen_main_rough.py`. Claude 눈 판단: 네 명 모두 광택 빠진 깔끔한 손그림 애니로 고르게 나옴 · 뒤통수 입 칼날 장식 고쳐짐(「pearl hair clip」) · 초롱아귀 피부 = 옅은 태닝으로 돌아옴 · 쏙독새 깃털 장식은 「선만 손그림」에 남음(「러프 약하게」는 거의 없어짐) · 팔척은 키 큰 느낌이 약함(이전과 같음). 사용자 확인 전.

## 결정 다시 (2026-11-30 사용자 「러프 약하게로 가는데 외곽선이 너무 과해짐」)
- **그림체 = 아니마 (anima_aestheticV11) + 섞기 B (hood .8 · suujiniku .6 · xipa .4) + 러프 약하게** [작업값 — 사람 고름]. 앞의 「Hassaku + B」 결정은 [폐기·대체]: Hassaku가 글을 덮어 AI 느낌(광택·매끈함)을 못 줄였고, 아니마는 손그림 선 글을 따름.
- 외곽선: 「러프 약하게」 글의 「bold outlines」 때문에 바깥 선이 너무 굵었음 → 팔척 2장 비교(`gen_main_rough.py --outline` → `main_rough_20261130/_outline.jpg` · `_outline_face.jpg`): 굵은 선 글 뺌 = 보통 굵기 · 가는 선 = 아주 가늘고 옅음 [Claude 추천 = 굵은 선 글 뺌, 사용자 고르기 전].
- 11-30 사용자 「굵은 선 글 뺌」 → 외곽선 확정 [작업값]. 그림체 글을 한 파일로 고정: `tools/dorm_comfy/dorm_style.py`(모델 · 섞기 B · 러프 약하게 · 젊은 얼굴 · 부정어 · `job()`) — 새 그림 도구는 여기서 가져다 씀.
