#include "DormGameMode.h"
#include "DormDaySubsystem.h"
#include "DormHUD.h"
#include "DormPlayerCharacter.h"
#include "DormPlayerController.h"
#include "DormPaperCard.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Engine/ExponentialHeightFog.h"
#include "Engine/PostProcessVolume.h"
#include "Components/LightComponentBase.h"
#include "Components/AudioComponent.h"
#include "Sound/AmbientSound.h"
#include "Sound/ReverbEffect.h"
#include "Kismet/GameplayStatics.h"
#include "Components/LightComponent.h"
#include "Engine/GameInstance.h"
#include "Engine/Light.h"
#include "EngineUtils.h"

ADormGameMode::ADormGameMode()
{
	DefaultPawnClass = ADormPlayerCharacter::StaticClass();
	PlayerControllerClass = ADormPlayerController::StaticClass();
	HUDClass = ADormHUD::StaticClass();
}

void ADormGameMode::BeginPlay()
{
	Super::BeginPlay();
	if (UDormDaySubsystem* Day = GetGameInstance()->GetSubsystem<UDormDaySubsystem>())
	{
		PhaseHandle = Day->OnPhaseChanged.AddUObject(this, &ADormGameMode::ApplyPhaseLighting);
	}
	ApplyPhaseLighting();
}

void ADormGameMode::EndPlay(const EEndPlayReason::Type Reason)
{
	if (UGameInstance* GI = GetGameInstance())
	{
		if (UDormDaySubsystem* Day = GI->GetSubsystem<UDormDaySubsystem>())
		{
			Day->OnPhaseChanged.Remove(PhaseHandle);
		}
	}
	Super::EndPlay(Reason);
}

void ADormGameMode::SetMood(EDormMood NewMood)
{
	Mood = NewMood;
	bMoodOverride = true;
	ApplyMood();
}

void ADormGameMode::SetMoodByName(FName Name)
{
	const FString S = Name.ToString().ToLower();
	if (S == TEXT("auto"))
	{
		bMoodOverride = false;
		ApplyPhaseLighting();
	}
	else if (S == TEXT("night"))
	{
		SetMood(EDormMood::Night);
	}
	else if (S == TEXT("liminal"))
	{
		SetMood(EDormMood::Liminal);
	}
	else
	{
		SetMood(EDormMood::Day);
	}
}

void ADormGameMode::ApplyPhaseLighting()
{
	if (!bMoodOverride)
	{
		const UDormDaySubsystem* Day = GetGameInstance()->GetSubsystem<UDormDaySubsystem>();
		Mood = (Day && Day->IsNight()) ? EDormMood::Night : EDormMood::Day;
	}
	ApplyMood();
}

void ADormGameMode::ApplyMood()
{
	static const FName TagDay(TEXT("Mood_Day"));
	static const FName TagNight(TEXT("Mood_Night"));
	static const FName TagLiminal(TEXT("Mood_Liminal"));
	const FName Cur = Mood == EDormMood::Night ? TagNight : (Mood == EDormMood::Liminal ? TagLiminal : TagDay);
	const bool bNight = Mood == EDormMood::Night;
	for (TActorIterator<AActor> It(GetWorld()); It; ++It)
	{
		AActor* A = *It;
		if (!(A->ActorHasTag(TagDay) || A->ActorHasTag(TagNight) || A->ActorHasTag(TagLiminal)))
		{
			continue;
		}
		const bool bOn = A->ActorHasTag(Cur);
		if (APostProcessVolume* Ppv = Cast<APostProcessVolume>(A))
		{
			Ppv->bEnabled = bOn;
			continue;
		}
		if (AAmbientSound* Snd = Cast<AAmbientSound>(A))
		{
			// 분위기 소리(형광등 웅웅·밤 정적 등): 숨김으로는 소리가 안 꺼져서 직접 켜고 끔
			UAudioComponent* Ac = Snd->GetAudioComponent();
			if (bOn && !Ac->IsPlaying())
			{
				Ac->FadeIn(1.0f);
			}
			else if (!bOn && Ac->IsPlaying())
			{
				Ac->FadeOut(0.6f, 0.f);
			}
			continue;
		}
		if (AExponentialHeightFog* Fog = Cast<AExponentialHeightFog>(A))
		{
			Fog->GetComponent()->SetVisibility(bOn);
			continue;
		}
		TInlineComponentArray<ULightComponentBase*> Lights(A);
		if (Lights.Num() > 0)
		{
			for (ULightComponentBase* L : Lights)
			{
				L->SetVisibility(bOn);
			}
		}
		else
		{
			A->SetActorHiddenInGame(!bOn);
		}
	}
	const TSoftObjectPtr<UReverbEffect>& RvPtr = Mood == EDormMood::Night ? ReverbNight : (Mood == EDormMood::Liminal ? ReverbLiminal : ReverbDay);
	if (UReverbEffect* Rv = RvPtr.LoadSynchronous())
	{
		UGameplayStatics::ActivateReverbEffect(this, Rv, TEXT("DormMood"), 1.f, 1.f, 1.5f);
	}
	else
	{
		UGameplayStatics::DeactivateReverbEffect(this, TEXT("DormMood"));
	}
	const float Glow = Mood == EDormMood::Night ? CardGlowNight : (Mood == EDormMood::Liminal ? CardGlowLiminal : CardGlowDay);
	for (TActorIterator<ADormPaperCard> It(GetWorld()); It; ++It)
	{
		It->SetGlow(Glow);
	}
	// 예전 태그(회색 상자 맵): 낮·리미널엔 천장 불 켬, 밤엔 끔
	for (TActorIterator<ALight> It(GetWorld()); It; ++It)
	{
		if (It->ActorHasTag(TEXT("Dorm_Ceiling")))
		{
			It->GetLightComponent()->SetVisibility(!bNight);
		}
		else if (It->ActorHasTag(TEXT("Dorm_Night")))
		{
			It->GetLightComponent()->SetVisibility(bNight);
		}
	}
	// 낮에만 보이는 메시(창빛 줄기 판 등)
	for (TActorIterator<AActor> It(GetWorld()); It; ++It)
	{
		if (It->ActorHasTag(TEXT("Dorm_DayOnly")))
		{
			It->SetActorHiddenInGame(Mood != EDormMood::Day);
		}
	}
}
