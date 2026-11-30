# 소리 출처

| 파일 | 출처 | 권리 |
|---|---|---|
| `fluo_hum.wav` · `liminal_room.wav` · `night_room.wav` | 직접 합성 `tools/audio/make_ambience.py` | 우리 것 |
| `step_tile_0..5.wav` · `step_wood_0..5.wav` | georgisound, "Footsteps_Hallway.wav" — https://freesound.org/people/georgisound/sounds/368834/ (고음질 미리듣기 ogg) · 타일 = 그대로(120 Hz 아래 덜어냄) · 마루 = 같은 걸음에 2.2 kHz 위를 덜어 둔하게 | CC0 (출처 표시 의무 없음) |

| `music_day.wav` · `music_liminal.wav` | 직접 작곡(악보 = `tools/audio/compose_day_theme.py`, 손으로 씀) · 연주 = FluidSynth 2.6.3 + GeneralUser GS 2.0.3 사운드폰트(S. Christian Collins — "개인·상업 음악 제작에 제한 없이") · 리미널 가공 = `make_music_variants.py` 부품 · 만들기 `python -I tools/audio/compose_day_theme.py <fluidsynth.exe> <GeneralUser-GS.sf2> <작업 폴더> game` | 우리 것 |
| `flash_click.wav` | shaunhillyard, "Single mechanical button press" — https://freesound.org/people/shaunhillyard/sounds/830459/ (고음질 미리듣기) · 다듬기 `python -I tools/audio/slice_flash.py <830459.ogg> assets/audio` · 같이 들어 본 후보(안 씀): 187335 · 502506 · 410360 · 557509 · 690300 (사용자 12-01 "6") | CC0 |
| `day_room.wav` | kyles, "morning ambience quiet room" — https://freesound.org/people/kyles/sounds/413852/ (고음질 미리듣기) · 튀는 소리 없는 50초를 이음매 없이 돌게(`tools/audio/make_day_room.py`) | CC0 |
| (음악 시안, 아직 게임에 안 넣음) | Centurion_of_war, "Morning Sky" — https://opengameart.org/node/179462 (`morning_2d.2_0.ogg` 전체 판 · `morning_2d.1_piano.flac` 피아노 판) · 낮·밤 1~5·리미널로 가공 `tools/audio/make_music_variants.py` | CC0 |
| `flicker_burst_0..5.wav` · `flicker_click_0..5.wav` | mmaruska, "Lights Flicker On.wav" — https://freesound.org/people/mmaruska/sounds/232447/ (고음질 미리듣기) · 바탕 잡음을 덜고 켜질 때 "치직" 덩어리 6개·홑 치직 6개 | CC0 |

깜빡임 자르기: `python -I tools/audio/slice_flicker.py --on <232447.wav> assets/audio` · 1차(loganzsound 875944 틱 + TemperMode 484157 지직)는 사용자 "유리잔 부딪히는 소리"로 [폐기·대체] · 함께 받았지만 안 쓴 것: LudwigMueller 202612

낮 방 소리: `python -I tools/audio/make_day_room.py <413852.wav> assets/audio` · 같이 들어 본 후보(안 씀): ciccarelli 568943 창밖 새소리 · jmbphilmes 129442 창 열린 방 (사용자 12-01 "방2")
음악 시안: `python -I tools/audio/make_music_variants.py <Morning Sky 폴더> DormHorror/Saved/AudioPreview/음악` (원본은 git 제외 `DormHorror/Saved/AudioSrc/morning_sky/`)

낮 음악 후보 2차(사용자 "좀 신나는데 계속 듣기 좋을만한", 12-01, 아직 고르기 전 · 모두 OpenGameArt CC0 · 원본 git 제외 `DormHorror/Saved/AudioSrc/day_cand/`):
(사용자 "다 별로" → [폐기]) 1 Quaint Town(neonarkade, /content/quaint-town LOOPABLE.mp3) · 2 Loop Town(Fupi, /content/loop-town) · 3 Hot Springs Town(Kistol, /content/hot-springs-town) · 4 Cozy Puzzle In-Game 1(MintoDog, /content/cozy-puzzle-in-game-1) · 5 Happy Clappy Loop(OwlishMedia, /content/happy-clappy-loop) · 6 Bluebonnet looped(Kistol, /content/bluebonnet) · 7 School Day(KiluaBoy, /content/school-day-rain-sun-loop) · 8 Feel Good Island(Brandon75689, /content/feel-good-island)
직접 만든 곡: `python -I tools/audio/compose_day_theme.py <fluidsynth.exe> <GeneralUser-GS.sf2> <출력>` — 악보는 우리 것(손으로 씀) · 연주 FluidSynth 2.6.3(LGPL) + GeneralUser GS 2.0.3(S. Christian Collins, "개인·상업 음악 제작에 제한 없이") · 둘 다 git 제외 `DormHorror/Saved/AudioTools/`

발소리 자르기: `python -I tools/audio/slice_steps.py --hall <368834.wav> assets/audio` (원본은 git 제외 — 위 링크에서 다시 받음)

이전: craigsmith 480647(CC0) — 사용자 "너무 찌르는 소리"로 [폐기·대체] · 그 전: Vrymaa 하이힐(753290 타일·753292 마루, CC0) — 사용자 "좀 더 또각거리는 거"로 [폐기·대체] (12-01 비교 파일에서 3번 고름)
합성 슬리퍼 발소리(`tools/audio/make_steps.py`)는 사용자 "너무 별로"(12-01)로 [폐기·대체].
