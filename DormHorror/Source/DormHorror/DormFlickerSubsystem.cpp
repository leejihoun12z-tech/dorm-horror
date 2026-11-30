#include "DormFlickerSubsystem.h"
#include "Components/LightComponent.h"
#include "EngineUtils.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundBase.h"

void UDormFlickerSubsystem::OnWorldBeginPlay(UWorld& InWorld)
{
	Super::OnWorldBeginPlay(InWorld);
	Lamps.Reset();
	for (TActorIterator<AActor> It(&InWorld); It; ++It)
	{
		if (!It->ActorHasTag(TEXT("Flicker")))
		{
			continue;
		}
		TInlineComponentArray<ULightComponent*> Lights(*It);
		for (ULightComponent* C : Lights)
		{
			FLamp L;
			L.Light = C;
			L.Base = C->Intensity;
			L.Wait = FMath::FRandRange(GapMin * 0.3f, GapMax);
			Lamps.Add(L);
		}
	}
	UE_LOG(LogTemp, Log, TEXT("[DormFlicker] 깜빡일 빛 %d개"), Lamps.Num());
}

void UDormFlickerSubsystem::StartEvent(FLamp& L)
{
	// 2~5번 깜빡임: 꺼짐 30~110 ms · 켜짐 40~250 ms, 가끔 마지막 꺼짐이 길게(0.2~0.6초) — 거의 꺼질 뻔
	L.Steps.Reset();
	const int32 N = FMath::RandRange(2, 5);
	for (int32 I = 0; I < N; ++I)
	{
		const bool bLast = I == N - 1;
		L.Steps.Add(bLast && FMath::FRand() < 0.3f ? FMath::FRandRange(0.2f, 0.6f) : FMath::FRandRange(0.03f, 0.11f));
		L.Steps.Add(bLast ? 0.01f : FMath::FRandRange(0.04f, 0.25f));
	}
	L.Idx = -1;
	L.T = 0.f;
	L.bActive = true;
	Play(BurstSounds, L, BurstVolume);
}

void UDormFlickerSubsystem::Play(const TArray<TSoftObjectPtr<USoundBase>>& Set, const FLamp& L, float Volume)
{
	ULightComponent* C = L.Light.Get();
	if (!C || Set.Num() == 0)
	{
		return;
	}
	if (USoundBase* Snd = Set[FMath::RandRange(0, Set.Num() - 1)].LoadSynchronous())
	{
		UGameplayStatics::PlaySoundAtLocation(C, Snd, C->GetComponentLocation(), Volume * FMath::FRandRange(0.8f, 1.f), FMath::FRandRange(0.94f, 1.06f), 0.f, Attenuation.LoadSynchronous());
	}
}

void UDormFlickerSubsystem::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);
	const UWorld* W = GetWorld();
	if (!W || !W->HasBegunPlay())
	{
		return;
	}
	for (FLamp& L : Lamps)
	{
		ULightComponent* C = L.Light.Get();
		if (!C)
		{
			continue;
		}
		if (!C->IsVisible())
		{
			// 분위기가 꺼 둔 빛: 깜빡이던 중이면 원래 밝기로 돌려놓고 쉼
			if (L.bActive)
			{
				C->SetIntensity(L.Base);
				L.bActive = false;
			}
			continue;
		}
		if (!L.bActive)
		{
			L.Wait -= DeltaTime;
			if (L.Wait <= 0.f)
			{
				StartEvent(L);
			}
			continue;
		}
		L.T -= DeltaTime;
		while (L.bActive && L.T <= 0.f)
		{
			++L.Idx;
			if (L.Idx >= L.Steps.Num())
			{
				C->SetIntensity(L.Base);
				L.bActive = false;
				L.Wait = FMath::FRandRange(GapMin, GapMax);
				break;
			}
			const bool bOff = (L.Idx % 2) == 0;
			C->SetIntensity(bOff ? L.Base * OffLevel : L.Base);
			UE_LOG(LogTemp, Log, TEXT("[DormFlicker] %s %s %.3f"), *C->GetOwner()->GetName(), bOff ? TEXT("off") : TEXT("on"), W->GetTimeSeconds());
			if (!bOff)
			{
				Play(ClickSounds, L, ClickVolume);
			}
			L.T += L.Steps[L.Idx];
		}
	}
}
