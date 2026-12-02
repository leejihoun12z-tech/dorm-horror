# 바꿀 모델 목록 — 1층 가전·매점 소품 (2026-12-02)

> 사용자 12-02: "세탁기·자판기·전자레인지 좀 저퀄 — 새로 모델링 뽑거나 모델 찾아 쓸 수 있게 리스트 준비해 놔."
> 지금 맵(`Dorm12`)의 이 물건들은 **상자를 쌓아 직접 만든 임시**였어요. **12-02 사용자 "추천 5개 받기" → 자판기·전자레인지·드럼 세탁기·택배 상자·세제 통 받아서 넣음**(`Scripts/ext_props.py`, hq-slice-assets §7). **12-02 2차 "무료 모델 먼저 찾기" → 통돌이·냉동고·정수기·매점 상품 받아 넣음, 충전기는 뺌**(hq-slice-assets §8). 나머지는 아직 후보.
> 조사: Sketchfab 공개 API(라이선스·받기 가능 여부·삼각형 수) + Poly Haven. Fab은 자동 조회가 막혀 일부 상품 페이지만 봤어요 → Fab 무료 상품은 편집기 Fab 창에서 "무료" 필터로 다시 보는 것을 추천.

## 지켜야 할 규칙 (art-bible §5)
- **CC-BY** = 게임 크레딧에 제작자 이름을 꼭 넣음(목록 관리: `assets/` 쪽 출처 파일). **CC-BY-NC·ND는 안 씀.**
- **상표**(코카콜라·산토리·오뚜기·Lays 등)는 우리 가짜 상표 그림으로 다시 칠함.
- Fab **NoAI** 표시 상품은 AI 입력에 넣지 않음(게임에 쓰는 것은 됨). Hunyuan3D 안 씀. Tripo 무료판은 상업 불가(시험용만).
- 새 외부 모델은 **조각별로 따로 세워 크기·앞 방향·반투명 재질·딸린 배경 조각부터 확인**(12-02 건조대 = 13 km 배경 공, 세탁기 = 20 m 바닥판이 딸려 있었음).

