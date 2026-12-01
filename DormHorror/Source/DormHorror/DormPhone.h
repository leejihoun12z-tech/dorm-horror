#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "Engine/DataTable.h"
#include "Styling/SlateBrush.h"
#include "DormPhone.generated.h"

class UInputAction;
class SWidget;
class SVerticalBox;
class ADormPlayerCharacter;

/** 휴대폰 단톡방·알림 한 줄. 원본 data/phone_messages.csv → DT_PhoneMessages. 그 날·그 시간대가 되면 알림으로 옴 */
USTRUCT(BlueprintType)
struct FDormPhoneMsgRow : public FTableRowBase
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dorm")
	int32 Day = 1;

	/** 시간대 Id(data/day_phases.csv 행 이름) */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dorm")
	FName Phase;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dorm")
	FText From;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dorm")
	FText Text;

	/** 보낸 사람을 알 수 없음(어두운 말풍선) */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dorm")
	bool bUnknown = false;
};

/** 심야 순찰 점검표 한 항목. 원본 data/patrol_checks.csv → DT_PatrolChecks */
USTRUCT(BlueprintType)
struct FDormPatrolCheckRow : public FTableRowBase
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dorm")
	int32 Order = 0;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dorm")
	FText Text;
};

struct FDormPhoneNote
{
	FText From;
	FText Text;
	bool bUnknown = false;
};

/**
 * 사감 휴대폰(UI 장치 6, ui-plan §4-3 [사용자 12-01]) — 플레이어 컨트롤러에 붙음.
 * Tab(IA_Phone)으로 꺼내고 넣음 · 넣어 두면 알림이 올 때만 화면 아래에서 윗부분이 올라옴 ·
 * 꺼내면 손전등이 꺼지고 넣으면 다시 켜짐 · 꺼낸 채 F를 누르면 폰을 넣음 · 걸으면서 볼 수 있음 · 대화 중엔 못 꺼냄.
 * 화면: 시간·일차·할 일 + 낮 = 단톡방 / 밤 = 순찰 점검표(점검표는 폰에만 [사용자 12-01]).
 */
UCLASS(Config = Game, ClassGroup = Dorm, meta = (BlueprintSpawnableComponent))
class DORMHORROR_API UDormPhoneComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UDormPhoneComponent();

	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

	UFUNCTION(BlueprintCallable, Category = "Dorm|Phone")
	void TogglePhone();

	UFUNCTION(BlueprintCallable, Category = "Dorm|Phone")
	void SetPhoneOut(bool bOut);

	UFUNCTION(BlueprintPure, Category = "Dorm|Phone")
	bool IsPhoneOut() const { return bPhoneOut; }

	/** 알림 하나 보냄(넣어 둔 상태면 윗부분이 올라와 NoteSeconds 동안 보임) */
	UFUNCTION(BlueprintCallable, Category = "Dorm|Phone")
	void PushNote(const FText& From, const FText& Text, bool bUnknown);

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;

	UPROPERTY(Config)
	TSoftObjectPtr<UInputAction> PhoneAction;

	UPROPERTY(Config)
	TSoftObjectPtr<UDataTable> MessageTable;

	UPROPERTY(Config)
	TSoftObjectPtr<UDataTable> CheckTable;

	/** 알림 하나가 떠 있는 시간(초) [작업값] */
	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Phone")
	float NoteSeconds = 5.f;

	/** 올라오고 내려가는 빠르기 [작업값] */
	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Phone")
	float SlideSpeed = 9.f;

	/** 폰 크기(화면 단위) · 오른쪽 여백 · 알림 때 보이는 높이 [작업값] */
	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Phone")
	FVector2D PhoneSize = FVector2D(330.f, 620.f);

	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Phone")
	float RightMargin = 60.f;

	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Phone")
	float PeekHeight = 112.f;

private:
	void TryBindInput();
	void BuildWidget();
	void RefreshLists();
	void OnPhaseChanged();
	ADormPlayerCharacter* Player() const;
	bool IsNight() const;
	bool HasActiveNote() const;

	bool bPhoneOut = false;
	bool bInputBound = false;
	/** 꺼내기 전에 손전등이 켜져 있었는지(넣을 때 되살림) */
	bool bRestoreFlash = false;

	TArray<FDormPhoneNote> Pending;
	TArray<FDormPhoneNote> Log;
	FDormPhoneNote Active;
	double ActiveUntil = 0.0;

	/** 폰이 아래로 내려가 있는 정도(0 = 다 올라옴) */
	float SlideY = 10000.f;

	UPROPERTY(Transient)
	TObjectPtr<UDataTable> Messages;

	UPROPERTY(Transient)
	TObjectPtr<UDataTable> Checks;

	TSharedPtr<SWidget> Root;
	TSharedPtr<SVerticalBox> ListBox;
	bool bListNight = false;

	FSlateBrush BezelBrush;
	FSlateBrush ScreenBrush;
	FSlateBrush CardBrush;
	FDelegateHandle PhaseHandle;
};
