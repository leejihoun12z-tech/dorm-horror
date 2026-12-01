# 그림체·디자인은 그대로, 포즈·표정·구도·방향만 바꾸는 방법 — 조사 (2026-12-01, 사용자 「스카우트 보드나 관련 자료 더 찾아봐」 · [후보], 아직 안 돌려 봄)

쓰임: `art-production-plan-20261201.md` 의 빌보드 4면 · 표정 · 대화 일러스트 · 컷신 · 서비스 신.
조건: 기준 그림 = 우리 그림(`main_base_20261130/`)만 참조 · 남의 그림을 참조로 넣지 않음 · 판매 게임(상업) · 이 PC = RTX 5060 **8GB** · 그림 모델 = 아니마(aestheticV11).

## 0. 먼저 알아 둘 것
- **아니마 정체:** NVIDIA Cosmos-Predict2-2B 기반 DiT(2B) · 글 읽는 부분 Qwen3 0.6B · VAE = Qwen-Image VAE. **SDXL이 아니라 SDXL용 ControlNet·IP-Adapter·LoRA는 안 붙음.** 모델은 비상업 조건이지만 **만든 그림은 상업 사용 가능**(README 명시 · 모델을 유료 API·상품 안에 넣는 것만 금지). LoRA 학습은 Base에서. — https://huggingface.co/circlestone-labs/Anima/blob/main/README.md
- **FLUX 계열은 판매 게임에 위험:** FLUX.1 Kontext dev · FLUX.2 dev · klein 9B · 그 위에 만든 USO·UNO·InstantCharacter = 비상업. (klein **4B**만 Apache.) Qwen-Image-2.1도 연구용 ✗.

## 1. 이 PC에 이미 있는 것 (ComfyUI 폴더 확인)
| 있는 것 | 쓸 곳 |
|---|---|
| `qwen-image-edit-2511-Q4_K_M.gguf` + `Qwen-Image-Edit-2511-Lightning-4steps` LoRA + qwen 2.5 VL 글 인코더 + qwen VAE | 말로 고치기(방향·포즈·표정) — **Apache-2.0** |
| `anima-lllite-any-test-like-v2` (아니마용 ControlNet-LLLite) + `comfyui_controlnet_aux`(포즈·깊이 뽑기) | 포즈·구도 지정 (LLLite는 되다 말다 한다는 보고 ~50%) |
| `ComfyUI-AdvancedLivePortrait` · `PixelSmile`(+LoRA) | 표정만 움직이기 |
| `ComfyUI-See-through` | 그림 겹 나누기 |
| `Wan2.2-Animate-14B Q4` | 움직이는 표정·짧은 동작 |

