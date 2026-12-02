#include "DormBark.h"
#include "DormGameMode.h"
#include "DormPaperCard.h"
#include "DormPlayerCharacter.h"
#include "Brushes/SlateRoundedBoxBrush.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/Texture2D.h"
#include "EngineUtils.h"
#include "Camera/PlayerCameraManager.h"
#include "GameFramework/PlayerController.h"
#include "Styling/CoreStyle.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/SOverlay.h"
#include "Widgets/Text/STextBlock.h"

namespace
{
	// C 반투명 유리 톤(시안 tools/ui/exp_mock/set_mock.html ③과 같은 색, sRGB 코드) [작업값]
	const FLinearColor DayGlass = FLinearColor(FColor::FromHex(TEXT("FFFFFF"))).CopyWithNewOpacity(0.84f);
	const FLinearColor NightGlass = FLinearColor(FColor::FromHex(TEXT("1B1A22"))).CopyWithNewOpacity(0.80f);
	const FLinearColor DayInk = FColor::FromHex(TEXT("2B2730"));
	const FLinearColor NightInk = FColor::FromHex(TEXT("E8E6E3"));
	const FLinearColor Accent = FColor::FromHex(TEXT("8C76C7"));
}

UDormBarkComponent::UDormBarkComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
}

void UDormBarkComponent::BeginPlay()
{
	Super::BeginPlay();
	const APlayerController* Pc = Cast<APlayerController>(GetOwner());
	if (!Pc || !Pc->IsLocalController())
	{
		SetComponentTickEnabled(false);
		return;
	}
	Barks = BarkTable.LoadSynchronous();
	BalloonBrush = FSlateRoundedBoxBrush(FLinearColor::White, 18.f);
	NameBrush = FSlateRoundedBoxBrush(Accent, 10.f);
	BuildWidget();
}

void UDormBarkComponent::EndPlay(const EEndPlayReason::Type Reason)
{
	if (Root.IsValid() && GEngine && GEngine->GameViewport)
	{
		GEngine->GameViewport->RemoveViewportWidgetContent(Root.ToSharedRef());
	}
	Root.Reset();
	BalloonBox.Reset();
	Super::EndPlay(Reason);
}

FName UDormBarkComponent::CastKeyOf(const ADormPaperCard* InCard)
{
	// 그림 이름 card_<key>_front → key (카드 짓기 Scripts/paper_cards.py 규칙)
	const UTexture2D* Tex = InCard ? InCard->Front.Get() : nullptr;
	FString S = Tex ? Tex->GetName() : FString();
	if (!S.StartsWith(TEXT("card_")))
	{
		return NAME_None;
	}
	S.RightChopInline(5);
	FString Key, Rest;
	return S.Split(TEXT("_"), &Key, &Rest) ? FName(*Key) : FName(*S);
}

ADormPlayerCharacter* UDormBarkComponent::Player() const
{
	const APlayerController* Pc = Cast<APlayerController>(GetOwner());
	return Pc ? Cast<ADormPlayerCharacter>(Pc->GetPawn()) : nullptr;
}

bool UDormBarkComponent::IsNightNow() const
{
	const ADormGameMode* Gm = GetWorld() ? GetWorld()->GetAuthGameMode<ADormGameMode>() : nullptr;
	return Gm && Gm->GetMood() == EDormMood::Night;
}

bool UDormBarkComponent::IsShowing() const
{
	return Card.IsValid() && GetWorld() && GetWorld()->GetRealTimeSeconds() < ShowUntil;
}

float UDormBarkComponent::CurrentAlpha() const
{
	if (!IsShowing() || !bOnScreen)
	{
		return 0.f;
	}
	const double Now = GetWorld()->GetRealTimeSeconds();
	const float In = FMath::Clamp(float(Now - ShowStart) / FadeSeconds, 0.f, 1.f);
	const float Out = FMath::Clamp(float(ShowUntil - Now) / FadeSeconds, 0.f, 1.f);
	return FMath::Min(In, Out);
}

bool UDormBarkComponent::SayBark(ADormPaperCard* InCard)
{
	if (!InCard || !Barks)
	{
		return false;
	}
	const FName Key = CastKeyOf(InCard);
	const FName Now = IsNightNow() ? FName(TEXT("night")) : FName(TEXT("day"));
	TArray<TPair<FName, const FDormBarkRow*>> Pick;
	Barks->ForeachRow<FDormBarkRow>(TEXT("DormBark"), [&](const FName& RowName, const FDormBarkRow& Row)
	{
		if (Row.Cast == Key && (Row.When.IsNone() || Row.When == Now))
		{
			Pick.Emplace(RowName, &Row);
		}
	});
	if (Pick.Num() == 0)
	{
		return false;
	}
	// 방금 한 말은 다시 안 고름(줄이 둘 이상일 때)
	const FName* Last = LastRow.Find(Key);
	if (Last && Pick.Num() > 1)
	{
		Pick.RemoveAll([Last](const TPair<FName, const FDormBarkRow*>& P) { return P.Key == *Last; });
	}
	const TPair<FName, const FDormBarkRow*>& P = Pick[FMath::RandRange(0, Pick.Num() - 1)];
	LastRow.Add(Key, P.Key);
	ShowBark(InCard, P.Value->Text, P.Value->Expression);
	return true;
}

