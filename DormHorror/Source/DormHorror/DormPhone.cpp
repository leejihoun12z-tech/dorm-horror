#include "DormPhone.h"
#include "DormDaySubsystem.h"
#include "DormPlayerCharacter.h"
#include "Brushes/SlateRoundedBoxBrush.h"
#include "EnhancedInputComponent.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "GameFramework/PlayerController.h"
#include "InputAction.h"
#include "Styling/CoreStyle.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SSpacer.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/SOverlay.h"
#include "Widgets/Text/STextBlock.h"

#define LOCTEXT_NAMESPACE "DormPhone"

namespace
{
	// C 반투명 유리 톤(ui-plan §3·§4-3, 시안 tools/ui/exp_mock/set_mock.html 색 그대로): 낮 = 밝은 보라빛 흰 화면, 밤 = 어두운 화면 [작업값]
	// 시안 색은 화면 색(sRGB) 코드라 FColor로 넣음(FLinearColor 숫자로 쓰면 밝게 뜸)
	const FLinearColor DayInk = FColor::FromHex(TEXT("2B2730"));
	const FLinearColor NightInk = FColor::FromHex(TEXT("E8E6E3"));
	const FLinearColor DayDim = FColor::FromHex(TEXT("6C6478"));
	const FLinearColor NightDim = FColor::FromHex(TEXT("9E99AA"));
	const FLinearColor Accent = FColor::FromHex(TEXT("8C76C7"));
	const FLinearColor Warn = FColor::FromHex(TEXT("D06060"));
	const FLinearColor DayScreen = FColor::FromHex(TEXT("F6F3FB"));
	const FLinearColor NightScreen = FColor::FromHex(TEXT("1B1A22"));
	const FLinearColor NightCard = FColor::FromHex(TEXT("2A2933"));
	const FLinearColor UnknownCard = FColor::FromHex(TEXT("222226"));

	FSlateFontInfo Font(const char* Style, int32 Size)
	{
		return FCoreStyle::GetDefaultFontStyle(Style, Size);
	}
}

UDormPhoneComponent::UDormPhoneComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
}

void UDormPhoneComponent::BeginPlay()
{
	Super::BeginPlay();
	const APlayerController* Pc = Cast<APlayerController>(GetOwner());
	if (!Pc || !Pc->IsLocalController())
	{
		SetComponentTickEnabled(false);
		return;
	}
	Messages = MessageTable.LoadSynchronous();
	Checks = CheckTable.LoadSynchronous();
	BezelBrush = FSlateRoundedBoxBrush(FLinearColor(FColor::FromHex(TEXT("111113"))), 40.f);
	ScreenBrush = FSlateRoundedBoxBrush(FLinearColor::White, 30.f);
	CardBrush = FSlateRoundedBoxBrush(FLinearColor::White, 14.f);
	SlideY = PhoneSize.Y + 40.f;
	BuildWidget();
	if (UDormDaySubsystem* Day = UDormDaySubsystem::Get(this))
	{
		PhaseHandle = Day->OnPhaseChanged.AddUObject(this, &UDormPhoneComponent::OnPhaseChanged);
	}
	OnPhaseChanged();
	TryBindInput();
}

void UDormPhoneComponent::EndPlay(const EEndPlayReason::Type Reason)
{
	if (UDormDaySubsystem* Day = UDormDaySubsystem::Get(this))
	{
		Day->OnPhaseChanged.Remove(PhaseHandle);
	}
	if (Root.IsValid() && GEngine && GEngine->GameViewport)
	{
		GEngine->GameViewport->RemoveViewportWidgetContent(Root.ToSharedRef());
	}
	Root.Reset();
	ListBox.Reset();
	Super::EndPlay(Reason);
}

void UDormPhoneComponent::TryBindInput()
{
	// 컨트롤러의 입력 부품은 BeginPlay보다 늦게 생길 수 있어서 생길 때까지 매 틱 확인
	if (bInputBound)
	{
		return;
	}
	UEnhancedInputComponent* Input = GetOwner() ? Cast<UEnhancedInputComponent>(GetOwner()->InputComponent) : nullptr;
	if (!Input)
	{
		return;
	}
	bInputBound = true;
	if (UInputAction* A = PhoneAction.LoadSynchronous())
	{
		Input->BindAction(A, ETriggerEvent::Started, this, &UDormPhoneComponent::TogglePhone);
	}
	else
	{
		UE_LOG(LogTemp, Warning, TEXT("[DormPhone] IA_Phone 없음 — build_test_corridor.py를 다시 돌릴 것"));
	}
}

