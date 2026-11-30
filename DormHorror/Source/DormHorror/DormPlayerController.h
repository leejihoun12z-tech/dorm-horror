#pragma once

#include "CoreMinimal.h"
#include "GameFramework/PlayerController.h"
#include "DormPlayerController.generated.h"

class UInputMappingContext;

/** 키 연결 묶음(IMC)을 켜는 일만 한다. 경로는 DefaultGame.ini */
UCLASS(Config = Game)
class DORMHORROR_API ADormPlayerController : public APlayerController
{
	GENERATED_BODY()

public:
	/** 콘솔(~): DormMood day | night | liminal | auto — 걸어 보며 분위기 바꿔 보기 */
	UFUNCTION(Exec)
	void DormMood(const FString& Name);

protected:
	virtual void BeginPlay() override;

	UPROPERTY(Config)
	TSoftObjectPtr<UInputMappingContext> DefaultMappingContext;
};
