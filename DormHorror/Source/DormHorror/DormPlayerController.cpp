#include "DormPlayerController.h"
#include "DormGameMode.h"
#include "DormBark.h"
#include "DormPhone.h"
#include "EnhancedInputSubsystems.h"
#include "Engine/LocalPlayer.h"
#include "InputMappingContext.h"

ADormPlayerController::ADormPlayerController()
{
	Phone = CreateDefaultSubobject<UDormPhoneComponent>(TEXT("Phone"));
	Bark = CreateDefaultSubobject<UDormBarkComponent>(TEXT("Bark"));
}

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