ADormPlayerCharacter* UDormPhoneComponent::Player() const
{
	const APlayerController* Pc = Cast<APlayerController>(GetOwner());
	return Pc ? Cast<ADormPlayerCharacter>(Pc->GetPawn()) : nullptr;
}

bool UDormPhoneComponent::IsNight() const
{
	const UDormDaySubsystem* Day = UDormDaySubsystem::Get(this);
	return Day && Day->IsNight();
}

bool UDormPhoneComponent::HasActiveNote() const
{
	return GetWorld() && GetWorld()->GetRealTimeSeconds() < ActiveUntil;
}

void UDormPhoneComponent::TogglePhone()
{
	SetPhoneOut(!bPhoneOut);
}

void UDormPhoneComponent::SetPhoneOut(bool bOut)
{
	if (bOut == bPhoneOut)
	{
		return;
	}
	ADormPlayerCharacter* P = Player();
	if (bOut)
	{
		if (P && P->IsTalking())
		{
			return;
		}
		// 폰을 꺼내면 손전등이 꺼짐 [사용자 12-01] — "폰을 볼까, 앞을 비출까"
		bRestoreFlash = P && P->IsFlashlightOn();
		if (bRestoreFlash)
		{
			P->SetFlashlight(false);
		}
		bPhoneOut = true;
		RefreshLists();
	}
	else
	{
		bPhoneOut = false;
		if (bRestoreFlash && P && !P->IsTalking())
		{
			P->SetFlashlight(true);
		}
		bRestoreFlash = false;
	}
}

void UDormPhoneComponent::PushNote(const FText& From, const FText& Text, bool bUnknown)
{
	FDormPhoneNote N{From, Text, bUnknown};
	Pending.Add(N);
	Log.Add(N);
	if (Log.Num() > 30)
	{
		Log.RemoveAt(0);
	}
	RefreshLists();
}

void UDormPhoneComponent::OnPhaseChanged()
{
	const UDormDaySubsystem* Day = UDormDaySubsystem::Get(this);
	if (Day && Messages)
	{
		const int32 D = Day->GetDay();
		const FName Phase = Day->GetPhaseId();
		Messages->ForeachRow<FDormPhoneMsgRow>(TEXT("DormPhone"), [&](const FName&, const FDormPhoneMsgRow& Row)
		{
			if (Row.Day == D && Row.Phase == Phase)
			{
				PushNote(Row.From, Row.Text, Row.bUnknown);
			}
		});
	}
	RefreshLists();
}

void UDormPhoneComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	TryBindInput();

	ADormPlayerCharacter* P = Player();
	if (bPhoneOut && P && (P->IsTalking() || P->IsFlashlightOn()))
	{
		// 대화가 시작되거나, 꺼낸 채 F로 손전등을 켜면 폰을 넣음(손전등은 그대로)
		bRestoreFlash = false;
		SetPhoneOut(false);
	}

	const double Now = GetWorld()->GetRealTimeSeconds();
	if (Now >= ActiveUntil && Pending.Num() > 0)
	{
		Active = Pending[0];
		Pending.RemoveAt(0);
		ActiveUntil = Now + NoteSeconds;
	}
	if (IsNight() != bListNight)
	{
		RefreshLists();
	}

	const float Target = bPhoneOut ? 0.f : (HasActiveNote() ? PhoneSize.Y - PeekHeight : PhoneSize.Y + 40.f);
	SlideY = FMath::FInterpTo(SlideY, Target, DeltaTime, SlideSpeed);
}