void UDormBarkComponent::ShowBark(ADormPaperCard* InCard, const FText& Text, FName Expression)
{
	if (!InCard || !GetWorld())
	{
		return;
	}
	Card = InCard;
	Name = InCard->DisplayName;
	Line = Text;
	const double Now = GetWorld()->GetRealTimeSeconds();
	const float Seconds = BaseSeconds + SecondsPerChar * Text.ToString().Len();
	ShowStart = Now;
	ShowUntil = Now + Seconds;
	LastBarkAt.Add(InCard, Now);
	if (!Expression.IsNone())
	{
		InCard->SetExpression(Expression, Seconds);
	}
	UpdateScreen();
}

void UDormBarkComponent::UpdateScreen()
{
	bOnScreen = false;
	APlayerController* Pc = Cast<APlayerController>(GetOwner());
	ADormPaperCard* C = Card.Get();
	if (!Pc || !C || !Root.IsValid() || !GEngine || !GEngine->GameViewport)
	{
		return;
	}
	const FVector HeadWorld = C->GetActorLocation() + FVector(0.f, 0.f, C->HeightCm * HeadHeight);
	FVector2D Px;
	if (!Pc->ProjectWorldLocationToScreen(HeadWorld, Px, true))
	{
		return;
	}
	FVector2D ViewPx;
	GEngine->GameViewport->GetViewportSize(ViewPx);
	const FVector2D Local = Root->GetCachedGeometry().GetLocalSize();
	if (ViewPx.X < 1.f || Local.X < 1.f)
	{
		return;
	}
	// 화면 픽셀 → 화면 단위(슬레이트 배율)
	const float Scale = Local.X / ViewPx.X;
	Head = Px * Scale;
	// 머리 반폭을 화면에 비춰 그만큼 바깥에 붙임(얼굴 안 가리게)
	HeadHalf = 0.f;
	if (Pc->PlayerCameraManager)
	{
		const FVector Right = Pc->PlayerCameraManager->GetCameraRotation().Quaternion().GetRightVector();
		FVector2D SidePx;
		if (Pc->ProjectWorldLocationToScreen(HeadWorld + Right * C->HeightCm * HeadHalfWidth, SidePx, true))
		{
			HeadHalf = FMath::Abs(SidePx.X - Px.X) * Scale;
		}
	}
	bRightSide = Px.X < ViewPx.X * 0.62f;
	bOnScreen = Px.X > -50.f && Px.X < ViewPx.X + 50.f && Px.Y > -50.f && Px.Y < ViewPx.Y + 50.f;
}

void UDormBarkComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	ADormPlayerCharacter* P = Player();
	if (!P)
	{
		return;
	}
	if (P->IsTalking())
	{
		// 말을 걸면(긴 대화) 말풍선은 바로 숨김
		ShowUntil = -1.0;
		return;
	}
	const double Now = GetWorld()->GetRealTimeSeconds();
	const FVector Me = P->GetActorLocation();
	for (TActorIterator<ADormPaperCard> It(GetWorld()); It; ++It)
	{
		ADormPaperCard* C = *It;
		const float D = FVector::Dist2D(Me, C->GetActorLocation());
		const TWeakObjectPtr<ADormPaperCard> Key(C);
		if (D > C->GreetDistance * 1.6f)
		{
			Inside.Remove(Key);
			continue;
		}
		if (D > C->GreetDistance || Inside.Contains(Key) || !C->CanTalk())
		{
			continue;
		}
		// 처음 다가온 순간 한 번 — 화면에 보일 때만
		const double* Last = LastBarkAt.Find(Key);
		Inside.Add(Key);
		if (Last && Now - *Last < BarkCooldown)
		{
			continue;
		}
		FVector2D Px;
		APlayerController* Pc = Cast<APlayerController>(GetOwner());
		if (Pc && Pc->ProjectWorldLocationToScreen(C->GetActorLocation() + FVector(0.f, 0.f, C->HeightCm * 0.5f), Px, true))
		{
			SayBark(C);
		}
	}
	// 말하던 카드에서 멀어지면 일찍 끝냄
	if (IsShowing() && Card.IsValid() && FVector::Dist2D(Me, Card->GetActorLocation()) > Card->GreetDistance * 2.2f)
	{
		ShowUntil = FMath::Min(ShowUntil, Now + FadeSeconds);
	}
	if (IsShowing())
	{
		UpdateScreen();
	}
}

