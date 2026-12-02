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
 * 짧은 말에 하는 대답 하나(UI 장치 2 "보고 고르기"). 원본 data/bark_replies.csv → DT_BarkReplies.
 * Bark = barks.csv 행 이름 · Anchor = 대답이 붙는 자리: self(말한 사람 몸 옆) | cast:<key>(다른 카드 머리) | tag:<액터 태그>(물건)
 * 고르면 말한 사람이 Response로 대꾸(표정 Expression) · 호감 Affinity
 */
USTRUCT(BlueprintType)
struct FDormBarkReplyRow : public FTableRowBase
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dorm")
	FName Bark;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dorm")
	int32 Order = 0;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dorm")
	FString Anchor;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dorm")
	FText Text;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dorm")
	FName Expression;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dorm")
	FText Response;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dorm")
	int32 Affinity = 0;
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

	/** 보고 고르기(UI 장치 2): 가운데 점에 가까운 대답이 골라져 있으면 그걸 말함(E·클릭 — 플레이어 Interact가 먼저 부름). 말했으면 true */
	UFUNCTION(BlueprintCallable, Category = "Dorm|Bark")
	bool PickReply();

	UFUNCTION(BlueprintPure, Category = "Dorm|Bark")
	bool HasPickableReply() const;

	/** 시험용: 지금 떠 있는 대답 수 · 골라진 번호(-1 = 없음) */
	UFUNCTION(BlueprintPure, Category = "Dorm|Bark")
	int32 GetReplyCount() const { return Replies.Num(); }

	UFUNCTION(BlueprintPure, Category = "Dorm|Bark")
	int32 GetSelectedReply() const { return Selected; }

	/** 카드 그림 이름 card_<key>_front 에서 key */
	static FName CastKeyOf(const ADormPaperCard* Card);

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;

	UPROPERTY(Config)
	TSoftObjectPtr<UDataTable> BarkTable;

	UPROPERTY(Config)
	TSoftObjectPtr<UDataTable> ReplyTable;

	/** 대답이 있는 짧은 말은 이만큼(초) 떠 있음 [작업값] */
	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Bark")
	float ReplySeconds = 8.f;

	/** 가운데 점에서 이 거리(화면 너비 비율) 안의 대답만 골라짐 [작업값] */
	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Bark")
	float PickRadius = 0.16f;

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

	struct FReply
	{
		FText Text;
		FText Response;
		FName Expression;
		int32 Affinity = 0;
		TWeakObjectPtr<AActor> Anchor;
		/** 말한 사람 몸 옆에 붙는 몇 번째 대답(-1 = 다른 카드·물건) */
		int32 SelfSlot = -1;
		FVector2D Screen = FVector2D::ZeroVector;
		bool bOnScreen = false;
	};
	TArray<FReply> Replies;
	int32 Selected = -1;
	void LoadReplies(FName BarkRow);
	void UpdateReplies(float Scale);
	FVector ReplyWorld(const FReply& R) const;
	TSharedRef<SWidget> MakeReplyWidget(int32 Index);

	UPROPERTY(Transient)
	TObjectPtr<UDataTable> ReplyRows;

	TSharedPtr<SWidget> Root;
	TSharedPtr<SBox> BalloonBox;
	TArray<TSharedPtr<SBox>> ReplyBoxes;
	FSlateBrush ReplyBrush;
	FSlateBrush BalloonBrush;
	FSlateBrush NameBrush;
};
