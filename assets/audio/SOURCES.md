# 소리 출처

| 파일 | 출처 | 권리 |
|---|---|---|
| `fluo_hum.wav` · `liminal_room.wav` · `night_room.wav` | 직접 합성 `tools/audio/make_ambience.py` | 우리 것 |
| `step_tile_0..5.wav` | Vrymaa, "Footsteps High Heels - Pavement, walk & run" — https://freesound.org/people/Vrymaa/sounds/753290/ (고음질 미리듣기 ogg에서 잘라 냄) | CC0 (출처 표시 의무 없음) |
| `step_wood_0..5.wav` | Vrymaa, "Footsteps High Heels - Hardwood, walk & run" — https://freesound.org/people/Vrymaa/sounds/753292/ (고음질 미리듣기 ogg에서 잘라 냄) | CC0 |

자르기: `python -I tools/audio/slice_steps.py <753290.wav> <753292.wav> assets/audio` (원본은 git 제외 — 위 링크에서 다시 받음)
합성 슬리퍼 발소리(`tools/audio/make_steps.py`)는 사용자 "너무 별로"(12-01)로 [폐기·대체].
