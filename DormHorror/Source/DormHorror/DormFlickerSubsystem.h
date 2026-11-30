#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "DormFlickerSubsystem.generated.h"

class ULightComponent;
class USoundBase;
class USoundAttenuation;

/**
 * 형광등 깜빡임(look §15-18): 태그 Flicker 달린 빛이 보이는 동안(분위기가 켜 둔 빛만) 가끔 몇 번 깜빡임.
 * 깜빡임 시작에 "지직", 다시 켜질 때마다 "틱"(녹음 Freesound CC0, tools/audio/slice_flicker.py). 값은 DefaultGame.ini [작업값]
 */
UCLASS(Config = Game)
class DORMHORROR_API UDormFlickerSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual void OnWorldBeginPlay(UWorld& InWorld) override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UDormFlickerSubsystem, STATGROUP_Tickables); }
	virtual bool DoesSupportWorldType(const EWorldType::Type WorldType) const override { return WorldType == EWorldType::Game || WorldType == EWorldType::PIE; }

	UPROPERTY(Config)
	TArray<TSoftObjectPtr<USoundBase>> BurstSounds;

	UPROPERTY(Config)
	TArray<TSoftObjectPtr<USoundBase>> ClickSounds;

	UPROPERTY(Config)
	TSoftObjectPtr<USoundAttenuation> Attenuation;

	/** 깜빡임 사이 쉬는 시간(초) */
	UPROPERTY(Config)
	float GapMin = 6.f;

	UPROPERTY(Config)
	float GapMax = 16.f;

	/** 꺼졌을 때 남는 밝기(관이 완전히 꺼지지 않고 희미하게) */
	UPROPERTY(Config)
	float OffLevel = 0.04f;

	UPROPERTY(Config)
	float BurstVolume = 0.8f;

	UPROPERTY(Config)
	float ClickVolume = 0.6f;

private:
	struct FLamp
	{
		TWeakObjectPtr<ULightComponent> Light;
		float Base = 0.f;
		float Wait = 0.f;
		TArray<float> Steps; // 꺼짐, 켜짐, 꺼짐, 켜짐 … 시간(초)
		int32 Idx = -1;
		float T = 0.f;
		bool bActive = false;
	};
	TArray<FLamp> Lamps;

	void StartEvent(FLamp& L);
	void Play(const TArray<TSoftObjectPtr<USoundBase>>& Set, const FLamp& L, float Volume);
};