## 2. 방법 비교
| 방법 | 무엇 | 방향(4면) | 포즈 | 표정 | 구도(반신·CG) | 그림체 유지 | 8GB | 상업 |
|---|---|---|---|---|---|---|---|---|
| **A 얼굴만 가면으로 다시**(지금 쓰는 것) | 아니마로 얼굴 자리만 다시 | ✕ | ✕ | ◎ (장산범 5단계) | ✕ | ◎ | ◎ | ✓ |
| **B Qwen-Image-Edit-2511 + Multiple-Angles LoRA** | 「`<sks> back view eye-level shot`」 같은 말로 시점 바꾸기 · 방위 8 × 높이 4 × 거리 3 | ◎ (4면에 가장 바로 맞음) | ○ | ○ | ○ (거리·높이) | △ 실사 3D 렌더로 배워서 조금 3D 쪽으로 바뀔 수 있음(추정) → C로 되돌림 | △ Q4라 느림 [확인 필요] | ✓ Apache |
| **C 아니마로 그림체 되돌리기** | B·E 결과 위에 우리 글·화가 섞기로 다시 그리기 0.3~0.45 | — | — | — | — | ◎ | ◎ | ✓ |
| **D Anima-Role-Ref-KV** | 참조 그림 1장 + 글 → 같은 캐릭터 새 포즈·옷·표정·장면 · 학습 없음 · ComfyUI 노드 포함 | ○ | ○ | ○ | ○ | ○ 큰 변경엔 세부 흔들림 | ○ | 결과물 ✓ (아니마 조건) |
| **E Anima-Control-Pose (Preview-2)** | 뼈대 그림으로 포즈 지정(control-LoRA) | △ | ○ 역동 포즈·손 약함 | — | ○ | ○ | ○ | 결과물 ✓ |
| F comfyui-anima-ipadapter | 참조 그림을 넣는 IP-Adapter(Qwen3-VL-Embedding-2B, +4GB) | ? | ? | ? | ? | 자료 없음 | △ | Apache |
| G Next Scene LoRA (Qwen-Edit 2509) | 카메라를 옮겨 이어지는 다음 컷 | — | — | — | ◎ 컷신 | △ | △ | MIT |
| H AnyPose (Qwen-Edit 2511) | 포즈 참조 그림 1장을 같이 넣어 포즈 옮기기 | — | ◎ | — | ○ | △ | △ | [확인 필요] |
| I 우리 마네킹 렌더 → 포즈 | VRoid·Blender 마네킹을 우리가 렌더해 E·H 포즈 참조로 (남의 그림 X) | ○ | ◎ | — | ◎ | (E·H 따름) | ◎ | ✓ |
| J Emotica (스카우트 11-23 ○) | 그림 1장 → 표정 28개 (얼굴 다시 그리기 / Qwen-Edit) · ComfyUI 노드 · MIT | — | — | ◎ | — | ◎ | ○ | ✓ |
| K 캐릭터 LoRA (장기) | 우리 그림 15~30장으로 아니마 **Base**에서 학습(diffusion-pipe 권장: rank 32 · 2e-5 · `llm_adapter_lr=0`) | ◎ | ◎ | ◎ | ◎ | ◎ | 학습은 [확인 필요] | 결과물 ✓ |
| L 3면도 + 가로선 (스카우트 11-22 ◎) | 앞·옆·뒤를 한 장에 · 눈·어깨·발 높이 가로선을 맞춰 그림 | ◎ | — | — | — | ○ | ◎ | ✓ |
- 쓰지 않음: FLUX 계열·USO·UNO·InstantCharacter(비상업) · PuLID(실사 얼굴용) · SDXL IP-Adapter(아니마에 안 붙음 — NovaAnimeIL·Hassaku 쪽에서만) · Niji 8·Seedream(유료·약관 확인 필요, 스카우트) · Hunyuan3D(금지).
- 알려진 실패: Qwen 편집은 그림체·위치가 조금씩 흔들림(애니 그림 최대 약 13px 밀림 보고) · 뒷모습은 원본에 정보가 없어 모델이 지어냄 → 결국 LoRA로 고정하는 게 안정.

## 3. 스카우트 보드에서 찾은 관련 항목
| 날짜 | 항목 | 판정 | 한 줄 |
|---|---|---|---|
| 11-22 | 앞·옆·뒤 3면도 + 가로선 (@kokushing) | 기숙사 ◎ | 3D 단계보다 그림 단계에서 맞추는 게 10배 쌈 → 4면 그림에도 같은 규칙 |
| 11-22 | Qwen-Image-Edit-2511 = Apache-2.0 (2.1 TailSteer는 비상업 ✕) | — | 지금 PC에 깔린 판이 맞는 판 |
| 11-23 | Emotica — 그림 1장 → 표정 28개 | ○ | 얼굴 다시 그리기 / Qwen-Edit 두 방식 |
| 11-25 | @aimikoda 캐릭터 시트 + FACS 표정 지시 | ○ | 「기쁨」 대신 얼굴 근육 번호(AU)로 표정 지시 → 억지 미소 줄임 · 표정 세트 글에 응용 |
| 11-26 | Niji 8 — 같은 캐릭터 여러 장 | ○ | 유료 · 상업 약관·일관성 [확인 필요] |
| 11-24 | 3D 캐릭터 하루 1명(공용 몸 + 부품) | 기숙사 | 4면을 3D로 굽는 길(지금은 빌보드라 참고만) |

