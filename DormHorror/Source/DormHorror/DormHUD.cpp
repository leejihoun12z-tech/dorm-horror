#include "DormHUD.h"
#include "DormDaySubsystem.h"
#include "DormInteractable.h"
#include "DormPlayerCharacter.h"
#include "DormPaperCard.h"
#include "Engine/Engine.h"
#include "Engine/GameInstance.h"
#include "Engine/GameViewportClient.h"
#include "Styling/CoreStyle.h"
#include "Widgets/SOverlay.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Brushes/SlateRoundedBoxBrush.h"
#include "Widgets/Text/STextBlock.h"

#define LOCTEXT_NAMESPACE "DormHUD"

namespace
{
	TSharedRef<STextBlock> MakeText(const TAttribute<FText>& Text, int32 Size, ETextJustify::Type Justify)
	{
		// 기본 Slate 글꼴은 한글 대체 글꼴을 포함한다
		return SNew(STextBlock)
			.Text(Text)
			.Font(FCoreStyle::GetDefaultFontStyle("Regular", Size))
			.ColorAndOpacity(FLinearColor::White)
			.ShadowOffset(FVector2D(1.5f, 1.5f))
			.ShadowColorAndOpacity(FLinearColor(0.f, 0.f, 0.f, 0.85f))
			.Justification(Justify);
	}
}

void ADormHUD::BeginPlay()
{
	Super::BeginPlay();
	if (!GEngine || !GEngine->GameViewport)
	{
		return;
	}
	BoxBrush = FSlateRoundedBoxBrush(FLinearColor(0.97f, 0.96f, 0.98f, 0.94f), 22.f);
	NameBrush = FSlateRoundedBoxBrush(FLinearColor(0.50f, 0.40f, 0.80f, 1.f), 14.f);
	Root = SNew(SOverlay)
		+ SOverlay::Slot().HAlign(HAlign_Fill).VAlign(VAlign_Fill)
		[
			SNew(SOverlay)
			.Visibility(TAttribute<EVisibility>::Create(TAttribute<EVisibility>::FGetter::CreateUObject(this, &ADormHUD::GetWorldUiVisibility)))
			+ SOverlay::Slot().HAlign(HAlign_Left).VAlign(VAlign_Top).Padding(28.f)
			[
				MakeText(TAttribute<FText>::Create(TAttribute<FText>::FGetter::CreateUObject(this, &ADormHUD::GetStatusText)), 20, ETextJustify::Left)
			]
			+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)
			[
				MakeText(FText::FromString(TEXT("·")), 26, ETextJustify::Center)
			]
			+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Bottom).Padding(0.f, 0.f, 0.f, 220.f)
			[
				MakeText(TAttribute<FText>::Create(TAttribute<FText>::FGetter::CreateUObject(this, &ADormHUD::GetPromptText)), 22, ETextJustify::Center)
			]
			+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Bottom).Padding(0.f, 0.f, 0.f, 120.f)
			[
				MakeText(TAttribute<FText>::Create(TAttribute<FText>::FGetter::CreateUObject(this, &ADormHUD::GetMessageText)), 22, ETextJustify::Center)
			]
		]
		// 대화창(12-02 2차, 사용자 기준 그림): 아래 넓은 밝은 둥근 판 · 왼쪽 위 보라 이름표가 판 위 가장자리에 걸침 · 진회색 글 ·
		// 줌 끝 무렵 서서히 나타나고 돌아갈 때 먼저 사라짐(GetTalkUiAlpha)
		+ SOverlay::Slot().HAlign(HAlign_Fill).VAlign(VAlign_Bottom).Padding(FMargin(150.f, 0.f, 150.f, 40.f))
		[
			SNew(SBorder)
			.BorderImage(FCoreStyle::Get().GetBrush("NoBorder"))
			.Padding(0.f)
			.ColorAndOpacity(TAttribute<FLinearColor>::Create(TAttribute<FLinearColor>::FGetter::CreateUObject(this, &ADormHUD::GetTalkTint)))
			.Visibility(TAttribute<EVisibility>::Create(TAttribute<EVisibility>::FGetter::CreateUObject(this, &ADormHUD::GetTalkBoxVisibility)))
			[
				SNew(SOverlay)
				+ SOverlay::Slot().Padding(FMargin(0.f, 20.f, 0.f, 0.f))
				[
					SNew(SBox)
					.MinDesiredHeight(190.f)
					[
						SNew(SBorder)
						.BorderImage(&BoxBrush)
						.Padding(FMargin(52.f, 40.f, 52.f, 20.f))
						[
							SNew(SVerticalBox)
							+ SVerticalBox::Slot().FillHeight(1.f)
							[
								SNew(STextBlock)
								.Text(TAttribute<FText>::Create(TAttribute<FText>::FGetter::CreateUObject(this, &ADormHUD::GetTalkText)))
								.Font(FCoreStyle::GetDefaultFontStyle("Regular", 22))
								.ColorAndOpacity(FLinearColor(0.12f, 0.12f, 0.15f))
								.LineHeightPercentage(1.15f)
								.AutoWrapText(true)
							]
							+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Right)
							[
								SNew(STextBlock)
								.Text(FText::FromString(TEXT("▼")))
								.Font(FCoreStyle::GetDefaultFontStyle("Regular", 14))
								.ColorAndOpacity(FLinearColor(0.45f, 0.36f, 0.75f))
								.Visibility(TAttribute<EVisibility>::Create(TAttribute<EVisibility>::FGetter::CreateUObject(this, &ADormHUD::GetTalkNextVisibility)))
							]
						]
					]
				]
				+ SOverlay::Slot().HAlign(HAlign_Left).VAlign(VAlign_Top).Padding(FMargin(36.f, 0.f, 0.f, 0.f))
				[
					SNew(SBorder)
					.BorderImage(&NameBrush)
					.Padding(FMargin(18.f, 6.f, 18.f, 7.f))
					[
						SNew(STextBlock)
						.Text(TAttribute<FText>::Create(TAttribute<FText>::FGetter::CreateUObject(this, &ADormHUD::GetTalkName)))
						.Font(FCoreStyle::GetDefaultFontStyle("Bold", 17))
						.ColorAndOpacity(FLinearColor::White)
					]
				]
			]
		];
	GEngine->GameViewport->AddViewportWidgetContent(Root.ToSharedRef(), 10);
}