void UDormBarkComponent::BuildWidget()
{
	if (!GEngine || !GEngine->GameViewport)
	{
		return;
	}
	TWeakObjectPtr<UDormBarkComponent> Self(this);
	auto Night = [Self]() { return Self.IsValid() && Self->IsNightNow(); };
	auto Glass = [Night]() -> FSlateColor { return Night() ? NightGlass : DayGlass; };
	auto Ink = [Night]() -> FSlateColor { return Night() ? NightInk : DayInk; };

	Root = SNew(SOverlay)
		.Visibility(EVisibility::HitTestInvisible)   // 틀은 늘 그림(화면 크기를 재야 해서) — 말풍선만 숨김
		+ SOverlay::Slot().HAlign(HAlign_Left).VAlign(VAlign_Top)
		[
			SAssignNew(BalloonBox, SBox)
			.MaxDesiredWidth(MaxWidth)
			.Visibility_Lambda([Self]() { return Self.IsValid() && Self->CurrentAlpha() > 0.f ? EVisibility::HitTestInvisible : EVisibility::Hidden; })
			.RenderTransform_Lambda([Self]() -> TOptional<FSlateRenderTransform>
			{
				if (!Self.IsValid() || !Self->BalloonBox.IsValid())
				{
					return FSlateRenderTransform();
				}
				// 머리 옆(화면 왼쪽 카드면 오른쪽에, 오른쪽 카드면 왼쪽에) · 위로 살짝
				const FVector2D Size = Self->BalloonBox->GetDesiredSize();
				const float Gap = Self->HeadHalf + Self->SideOffset;
				const float X = Self->bRightSide ? Self->Head.X + Gap : Self->Head.X - Gap - Size.X;
				const float Y = Self->Head.Y - Size.Y * 0.9f;
				return FSlateRenderTransform(FVector2f(X, Y));
			})
			[
				SNew(SBorder)
				.BorderImage(FCoreStyle::Get().GetBrush("NoBorder"))
				.Padding(0.f)
				.ColorAndOpacity_Lambda([Self]() { return FLinearColor(1.f, 1.f, 1.f, Self.IsValid() ? Self->CurrentAlpha() : 0.f); })
				[
				SNew(SHorizontalBox)
				+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)
				[
					SNew(STextBlock)
					.Text(FText::FromString(TEXT("◀")))
					.Font(FCoreStyle::GetDefaultFontStyle("Regular", 14))
					.ColorAndOpacity_Lambda(Glass)
					.Visibility_Lambda([Self]() { return Self.IsValid() && Self->bRightSide ? EVisibility::Visible : EVisibility::Collapsed; })
				]
				+ SHorizontalBox::Slot().AutoWidth()
				[
					SNew(SBorder)
					.BorderImage(&BalloonBrush)
					.BorderBackgroundColor_Lambda(Glass)
					.Padding(FMargin(14.f, 9.f, 16.f, 11.f))
					[
						SNew(SVerticalBox)
						+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Left)
						[
							SNew(SBorder)
							.BorderImage(&NameBrush)
							.Padding(FMargin(9.f, 2.f, 9.f, 3.f))
							[
								SNew(STextBlock)
								.Text_Lambda([Self]() { return Self.IsValid() ? Self->Name : FText::GetEmpty(); })
								.Font(FCoreStyle::GetDefaultFontStyle("Bold", 10))
								.ColorAndOpacity(FLinearColor::White)
							]
						]
						+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 6.f, 0.f, 0.f)
						[
							SNew(STextBlock)
							.Text_Lambda([Self]() { return Self.IsValid() ? Self->Line : FText::GetEmpty(); })
							.Font(FCoreStyle::GetDefaultFontStyle("Regular", 15))
							.ColorAndOpacity_Lambda(Ink)
							.WrapTextAt(MaxWidth - 40.f)
						]
					]
				]
				+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)
				[
					SNew(STextBlock)
					.Text(FText::FromString(TEXT("▶")))
					.Font(FCoreStyle::GetDefaultFontStyle("Regular", 14))
					.ColorAndOpacity_Lambda(Glass)
					.Visibility_Lambda([Self]() { return Self.IsValid() && !Self->bRightSide ? EVisibility::Visible : EVisibility::Collapsed; })
				]
				]
			]
		];
	GEngine->GameViewport->AddViewportWidgetContent(Root.ToSharedRef(), 11);
}