## 4. 추천 순서 (시험 → 결정)
1. **바로 시험(장산범 1명):** B Qwen-Edit-2511(Q4 + Lightning 4단계) + Multiple-Angles LoRA로 앞·왼·오·뒤 + 반신 → C 아니마 0.3~0.45로 그림체 되돌림. Multiple-Angles LoRA는 새로 받아야 함(파일·출처·크기 알려 드리고 받기).
2. 같이 비교: D Anima-Role-Ref-KV로 같은 4면·반신(노드·가중치 새로 받기) → B+C와 나란히.
3. 표정: 지금 A 방식 유지 + J Emotica 시험(28개 목록에서 공통 8개 고르기) + FACS 표정 글.
4. 포즈·CG: I 우리 마네킹 렌더 → E Anima-Control-Pose / H AnyPose.
5. **장기:** 위에서 고른 15~30장으로 캐릭터마다 K LoRA → 4면·표정·CG 모두 이걸로.

## 5. 확인 못 한 것 [확인 필요]
- 아니마 부가 기능(Role-Ref·Pose·IP-Adapter)이 aestheticV11에서 되는지(검증은 Base 1.0 기준).
- Multiple-Angles LoRA가 애니 그림체를 얼마나 지키는지 · 8GB에서 Qwen-Edit Q4 속도.
- sd-scripts의 아니마 학습 지원이 공식에 들어갔는지 · NovaAnimeIL·Hassaku 상업 표시.

출처: 위 표의 링크 + Anima README · Qwen-Image-Edit-2511 https://huggingface.co/Qwen/Qwen-Image-Edit-2511 · Multiple-Angles LoRA https://huggingface.co/fal/Qwen-Image-Edit-2511-Multiple-Angles-LoRA · Role-Ref-KV https://huggingface.co/aladx/Anima-Role-Ref-KV · Control-Pose https://huggingface.co/Claquasse/Anima-Control-Pose · anima-ipadapter https://github.com/Wenaka2004/comfyui-anima-ipadapter · Next Scene https://huggingface.co/lovis93/next-scene-qwen-image-lora-2509 · AnyPose https://huggingface.co/serotoninboi/AnyPose · Emotica https://github.com/deepratna-awale/Emotica · FLUX 비상업 https://bfl.ai/legal/non-commercial-license-terms · 스카우트 `Projects/Scout/notes/daily/2026-11-22-recheck.md`·`2026-11-23.md`·`2026-11-25.md`·`2026-11-26.md`.