## 받아 올 후보 (★ = 추천)
| 물건 | 지금 | 후보 | 라이선스 · 크기 | 메모 |
|---|---|---|---|---|
| 드럼 세탁기 | 상자(쌓은 세탁기) | ★ [Washing Machine (goldie)](https://sketchfab.com/3d-models/a27aa928a6664473a0ebfbe2c7f72b23) · [Washing Machine (re1monsen)](https://sketchfab.com/3d-models/d81d81853a9f478ca9fac019eabcf453) | CC-BY · 5.2k / 21k 삼각형 · 4K | goldie = 낡은 느낌(공포에 맞음), 서양식 |
| 건조기 | 상자 | [Modern Clothes Dryer](https://sketchfab.com/3d-models/ea0080f2433b41578145944a3d0b350c) | CC-BY · 1.7k · **NoAI 표시** | 쌓는 무료 세트는 못 찾음 |
| 통돌이 | 상자 | 무료로 쓸 만한 것 없음 | — | **직접 모델링(Blender) 추천** — 모양이 단순 |
| 음료 자판기 | 상자 | ★ [Red Japanese Vending Machine](https://sketchfab.com/3d-models/a8a6874f62da478f8572554959d3c62e) · [Japanese Vending Machine](https://sketchfab.com/3d-models/4768555100004c75b5167d1aa02c683b) | CC-BY · 39.6k / 155k(무거움) | 음료 견본 그림은 가짜 상표로 다시 칠함 |
| 전자레인지 | 상자 부품 | ★ [Microwave Oven (aqpetteri)](https://sketchfab.com/3d-models/5af99db17fb645bba7e55ace9e7b6b34) · [Microwave Oven (Mustafa97)](https://sketchfab.com/3d-models/3421e492257f40959859104f46128304) · [Poly Haven vintage_microwave](https://polyhaven.com/a/vintage_microwave) | CC-BY 1.3k · CC-BY 2k · CC0 8.1k | Poly Haven 것은 다이얼식 옛 모양 |
| 아이스크림 냉동고 | 상자 + 유리 | 무료로 쓸 만한 것 없음 | — | 직접(상자 + 유리 뚜껑 + 안 아이스크림) |
| 매대 + 상품 | 철제 선반 + 색 상자 | ★ [Store Shelves(모듈형)](https://sketchfab.com/3d-models/8406794ee19b4af49e0ccc02d1132915) · 상품 [Soda Cans](https://sketchfab.com/3d-models/4e0be610db9646929d8be84491f1a72f) · [Food Collection](https://sketchfab.com/3d-models/969b4e6ef7444650ba8a22a46d57ff43) · 컵라면 [참깨라면](https://sketchfab.com/3d-models/96afb216ea5749edb299df70c0a3f87c) | 모두 CC-BY · 81k / 14k / 31.8k / 16k | 컵라면 = 오뚜기 상표 → 그림 교체 |
| 음료 냉장고 | 모델 있음(sf_commercial_fridge) | [Commercial Fridge](https://sketchfab.com/3d-models/2174e1e4f1f24f1a95aa110ee060f473) | CC-BY · 2.9k | 지금 것 괜찮음 — 보류 |
| 금전등록기 / POS | 상자 | ★ [POS terminal](https://sketchfab.com/3d-models/91c277a25bc34c5bbd080cd1e74161cb) · [Cash Register](https://sketchfab.com/3d-models/1efcbed7fd124a89a9265c693d91b655) | CC-BY · 38k / 4.6k | 계산대는 우리 것, 단말만 올림 |
| 택배 상자 | 상자 + 테이프·송장 | ★ [Set of Cardboard Boxes](https://sketchfab.com/3d-models/8986ba512f704ac5b253286a0d1ad8bb) · [Poly Haven cardboard_box_01](https://polyhaven.com/a/cardboard_box_01) · [parcel korea](https://sketchfab.com/3d-models/67575484ea6641b1a4ec2ada876a3c09) | CC-BY(상자당 108) · CC0 17k · CC-BY | 한국 택배 상자도 있음(삼각형 수 확인 필요) |
| 정수기 | 모델 있음(생수통형) | (임시) [Water Dispencer PBR](https://sketchfab.com/3d-models/7f731275e50143b49dca4a1f224f98ec) | CC-BY · 25k · 100배 크기로 들어 있음 | 한국식 냉온정수기는 **직접 모델링 추천** |
| 하이라이트 레인지·싱크대 | 상자 | ★ [Kitchen Appliances](https://sketchfab.com/3d-models/0b01a398fe1649aaacd6ebdf85bf5d6c) · [Induction Stove No.1](https://sketchfab.com/3d-models/336d3327c28e4a1b905ea74f1e0b5a4b) | CC-BY · 13.4k / 2.3k | |
| 세제 통 | 원기둥 | ★ Poly Haven [bleach_bottle](https://polyhaven.com/a/bleach_bottle) · [multi_cleaner_bottle](https://polyhaven.com/a/multi_cleaner_bottle) · [plastic_bottle_gallon](https://polyhaven.com/a/plastic_bottle_gallon) | CC0 · 4~14k | 가장 쉬운 개선 |
| 접이식 탁자 | 상자 | [Folding Table](https://sketchfab.com/3d-models/dba1b4270fee431290c464742f5fd4f5) | CC-BY · 5.6k | |
| 관절 스탠드 | 모델 있음(앞 방향 고침) | ★ Poly Haven [desk_lamp_arm_01](https://polyhaven.com/a/desk_lamp_arm_01) | CC0 · 25.7k | 지금 것도 쓸 만함 |

## 유료 묶음(참고 — 사기 전에 꼭 승인)
- [Modern Appliances (Fab)](https://www.fab.com/listings/ea31d5ee-4247-456a-a351-32ef6942cd19) 약 11,900원 — 세탁기 + 건조기 + 전자레인지, 문 열림 · AI 사용 "No".
- [Japanese Coffee Can Vending Machine (Fab)](https://www.fab.com/listings/3e4b0f01-0bb3-4389-a19c-d76311e5ac51) 약 6,600원 — 50k, 4K.
- [Convenience Store Interior Kit (Fab)](https://www.fab.com/listings/2c46ae2e-8ef0-4c8e-9127-d2427f408758) 약 19,900원 — 모델 160개, UE 5.8, 한국어 설명서 · **포장 그림이 AI 생성** → 우리 규칙에 맞는지 [확인 필요].

## 직접 만들기 / 생성으로
- **통돌이 · 아이스크림 냉동고 · 한국식 냉온정수기**: 무료로 쓸 만한 것이 없음 → 모양이 단순해서 **Blender로 직접**(권리·품질 모두 안전) 추천.
- 생성: Meshy 유료(Pro 월 약 $20, 상업 가능 — 요금제 [확인 필요]) · Tripo 유료(상업 가능). Meshy 무료 결과는 CC BY 4.0. Hunyuan3D 안 씀.

## 추천 순서
1. 바로 효과 큰 것: 자판기(★Red Japanese) · 전자레인지(★aqpetteri) · 드럼 세탁기(★goldie) · 택배 상자(★Set of Cardboard Boxes) · 세제 통(Poly Haven, CC0).
2. 매점 상품: Store Shelves + 음료 캔 + 컵라면(상표 다시 칠하기 포함).
3. 직접 모델링: 통돌이 · 냉동고 · 냉온정수기.
→ 받을 것을 고르면, 받기 전에 파일 이름·출처·크기를 알려 드리고 받음.
