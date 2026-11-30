#include "DormPlayerController.h"
#include "DormGameMode.h"
#include "EnhancedInputSubsystems.h"
#include "Engine/LocalPlayer.h"
#include "InputMappingContext.h"

void ADormPlayerController::DormMood(const FString& Name)
{
	if (ADormGameMode* Gm = GetWorld()->GetAuthGameMode<ADormGameMode>())
	{
		Gm->SetMoodByName(FName(*Name));
	}
}

void ADormPlayerController::BeginPlay()
{
	Super::BeginPlay();
	if (UEnhancedInputLocalPlayerSubsystem* Input = ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(GetLocalPlayer()))
	{
		if (UInputMappingContext* Imc = DefaultMappingContext.LoadSynchronous())
		{
			Input->AddMappingContext(Imc, 0);
		}
	}
	SetInputMode(FInputModeGameOnly());
	bShowMouseCursor = false;
}