## 6. 4면 시험 결과 (2026-12-01 사용자 「4면 시험」 → 「다양하게 시험해서 비교」, 정지 그림만 · 사람 고르기 전)
기준 = 장산범 평가 무대(`main_base_20261130/jangsan_stage.png`) → `assets/art_src/dorm/four_views_20261201/_sheet.jpg` · 도구 `tools/dorm_comfy/gen_four_views.py [A|B|C|D]`. 새로 받은 것: `qwen-image-edit-2511-multiple-angles-lora.safetensors`(fal, 295MB, Apache-2.0, 사용자 허락 12-01).
| 방법 | 결과 [Claude 눈 판단] | 속도(8GB) |
|---|---|---|
| A Qwen-Edit 2511 Q4 + Lightning 4단계 + 각도 LoRA 1.0 | 옆·뒤가 제대로 돎 · 옷·머리·체형 유지 · 그림체가 조금 매끈해짐 · 왼쪽 판은 검은 줄무늬가 안 보임(줄무늬가 반대쪽에 있어서 맞음) | 장당 약 70초 |
| B Qwen-Edit 2511 + Lightning · 각도 LoRA 없이 지시 글 | A와 거의 같은 품질 · 옆모습은 얼굴이 살짝 더 보이는 3/4 쪽 · 뒷모습 깔끔 | 장당 약 70~110초 |
| C A 위에 아니마 0.35 | 선이 우리 그림체 쪽으로 조금 돌아옴 · 대신 팔·손 겹침이 생기는 칸이 있음 | +40초 |
| D 아니마 글만(참조 없음) | 옆·뒤로 돌긴 하지만 옷(치마 길이·탑 모양)·자세가 바뀌고 얼굴을 돌려 정면을 봄 → 4면 세트로 못 씀 · 1차는 글 버그로 세 장이 같게 나옴(`_reject/`) | 장당 약 30초 |
- 결론(추천): **4면은 Qwen-Edit(A 또는 B)로 만들고, 필요하면 C처럼 아니마로 살짝 되돌림.** D(아니마 글만)는 같은 디자인을 못 지킴.
- 방향 이름 주의: LoRA의 「left side view」 = 카메라가 캐릭터 왼쪽에 있음 → 그림에선 캐릭터가 오른쪽을 봄. 게임 빌보드 「왼/오」에 맞춰 이름을 바꿔 써야 함.
- 남은 시험: 다른 캐릭터(머리 장식·비대칭이 많은 뒤통수 입·강시)에서도 유지되는지 · 3/4 각도(front-left quarter) · 아니마 0.25 등 되돌림 세기.
- **사용자 12-01 「A로」** → 4면 = A 방식(Qwen-Edit 2511 + Lightning + 각도 LoRA). 도구 `gen_four_views_char.py <기준 그림 이름> ...` → `four_views_20261201/<이름>/A_left·A_right·A_back.png` · 비교 `_sheet_chars.jpg`.
- 뒤통수 입·강시 시험(12-01): 둘 다 옷·머리색·포니테일·두 갈래 번·소품(노트·게임 패드)이 4면 모두 유지 · 뒷모습에서 라일락 이너·노트 위치 자연스러움 [Claude 눈 판단]. 강시 옆모습은 안경이 옅어짐 · 뒤통수 입 옆모습에서 노트가 사라진 칸 있음(손 뒤 가림).
- **메인 6명 4면 완성 (12-01 사용자 「만들어」):** `assets/art_src/dorm/main_base_20261130/four_views/<이름>/front·view_left·view_right·back.png` + 한 장 `_sheet.jpg`. 이름 규칙: `view_left` = LoRA 「left side view」(카메라가 캐릭터 왼쪽 → 그림 속 캐릭터는 오른쪽을 봄). 팔척 = 긴 생머리·블라우스·치마 · 쏙독새 = 책 더미·긴 체크 치마 · 초롱아귀 = 크롭 후디·숏팬츠 모두 네 방향 유지 [Claude 눈 판단, 사람 확인 전]. 팔척 뒷모습은 머리 넘기는 손이 머리 뒤로 보임.