void ADormHUD::EndPlay(const EEndPlayReason::Type Reason)
{
	if (Root.IsValid() && GEngine && GEngine->GameViewport)
	{
		GEngine->GameViewport->RemoveViewportWidgetContent(Root.ToSharedRef());
	}
	Root.Reset();
	Super::EndPlay(Reason);
}

FText ADormHUD::GetStatusText() const
{
	const UGameInstance* GI = GetGameInstance();
	const UDormDaySubsystem* Day = GI ? GI->GetSubsystem<UDormDaySubsystem>() : nullptr;
	const FDormPhaseRow* Phase = Day ? Day->GetPhase() : nullptr;
	if (!Phase)
	{
		return LOCTEXT("NoPhase", "(시간대 표 없음)");
	}
	return FText::Format(LOCTEXT("Status", "{0}일차 · {1} {2}\n할 일: {3}"),
		FText::AsNumber(Day->GetDay()), Phase->Label, FText::FromString(Phase->Clock), Phase->Objective);
}

const ADormPlayerCharacter* ADormHUD::Player() const
{
	return Cast<ADormPlayerCharacter>(GetOwningPawn());
}

EVisibility ADormHUD::GetWorldUiVisibility() const
{
	const ADormPlayerCharacter* P = Player();
	return P && P->IsTalking() ? EVisibility::Collapsed : EVisibility::HitTestInvisible;
}

EVisibility ADormHUD::GetTalkBoxVisibility() const
{
	const ADormPlayerCharacter* P = Player();
	return P && P->IsTalkBoxShown() ? EVisibility::HitTestInvisible : EVisibility::Collapsed;
}

FLinearColor ADormHUD::GetTalkTint() const
{
	const ADormPlayerCharacter* P = Player();
	return FLinearColor(1.f, 1.f, 1.f, P ? P->GetTalkUiAlpha() : 0.f);
}

EVisibility ADormHUD::GetTalkNextVisibility() const
{
	const ADormPlayerCharacter* P = Player();
	return P && P->IsTalkLineDone() ? EVisibility::HitTestInvisible : EVisibility::Hidden;
}

FText ADormHUD::GetTalkName() const
{
	const ADormPlayerCharacter* P = Player();
	return P ? P->GetTalkName() : FText::GetEmpty();
}

FText ADormHUD::GetTalkText() const
{
	const ADormPlayerCharacter* P = Player();
	return P ? P->GetTalkShownText() : FText::GetEmpty();
}

FText ADormHUD::GetPromptText() const
{
	const ADormPlayerCharacter* P = Player();
	const ADormInteractable* Focus = P ? P->GetFocus() : nullptr;
	if (!Focus)
	{
		return P && P->GetTalkCandidate() ? LOCTEXT("TalkPrompt", "[E] 말 걸기") : FText::GetEmpty();
	}
	return FText::Format(LOCTEXT("Prompt", "[E] {0}"), Focus->GetPrompt());
}

FText ADormHUD::GetMessageText() const
{
	const UGameInstance* GI = GetGameInstance();
	const UDormDaySubsystem* Day = GI ? GI->GetSubsystem<UDormDaySubsystem>() : nullptr;
	return Day ? Day->GetMessage() : FText::GetEmpty();
}

#undef LOCTEXT_NAMESPACE
