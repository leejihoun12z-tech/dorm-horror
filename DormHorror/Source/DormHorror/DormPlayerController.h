#pragma once

#include "CoreMinimal.h"
#include "GameFramework/PlayerController.h"
#include "DormPlayerController.generated.h"

class UInputMappingContext;
class UDormPhoneComponent;
class UDormBarkComponent;

/** 키 연결 묶음(IMC)을 켜고, 사감 휴대폰(Tab)을 들고 있다. 경로는 DefaultGame.ini */
UCLASS(Config = Game)
class DORMHORROR_API ADormPlayerController : public APlayerController
{
	GENERATED_BODY()

public:
	ADormPlayerController();

	UFUNCTION(BlueprintPure, Category = "Dorm|Phone")
	UDormPhoneComponent* GetPhone() const { return Phone; }

	UFUNCTION(BlueprintPure, Category = "Dorm|Bark")
	UDormBarkComponent* GetBark() const { return Bark; }

	/** 콘솔(~): DormMood day | night | liminal | auto — 걸어 보며 분위기 바꿔 보기 */
	UFUNCTION(Exec)
	void DormMood(const FString& Name);

protected:
	virtual void BeginPlay() override;

	UPROPERTY(Config)
	TSoftObjectPtr<UInputMappingContext> DefaultMappingContext;

	/** 사감 휴대폰(UI 장치 6, ui-plan §4-3) */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Dorm")
	TObjectPtr<UDormPhoneComponent> Phone;

	/** 공간 말풍선(UI 장치 1, ui-plan §4-3) */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Dorm")
	TObjectPtr<UDormBarkComponent> Bark;
};
