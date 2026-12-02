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
	ReplyRows = ReplyTable.LoadSynchronous();
	ReplyBrush = FSlateRoundedBoxBrush(FLinearColor::White, 16.f);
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
	LoadReplies(P.Key);
	return true;
}

void UDormBarkComponent::ShowBark(ADormPaperCard* InCard, const FText& Text, FName Expression)
{
	if (!InCard || !GetWorld())
	{
		return;
	}
	Replies.Reset();
	Selected = -1;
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
	UpdateReplies(Scale);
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
		Replies.Reset();
		Selected = -1;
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
		if (D > C->GreetDistance || Inside.Contains(Key) || !C->CanTalk() || (IsShowing() && Replies.Num() > 0))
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
	else if (Replies.Num() > 0)
	{
		Replies.Reset();
		Selected = -1;
	}
}

void UDormBarkComponent::LoadReplies(FName BarkRow)
{
	Replies.Reset();
	Selected = -1;
	ADormPaperCard* Speaker = Card.Get();
	const ADormPlayerCharacter* P = Player();
	if (!ReplyRows || !Speaker || !P)
	{
		return;
	}
	TArray<const FDormBarkReplyRow*> Rows;
	ReplyRows->ForeachRow<FDormBarkReplyRow>(TEXT("DormBarkReply"), [&](const FName&, const FDormBarkReplyRow& Row)
	{
		if (Row.Bark == BarkRow)
		{
			Rows.Add(&Row);
		}
	});
	Rows.Sort([](const FDormBarkReplyRow& A, const FDormBarkReplyRow& B) { return A.Order < B.Order; });
	int32 SelfCount = 0;
	const FVector Me = P->GetActorLocation();
	for (const FDormBarkReplyRow* Row : Rows)
	{
		FReply R;
		const FString A = Row->Anchor.TrimStartAndEnd();
		if (A.IsEmpty() || A == TEXT("self"))
		{
			R.Anchor = Speaker;
			R.SelfSlot = SelfCount++;
		}
		else if (A.StartsWith(TEXT("cast:")))
		{
			const FName Want(*A.RightChop(5));
			float Best = 2000.f;
			for (TActorIterator<ADormPaperCard> It(GetWorld()); It; ++It)
			{
				const float D = FVector::Dist(Me, It->GetActorLocation());
				if (CastKeyOf(*It) == Want && D < Best)
				{
					Best = D;
					R.Anchor = *It;
				}
			}
		}
		else if (A.StartsWith(TEXT("tag:")))
		{
			const FName Tag(*A.RightChop(4));
			float Best = 2000.f;
			for (TActorIterator<AActor> It(GetWorld()); It; ++It)
			{
				const float D = FVector::Dist(Me, It->GetActorLocation());
				if (It->ActorHasTag(Tag) && D < Best)
				{
					Best = D;
					R.Anchor = *It;
				}
			}
		}
		if (!R.Anchor.IsValid())
		{
			continue;   // 붙을 자리가 근처에 없으면 그 대답은 안 띄움
		}
		R.Text = Row->Text;
		R.Response = Row->Response;
		R.Expression = Row->Expression;
		R.Affinity = Row->Affinity;
		Replies.Add(R);
		if (Replies.Num() >= 4)
		{
			break;
		}
	}
	if (Replies.Num() > 0 && GetWorld())
	{
		ShowUntil = FMath::Max(ShowUntil, GetWorld()->GetRealTimeSeconds() + ReplySeconds);
	}
}

FVector UDormBarkComponent::ReplyWorld(const FReply& R) const
{
	const AActor* A = R.Anchor.Get();
	if (const ADormPaperCard* C = Cast<ADormPaperCard>(A))
	{
		const float H = C->HeightCm;
		if (R.SelfSlot < 0)
		{
			return C->GetActorLocation() + FVector(0.f, 0.f, H * 0.78f);   // 다른 카드: 머리 쪽
		}
		// 말한 사람 몸 옆에 붙임: 오른쪽·왼쪽 번갈아, 어깨 높이 → 가슴 (12-02 처음엔 허리 높이·멀리라 몸과 떨어져 보였음) [작업값]
		const APlayerController* Pc = Cast<APlayerController>(GetOwner());
		const FVector Right = Pc && Pc->PlayerCameraManager ? Pc->PlayerCameraManager->GetCameraRotation().Quaternion().GetRightVector() : FVector::RightVector;
		const float Side = (R.SelfSlot % 2 == 0 ? 1.f : -1.f) * H * 0.22f;
		return C->GetActorLocation() + Right * Side + FVector(0.f, 0.f, H * (0.7f - 0.13f * (R.SelfSlot / 2)));
	}
	FVector Origin, Extent;
	A->GetActorBounds(true, Origin, Extent);
	return Origin + FVector(0.f, 0.f, Extent.Z * 0.5f);
}

