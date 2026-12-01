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
		// 대화창: 화면 아래 가운데 반투명 검은 판 · 이름(옅은 노랑) · 글(한 글자씩) · 다 나오면 ▼
		+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Bottom).Padding(0.f, 0.f, 0.f, 48.f)
		[
			SNew(SBox)
			.WidthOverride(1080.f)
			.MinDesiredHeight(170.f)
			.Visibility(TAttribute<EVisibility>::Create(TAttribute<EVisibility>::FGetter::CreateUObject(this, &ADormHUD::GetTalkBoxVisibility)))
			[
				SNew(SBorder)
				.BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush"))
				.BorderBackgroundColor(FLinearColor(0.02f, 0.02f, 0.03f, 0.78f))
				.Padding(FMargin(36.f, 22.f, 36.f, 18.f))
				[
					SNew(SVerticalBox)
					+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 0.f, 0.f, 10.f)
					[
						SNew(STextBlock)
						.Text(TAttribute<FText>::Create(TAttribute<FText>::FGetter::CreateUObject(this, &ADormHUD::GetTalkName)))
						.Font(FCoreStyle::GetDefaultFontStyle("Bold", 20))
						.ColorAndOpacity(FLinearColor(1.f, 0.86f, 0.55f))
					]
					+ SVerticalBox::Slot().FillHeight(1.f)
					[
						SNew(STextBlock)
						.Text(TAttribute<FText>::Create(TAttribute<FText>::FGetter::CreateUObject(this, &ADormHUD::GetTalkText)))
						.Font(FCoreStyle::GetDefaultFontStyle("Regular", 24))
						.ColorAndOpacity(FLinearColor::White)
						.AutoWrapText(true)
					]
					+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Right)
					[
						SNew(STextBlock)
						.Text(FText::FromString(TEXT("▼")))
						.Font(FCoreStyle::GetDefaultFontStyle("Regular", 16))
						.ColorAndOpacity(FLinearColor(1.f, 1.f, 1.f, 0.7f))
						.Visibility(TAttribute<EVisibility>::Create(TAttribute<EVisibility>::FGetter::CreateUObject(this, &ADormHUD::GetTalkNextVisibility)))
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