## 7. 공통 표정 시험 (2026-12-01 사용자 「공통 표정」)
- 1~4차 = 아니마 얼굴 가면 다시 그리기(`gen_common_expr.py`): 세기 0.65 → 눈 잔상 · 0.9 → 눈썹 두 개(원래 눈썹이 가면 가장자리 띠에 걸림) · 가면 넓힘 → 이마 얼룩 · 머리카락 빼고 넓힘 → 속눈썹 뭉개짐·귀걸이 하나 더 (사용자 지적 3번) → 같은 종류 결함이라 **방식을 바꿈**(`_reject/`).
- 5차 = **Qwen-Image-Edit 2511로 그림 전체에 「표정만 바꿔」** → 얼굴만 기준 그림에 섞기는 고개 기울기가 바뀌어 머리 잔상(`_reject/blend`) → **Qwen 그림 전체를 1056×2016으로 키워 아니마 0.3으로 선 되돌림**(`gen_common_expr_qwen.py`) = 겹침·잔상 없음 · 팔척·장산범 웃음·화남 시험 `expr_common_20261201/_test_qwen.jpg`. 바뀌는 것: 고개 기울기가 조금 바뀜 · 장산범 귀걸이 모양 [Claude 눈 판단, 사용자 확인 전].
- **사용자 12-01 「아니 이 표정이 좋다고」 = 아니마 얼굴 가면 4판(v4: 세기 0.9 · 가면 +22/+10 · 흐림 6)으로 확정** — Qwen 판은 「너무 과함」(1판)·약하게 한 2판도 안 씀(`_reject/qwen_*`). v4 결함만 고침(`gen_expr_v4fix.py` · `gen_expr_angler_ear.py`): 팔척 부끄러움·화남·슬픔 = 오른쪽 눈썹 위 원래 눈썹이 남은 작은 자리만 가면 1.0 · 장산범 7장 = 가면 오른쪽을 x 682까지 넓혀 눈꼬리 속눈썹 살림 · 강시 = 끊긴 6장 그림 · 초롱아귀 7장 = 가면에서 오른쪽 귀 자리를 빼고 다시(귀가 지워지고 볼에 얼룩이 남았음). 결과 `main_base_20261130/expressions/<이름>/<표정>.png` · 한 장 `_sheet.jpg`. 남은 점 [Claude 눈 판단]: 초롱아귀 부끄러움·당황 이마에 옅은 갈색 얼룩 · 쏙독새 당황 소용돌이 눈.
- 12-01 사용자 「얼굴이 기준 그림과 달라짐 · 이상해짐 — 니가 봐 봐 정상적인지」 → **아님(Claude 눈으로 다시 봄)**: v4 얼굴 전체 타원 0.9는 얼굴형·옆머리 가닥·볼 홍조·눈 화풍을 새로 그려 다른 사람처럼 보임 — 쏙독새 옆머리가 지워지고 얼굴이 넓어짐 · 초롱아귀 얼굴 각도·눈 크기 바뀜 · 강시 보라 가닥 끊김 · 뒤통수 입 눈 위 머리 가닥 사라짐. 앞서 눈썹·속눈썹만 확대해 보고 얼굴 전체를 기준 그림과 나란히 안 본 것이 놓친 원인.
- 새 시험 `gen_expr_small.py`: **눈썹~눈 띠 + 입만 따로 작게 가면(0.9)**, 얼굴 윤곽·코·볼·머리 가닥은 기준 그림 그대로 → 쏙독새 웃음·놀람·부끄러움 `expr_small_20261201/_test_potoo.png`(맨 오른쪽 = v4 놀람 비교). 얼굴·옆머리·홍조 유지됨 · 표정은 약해짐(웃음 눈이 안 웃음) [Claude 눈 판단].
- 12-01 사용자 「팔척이랑 장산범은 그대로 두고 나머지」 → 쏙독새·뒤통수 입·초롱아귀·강시 28장을 **눈썹~눈 띠 + 입만 가면(0.9)** 으로 다시(`gen_expr_small.py`, 자리 = 기준 그림 위에 겹쳐 그려 확인 · 초롱아귀 귀 뺌 · 눈·입 모양을 글로 분명히 `EXPR2`) · 초롱아귀 화남은 한쪽 눈이 머리에 가려 2번 다시(시드 61003 + 「both eyes visible」). 얼굴형·옆머리·머리 가닥·볼 홍조가 기준 그림 그대로 [Claude 눈 판단 — 기준 그림과 얼굴 전체 나란히 봄]. `main_base_20261130/expressions/` 교체(얼굴 전체 판 = `expr_common_20261201/_reject/face_v4_final/`) · 한 장 `_sheet.jpg`. 팔척·장산범 = 얼굴 전체 v4 판 그대로(사용자).