void UDormPhoneComponent::RefreshLists()
{
	if (!ListBox.IsValid())
	{
		return;
	}
	bListNight = IsNight();
	ListBox->ClearChildren();
	auto AddLine = [this](const FText& T, const FLinearColor& C, const char* Style, int32 Size, float Top)
	{
		ListBox->AddSlot().AutoHeight().Padding(0.f, Top, 0.f, 0.f)
		[
			SNew(STextBlock).Text(T).Font(Font(Style, Size)).ColorAndOpacity(C).AutoWrapText(true)
		];
	};
	if (bListNight)
	{
		// 밤 = 순찰 점검표(폰에만 [사용자 12-01]). 체크는 순찰 기능이 생기면 채움
		TArray<FDormPatrolCheckRow*> Rows;
		if (Checks)
		{
			Checks->GetAllRows<FDormPatrolCheckRow>(TEXT("DormPhone"), Rows);
		}
		Rows.Sort([](const FDormPatrolCheckRow& A, const FDormPatrolCheckRow& B) { return A.Order < B.Order; });
		AddLine(FText::Format(LOCTEXT("Check", "심야 순찰 점검표   0 / {0}"), Rows.Num()), Warn, "Bold", 11, 0.f);
		for (const FDormPatrolCheckRow* R : Rows)
		{
			AddLine(FText::Format(LOCTEXT("CheckRow", "□  {0}"), R->Text), NightInk, "Regular", 13, 5.f);
		}
		return;
	}
	AddLine(LOCTEXT("Chat", "단톡방"), Accent, "Bold", 11, 0.f);
	if (Log.Num() == 0)
	{
		AddLine(LOCTEXT("NoChat", "새 메시지 없음"), DayDim, "Regular", 12, 6.f);
	}
	for (int32 i = FMath::Max(0, Log.Num() - 3); i < Log.Num(); ++i)
	{
		const FDormPhoneNote& N = Log[i];
		AddLine(N.From, N.bUnknown ? Warn : DayDim, "Bold", 10, 8.f);
		AddLine(N.Text, N.bUnknown ? Warn : DayInk, "Regular", 13, 1.f);
	}
}