void UDormBarkComponent::UpdateReplies(float Scale)
{
	Selected = -1;
	APlayerController* Pc = Cast<APlayerController>(GetOwner());
	if (!Pc || Replies.Num() == 0 || !Root.IsValid())
	{
		return;
	}
	const FVector2D Local = Root->GetCachedGeometry().GetLocalSize();
	const FVector2D Center = Local * 0.5f;
	float Best = Local.X * PickRadius;
	for (int32 i = 0; i < Replies.Num(); ++i)
	{
		FReply& R = Replies[i];
		FVector2D Px;
		R.bOnScreen = R.Anchor.IsValid() && Pc->ProjectWorldLocationToScreen(ReplyWorld(R), Px, true);
		if (!R.bOnScreen)
		{
			continue;
		}
		R.Screen = Px * Scale;
		const float D = FVector2D::Distance(R.Screen, Center);
		if (D < Best)
		{
			Best = D;
			Selected = i;
		}
	}
}

bool UDormBarkComponent::HasPickableReply() const
{
	const ADormPlayerCharacter* P = Player();
	return Replies.IsValidIndex(Selected) && IsShowing() && CurrentAlpha() > 0.5f && !(P && P->IsTalking());
}

bool UDormBarkComponent::PickReply()
{
	if (!HasPickableReply())
	{
		return false;
	}
	const FReply R = Replies[Selected];
	ADormPaperCard* C = Card.Get();
	Replies.Reset();
	Selected = -1;
	if (C && R.Affinity != 0)
	{
		C->SetAffinity(C->Affinity + R.Affinity);
	}
	UE_LOG(LogTemp, Log, TEXT("[DormBark] reply '%s' -> '%s' (affinity %+d)"), *R.Text.ToString(), *R.Response.ToString(), R.Affinity);
	if (C && !R.Response.IsEmpty())
	{
		ShowBark(C, R.Response, R.Expression);
	}
	else
	{
		ShowUntil = -1.0;
	}
	return true;
}

TSharedRef<SWidget> UDormBarkComponent::MakeReplyWidget(int32 Index)
{
	TWeakObjectPtr<UDormBarkComponent> Self(this);
	TSharedPtr<SBox> Box;
	TSharedRef<SWidget> W = SAssignNew(Box, SBox)
		.Visibility_Lambda([Self, Index]()
		{
			return Self.IsValid() && Self->Replies.IsValidIndex(Index) && Self->Replies[Index].bOnScreen && Self->CurrentAlpha() > 0.f
				? EVisibility::HitTestInvisible : EVisibility::Collapsed;
		})
		.RenderTransform_Lambda([Self, Index]() -> TOptional<FSlateRenderTransform>
		{
			if (!Self.IsValid() || !Self->Replies.IsValidIndex(Index) || !Self->ReplyBoxes.IsValidIndex(Index))
			{
				return FSlateRenderTransform();
			}
			// 붙는 자리를 가운데로
			const FVector2D Size = Self->ReplyBoxes[Index]->GetDesiredSize();
			const FVector2D P = Self->Replies[Index].Screen - Size * 0.5f;
			return FSlateRenderTransform(FVector2f(P.X, P.Y));
		})
		[
			SNew(SBorder)
			.BorderImage(FCoreStyle::Get().GetBrush("NoBorder"))
			.Padding(0.f)
			.ColorAndOpacity_Lambda([Self, Index]()
			{
				const bool bSel = Self.IsValid() && Self->Selected == Index;
				return FLinearColor(1.f, 1.f, 1.f, Self.IsValid() ? Self->CurrentAlpha() * (bSel ? 1.f : 0.78f) : 0.f);
			})
			[
				SNew(SBorder)
				.BorderImage(&ReplyBrush)
				.BorderBackgroundColor_Lambda([Self, Index]() -> FSlateColor
				{
					return Self.IsValid() && Self->Selected == Index ? Accent : FLinearColor(0.97f, 0.96f, 0.98f, 0.88f);
				})
				.Padding(FMargin(16.f, 8.f, 18.f, 9.f))
				[
					SNew(STextBlock)
					.Text_Lambda([Self, Index]()
					{
						if (!Self.IsValid() || !Self->Replies.IsValidIndex(Index))
						{
							return FText::GetEmpty();
						}
						return FText::Format(NSLOCTEXT("DormBark", "Reply", "●  {0}"), Self->Replies[Index].Text);
					})
					.Font(FCoreStyle::GetDefaultFontStyle("Regular", 15))
					.ColorAndOpacity_Lambda([Self, Index]() -> FSlateColor
					{
						return Self.IsValid() && Self->Selected == Index ? FLinearColor::White : DayInk;
					})
				]
			]
		];
	ReplyBoxes.Add(Box);
	return W;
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
	if (TSharedPtr<SOverlay> Over = StaticCastSharedPtr<SOverlay>(Root))
	{
		for (int32 i = 0; i < 4; ++i)
		{
			Over->AddSlot().HAlign(HAlign_Left).VAlign(VAlign_Top)[ MakeReplyWidget(i) ];
		}
	}
	GEngine->GameViewport->AddViewportWidgetContent(Root.ToSharedRef(), 11);
}
