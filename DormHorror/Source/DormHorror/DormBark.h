#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "Engine/DataTable.h"
#include "Styling/SlateBrush.h"
#include "DormBark.generated.h"

class ADormPaperCard;
class ADormPlayerCharacter;
class SWidget;
class SBox;

/** 짧은 말 한 줄. 원본 data/barks.csv → DT_Barks. Cast = 카드 그림 이름(card_<Cast>_front) · When = day / night / 비움(언제나) */
USTRUCT(BlueprintType)
struct FDormBarkRow : public FTableRowBase
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dorm")
	FName Cast;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dorm")
	FName When;

	/** 카드 표정(Faces 이름). 비우면 그대로 */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dorm")
	FName Expression;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dorm")
	FText Text;
};

/**
 * 공간 말풍선(UI 장치 1, ui-plan §4-3 [사용자 12-01]) — 플레이어 컨트롤러에 붙음.
 * 카드에 인사 거리(GreetDistance)만큼 다가가면 걸음을 멈추지 않아도 카드 머리 옆에 짧은 말이 뜸(표정도 잠깐 바뀜).
 * E로 말 걸면(긴 대화 = 카메라 줌 대화창) 말풍선은 바로 숨음. 한 번에 하나, 같은 카드는 BarkCooldown초에 한 번.
 */
UCLASS(Config = Game, ClassGroup = Dorm, meta = (BlueprintSpawnableComponent))
class DORMHORROR_API UDormBarkComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UDormBarkComponent();

	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

	/** 표에서 지금(낮·밤)에 맞는 줄을 골라 띄움. 줄이 없으면 false */
	UFUNCTION(BlueprintCallable, Category = "Dorm|Bark")
	bool SayBark(ADormPaperCard* Card);

	/** 글을 바로 띄움(연출·시험용) */
	UFUNCTION(BlueprintCallable, Category = "Dorm|Bark")
	void ShowBark(ADormPaperCard* Card, const FText& Text, FName Expression);

	UFUNCTION(BlueprintPure, Category = "Dorm|Bark")
	bool IsShowing() const;

	/** 카드 그림 이름 card_<key>_front 에서 key */
	static FName CastKeyOf(const ADormPaperCard* Card);

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;

	UPROPERTY(Config)
	TSoftObjectPtr<UDataTable> BarkTable;

	/** 같은 카드가 다시 말하기까지(초) [작업값] */
	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Bark")
	float BarkCooldown = 25.f;

	/** 떠 있는 시간 = 기본 + 글자당 [작업값] */
	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Bark")
	float BaseSeconds = 2.2f;

	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Bark")
	float SecondsPerChar = 0.09f;

	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Bark")
	float FadeSeconds = 0.25f;

	/** 머리에서 옆으로 떨어진 거리(화면 단위) · 머리 높이(카드 키 비율) [작업값] */
	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Bark")
	float SideOffset = 18.f;

	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Bark")
	float HeadHeight = 0.9f;

	/** 머리 반폭(카드 키 비율) — 말풍선을 이만큼 바깥에 붙여 얼굴을 안 가림 [작업값] */
	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Bark")
	float HeadHalfWidth = 0.13f;

	/** 말풍선 최대 너비(화면 단위) */
	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Bark")
	float MaxWidth = 300.f;

private:
	void BuildWidget();
	void UpdateScreen();
	ADormPlayerCharacter* Player() const;
	bool IsNightNow() const;
	float CurrentAlpha() const;

	TWeakObjectPtr<ADormPaperCard> Card;
	FText Name;
	FText Line;
	double ShowStart = -1.0;
	double ShowUntil = -1.0;

	/** 머리 위치(화면 단위) · 말풍선이 머리 오른쪽에 붙는지 · 화면 안에 있는지 */
	FVector2D Head = FVector2D::ZeroVector;
	/** 머리 반폭(화면 단위) */
	float HeadHalf = 0.f;
	bool bRightSide = true;
	bool bOnScreen = false;

	TMap<TWeakObjectPtr<ADormPaperCard>, double> LastBarkAt;
	TSet<TWeakObjectPtr<ADormPaperCard>> Inside;
	TMap<FName, FName> LastRow;

	UPROPERTY(Transient)
	TObjectPtr<UDataTable> Barks;

	TSharedPtr<SWidget> Root;
	TSharedPtr<SBox> BalloonBox;
	FSlateBrush BalloonBrush;
	FSlateBrush NameBrush;
};