void UDormPhoneComponent::BuildWidget()
{
	if (!GEngine || !GEngine->GameViewport)
	{
		return;
	}
	TWeakObjectPtr<UDormPhoneComponent> Self(this);
	auto Ink = [Self]() -> FSlateColor { return Self.IsValid() && Self->IsNight() ? NightInk : DayInk; };
	auto Dim = [Self]() -> FSlateColor { return Self.IsValid() && Self->IsNight() ? NightDim : DayDim; };
	auto CardTint = [Self]() -> FSlateColor { return Self.IsValid() && Self->IsNight() ? NightCard : FLinearColor::White; };

	Root = SNew(SOverlay)
		.Visibility_Lambda([Self]()
		{
			const ADormPlayerCharacter* P = Self.IsValid() ? Self->Player() : nullptr;
			return P && P->IsTalking() ? EVisibility::Collapsed : EVisibility::HitTestInvisible;
		})
		+ SOverlay::Slot().HAlign(HAlign_Right).VAlign(VAlign_Bottom).Padding(FMargin(0.f, 0.f, RightMargin, 0.f))
		[
			SNew(SBox)
			.WidthOverride(PhoneSize.X)
			.HeightOverride(PhoneSize.Y)
			.RenderTransform_Lambda([Self]() -> TOptional<FSlateRenderTransform>
			{
				return FSlateRenderTransform(FVector2f(0.f, Self.IsValid() ? Self->SlideY : 0.f));
			})
			[
				SNew(SBorder)
				.BorderImage(&BezelBrush)
				.Padding(11.f)
				[
					SNew(SBorder)
					.BorderImage(&ScreenBrush)
					.BorderBackgroundColor_Lambda([Self]() -> FSlateColor
					{
						return Self.IsValid() && Self->IsNight() ? NightScreen : DayScreen;
					})
					.Padding(FMargin(16.f, 14.f, 16.f, 12.f))
					[
						SNew(SVerticalBox)
						// 알림 한 줄(넣어 둔 상태에선 이것만 보일 만큼 올라옴)
						+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 0.f, 0.f, 10.f)
						[
							SNew(SBorder)
							.BorderImage(&CardBrush)
							.Visibility_Lambda([Self]() { return Self.IsValid() && Self->HasActiveNote() ? EVisibility::Visible : EVisibility::Collapsed; })
							.BorderBackgroundColor_Lambda([Self]() -> FSlateColor
							{
								if (Self.IsValid() && Self->Active.bUnknown) { return UnknownCard; }
								return Self.IsValid() && Self->IsNight() ? NightCard : FLinearColor::White;
							})
							.Padding(FMargin(14.f, 9.f, 14.f, 10.f))
							[
								SNew(SVerticalBox)
								+ SVerticalBox::Slot().AutoHeight()
								[
									SNew(STextBlock)
									.Text_Lambda([Self]() { return Self.IsValid() ? Self->Active.From : FText::GetEmpty(); })
									.Font(Font("Bold", 10))
									.ColorAndOpacity_Lambda([Self]() -> FSlateColor { return Self.IsValid() && Self->Active.bUnknown ? Warn : Accent; })
								]
								+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 2.f, 0.f, 0.f)
								[
									SNew(STextBlock)
									.Text_Lambda([Self]() { return Self.IsValid() ? Self->Active.Text : FText::GetEmpty(); })
									.Font(Font("Regular", 13))
									.AutoWrapText(true)
									.ColorAndOpacity_Lambda([Self, Ink]() -> FSlateColor { return Self.IsValid() && Self->Active.bUnknown ? FSlateColor(NightInk) : Ink(); })
								]
							]
						]
						// 상태 줄
						+ SVerticalBox::Slot().AutoHeight()
						[
							SNew(SHorizontalBox)
							+ SHorizontalBox::Slot().FillWidth(1.f)
							[
								SNew(STextBlock).Text(LOCTEXT("Owner", "○○관 사감")).Font(Font("Bold", 11)).ColorAndOpacity_Lambda(Ink)
							]
							+ SHorizontalBox::Slot().AutoWidth()
							[
								SNew(STextBlock).Text(LOCTEXT("TabKey", "Tab")).Font(Font("Bold", 11)).ColorAndOpacity_Lambda(Dim)
							]
						]
						// 시간 · 일차 (시간은 폰에서만 봄, ui-plan §4-3)
						+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 8.f, 0.f, 0.f)
						[
							SNew(STextBlock)
							.Text_Lambda([Self]()
							{
								const UDormDaySubsystem* Day = Self.IsValid() ? UDormDaySubsystem::Get(Self.Get()) : nullptr;
								const FDormPhaseRow* Ph = Day ? Day->GetPhase() : nullptr;
								return Ph ? FText::FromString(Ph->Clock) : FText::GetEmpty();
							})
							.Font(Font("Light", 40))
							.ColorAndOpacity_Lambda(Ink)
						]
						+ SVerticalBox::Slot().AutoHeight()
						[
							SNew(STextBlock)
							.Text_Lambda([Self]()
							{
								const UDormDaySubsystem* Day = Self.IsValid() ? UDormDaySubsystem::Get(Self.Get()) : nullptr;
								const FDormPhaseRow* Ph = Day ? Day->GetPhase() : nullptr;
								return Ph ? FText::Format(LOCTEXT("DayLine", "{0}일차 · {1}"), FText::AsNumber(Day->GetDay()), Ph->Label) : FText::GetEmpty();
							})
							.Font(Font("Regular", 12))
							.ColorAndOpacity_Lambda(Dim)
						]
						// 할 일
						+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 12.f, 0.f, 0.f)
						[
							SNew(SBorder)
							.BorderImage(&CardBrush)
							.BorderBackgroundColor_Lambda(CardTint)
							.Padding(FMargin(14.f, 10.f))
							[
								SNew(SVerticalBox)
								+ SVerticalBox::Slot().AutoHeight()
								[
									SNew(STextBlock).Text(LOCTEXT("Todo", "할 일")).Font(Font("Bold", 11)).ColorAndOpacity(Accent)
								]
								+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 4.f, 0.f, 0.f)
								[
									SNew(STextBlock)
									.Text_Lambda([Self]()
									{
										const UDormDaySubsystem* Day = Self.IsValid() ? UDormDaySubsystem::Get(Self.Get()) : nullptr;
										const FDormPhaseRow* Ph = Day ? Day->GetPhase() : nullptr;
										return Ph ? Ph->Objective : FText::GetEmpty();
									})
									.Font(Font("Regular", 13))
									.AutoWrapText(true)
									.ColorAndOpacity_Lambda(Ink)
								]
							]
						]
						// 낮 = 단톡방 / 밤 = 순찰 점검표
						+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 10.f, 0.f, 0.f)
						[
							SNew(SBorder)
							.BorderImage(&CardBrush)
							.BorderBackgroundColor_Lambda(CardTint)
							.Padding(FMargin(14.f, 10.f))
							[
								SAssignNew(ListBox, SVerticalBox)
							]
						]
						+ SVerticalBox::Slot().FillHeight(1.f)
						[
							SNew(SSpacer)
						]
						+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)
						[
							SNew(STextBlock).Text(LOCTEXT("Hint", "Tab 넣기 · F 손전등")).Font(Font("Regular", 10)).ColorAndOpacity_Lambda(Dim)
						]
					]
				]
			]
		];
	GEngine->GameViewport->AddViewportWidgetContent(Root.ToSharedRef(), 12);
	RefreshLists();
}

#undef LOCTEXT_NAMESPACE
