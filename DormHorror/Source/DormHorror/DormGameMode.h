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

	/** 카드 자체 밝기(Glow) — 낮엔 그림이 죽지 않게. 밤은 아주 약하게(0이면 빛 없는 데서 아예 안 보임 — 사용자 12-02 "진짜 조금만 밝게") [작업값, look §15-18] */
	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Mood")
	float CardGlowDay = 0.18f;

	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Mood")
	float CardGlowNight = 0.04f;

	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Mood")
	float CardGlowLiminal = 0.18f;

	/** 분위기별 발소리 크기·음 높이 배율 [작업값] — 사용자 12-01 "낮에는 조금 낮고 조용하게, 밤에는 지금 정도" */
	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Mood")
	float StepVolumeDay = 0.55f;

	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Mood")
	float StepPitchDay = 0.9f;

	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Mood")
	float StepVolumeNight = 1.f;

	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Mood")
	float StepPitchNight = 1.f;

	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Mood")
	float StepVolumeLiminal = 1.f;

	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Mood")
	float StepPitchLiminal = 1.f;

	/** 지금 분위기의 발소리 배율(크기, 음 높이) */
	FVector2D GetStepScale() const
	{
		return Mood == EDormMood::Night ? FVector2D(StepVolumeNight, StepPitchNight)
			: (Mood == EDormMood::Liminal ? FVector2D(StepVolumeLiminal, StepPitchLiminal) : FVector2D(StepVolumeDay, StepPitchDay));
	}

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
