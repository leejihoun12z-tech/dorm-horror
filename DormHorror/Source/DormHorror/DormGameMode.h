#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "DormTypes.h"
#include "DormGameMode.generated.h"

class UReverbEffect;

/** 회색 상자 판 게임 규칙: 사감·컨트롤러·HUD를 정하고, 시간대가 바뀌면 불을 켜고 끈다(분위기 = 빛 세트). */
UCLASS(Config = Game)
class DORMHORROR_API ADormGameMode : public AGameModeBase
{
	GENERATED_BODY()

public:
	ADormGameMode();

	/** 분위기 바꾸기: day · night · liminal · auto(시간대를 따름). 특수 상황(이상 공간)·시험용. 콘솔: DormMood <이름> */
	UFUNCTION(BlueprintCallable, Category = "Dorm")
	void SetMoodByName(FName Name);

	UFUNCTION(BlueprintCallable, Category = "Dorm")
	void SetMood(EDormMood NewMood);

	UFUNCTION(BlueprintPure, Category = "Dorm")
	EDormMood GetMood() const { return Mood; }

	/** 카드 자체 밝기(Glow) — 낮엔 그림이 죽지 않게, 밤엔 어둠 속에서 혼자 빛나 보이지 않게 끔 [작업값, look §15-18] */
	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Mood")
	float CardGlowDay = 0.18f;

	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Mood")
	float CardGlowNight = 0.0f;

	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Mood")
	float CardGlowLiminal = 0.18f;

	/** 분위기별 울림(리버브): 낮 = 거의 마름 · 밤 = 빈 복도 · 리미널 = 길게 울림 [작업값]. 경로는 DefaultGame.ini */
	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Mood")
	TSoftObjectPtr<UReverbEffect> ReverbDay;

	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Mood")
	TSoftObjectPtr<UReverbEffect> ReverbNight;

	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Mood")
	TSoftObjectPtr<UReverbEffect> ReverbLiminal;

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;

private:
	/** 태그 Dorm_Ceiling 불 = 낮에만, Dorm_Night 불 = 밤에만, Dorm_DayOnly 액터(창빛 줄기 판 등) = 낮에만 보임 */
	void ApplyPhaseLighting();

	/** 태그 Mood_* 액터: 빛 = 켜고 끔 · 소리(AmbientSound) = 재생·멈춤 · 후처리 볼륨 = 사용 여부 · 안개 = 보임 · 그 밖 = 게임에서 숨김. 태그가 여러 개면 그 분위기 모두에서 켜짐 */
	void ApplyMood();

	EDormMood Mood = EDormMood::Day;
	bool bMoodOverride = false;

	FDelegateHandle PhaseHandle;
};
