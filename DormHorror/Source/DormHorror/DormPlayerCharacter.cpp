#include "DormPlayerCharacter.h"
#include "DormInteractable.h"
#include "DormGameMode.h"
#include "DormPaperCard.h"
#include "DormBark.h"
#include "DormPlayerController.h"
#include "EngineUtils.h"
#include "Engine/GameViewportClient.h"
#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/SpotLightComponent.h"
#include "EnhancedInputComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "InputAction.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundBase.h"

ADormPlayerCharacter::ADormPlayerCharacter()
{
	PrimaryActorTick.bCanEverTick = true;

	GetCapsuleComponent()->InitCapsuleSize(30.f, 88.f);
	bUseControllerRotationYaw = true;
	bUseControllerRotationPitch = false;

	Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("Camera"));
	Camera->SetupAttachment(GetCapsuleComponent());
	Camera->SetRelativeLocation(FVector(0.f, 0.f, EyeHeight));
	Camera->bUsePawnControlRotation = true;
	Camera->SetFieldOfView(80.f);

	Flashlight = CreateDefaultSubobject<USpotLightComponent>(TEXT("Flashlight"));
	Flashlight->SetupAttachment(Camera);
	Flashlight->SetRelativeLocation(FVector(10.f, 15.f, -12.f));
	Flashlight->SetIntensityUnits(ELightUnits::Candelas);
	Flashlight->SetIntensity(60.f);
	Flashlight->SetAttenuationRadius(1400.f);
	Flashlight->SetOuterConeAngle(21.f);
	Flashlight->SetInnerConeAngle(10.f);
	Flashlight->SetVisibility(false);

	// 걷기 값은 엔진 시험 걸어 보기와 같게 (engine-test-corridor §5-5) [작업값]
	UCharacterMovementComponent* Move = GetCharacterMovement();
	Move->MaxWalkSpeed = 260.f;
	Move->MaxWalkSpeedCrouched = 120.f;
	Move->MaxAcceleration = 1200.f;
	Move->BrakingDecelerationWalking = 1400.f;
	Move->JumpZVelocity = 360.f;
	Move->AirControl = 0.3f;
	Move->GetNavAgentPropertiesRef().bCanCrouch = true;
	Move->SetCrouchedHalfHeight(50.f);
}

void ADormPlayerCharacter::BeginPlay()
{
	Super::BeginPlay();
	EyeZ = EyeHeight;
	BaseFov = Camera->FieldOfView;
	Camera->PostProcessBlendWeight = 0.f;   // 대화 때만 배경 흐림
	// 걷기 빠르기는 설정값(DefaultGame.ini)으로 — 생성자 값은 설정을 읽기 전이라 여기서 넣음
	GetCharacterMovement()->MaxWalkSpeed = WalkSpeed;
	GetCharacterMovement()->MaxWalkSpeedCrouched = CrouchWalkSpeed;
}

void ADormPlayerCharacter::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
	Super::SetupPlayerInputComponent(PlayerInputComponent);
	UEnhancedInputComponent* Input = Cast<UEnhancedInputComponent>(PlayerInputComponent);
	if (!Input)
	{
		return;
	}
	if (UInputAction* A = MoveAction.LoadSynchronous())
	{
		Input->BindAction(A, ETriggerEvent::Triggered, this, &ADormPlayerCharacter::Move);
	}
	if (UInputAction* A = LookAction.LoadSynchronous())
	{
		Input->BindAction(A, ETriggerEvent::Triggered, this, &ADormPlayerCharacter::Look);
	}
	if (UInputAction* A = JumpAction.LoadSynchronous())
	{
		Input->BindAction(A, ETriggerEvent::Started, this, &ADormPlayerCharacter::JumpPressed);
		Input->BindAction(A, ETriggerEvent::Completed, this, &ACharacter::StopJumping);
	}
	if (UInputAction* A = CrouchAction.LoadSynchronous())
	{
		Input->BindAction(A, ETriggerEvent::Started, this, &ADormPlayerCharacter::CrouchStart);
		Input->BindAction(A, ETriggerEvent::Completed, this, &ADormPlayerCharacter::CrouchStop);
	}
	if (UInputAction* A = InteractAction.LoadSynchronous())
	{
		Input->BindAction(A, ETriggerEvent::Started, this, &ADormPlayerCharacter::Interact);
	}
	if (UInputAction* A = FlashlightAction.LoadSynchronous())
	{
		Input->BindAction(A, ETriggerEvent::Started, this, &ADormPlayerCharacter::ToggleFlashlight);
	}
}

void ADormPlayerCharacter::Move(const FInputActionValue& Value)
{
	if (IsTalking())
	{
		// 선택지 고르는 중: W/S = 위/아래
		const float Y = Value.Get<FVector2D>().Y;
		const double Now = GetWorld()->GetRealTimeSeconds();
		if (bChoosing && FMath::Abs(Y) > 0.5f && Now - LastChoiceMove > ChoiceMoveInterval)
		{
			MoveTalkChoice(Y > 0.f ? -1 : 1);
			LastChoiceMove = Now;
		}
		return;
	}
	const FVector2D V = Value.Get<FVector2D>();
	AddMovementInput(GetActorForwardVector(), V.Y);
	AddMovementInput(GetActorRightVector(), V.X);
}

void ADormPlayerCharacter::Look(const FInputActionValue& Value)
{
	if (IsTalking())
	{
		return;
	}
	const FVector2D V = Value.Get<FVector2D>();
	AddControllerYawInput(V.X * LookScale);
	AddControllerPitchInput(V.Y * LookScale);
}

void ADormPlayerCharacter::JumpPressed()
{
	if (IsTalking())
	{
		AdvanceTalk();   // 대화 중 스페이스 = 넘기기
		return;
	}
	Jump();
}

void ADormPlayerCharacter::CrouchStart()
{
	if (IsTalking())
	{
		return;
	}
	Crouch();
}

void ADormPlayerCharacter::CrouchStop()
{
	UnCrouch();
}

void ADormPlayerCharacter::OnStartCrouch(float HalfHeightAdjust, float ScaledHalfHeightAdjust)
{
	Super::OnStartCrouch(HalfHeightAdjust, ScaledHalfHeightAdjust);
	// 캡슐 중심이 내려간 만큼 카메라를 올려 두고, Tick에서 천천히 내린다 (눈높이 순간 이동 방지)
	EyeZ += ScaledHalfHeightAdjust;
}

void ADormPlayerCharacter::OnEndCrouch(float HalfHeightAdjust, float ScaledHalfHeightAdjust)
{
	Super::OnEndCrouch(HalfHeightAdjust, ScaledHalfHeightAdjust);
	EyeZ -= ScaledHalfHeightAdjust;
}

void ADormPlayerCharacter::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	UpdateSteps(DeltaSeconds);
	const float Target = bIsCrouched ? CrouchEyeHeight : EyeHeight;
	EyeZ = FMath::FInterpTo(EyeZ, Target, DeltaSeconds, EyeInterpSpeed);
	if (!IsTalking())
	{
		Camera->SetRelativeLocation(FVector(0.f, 0.f, EyeZ) + HeadBobOffset());
	}
	UpdateTalk(DeltaSeconds);
	if (IsTalking())
	{
		Focus = nullptr;
		TalkCandidate = nullptr;
	}
	else
	{
		UpdateFocus();
		TalkCandidate = Focus ? nullptr : FindTalkCandidate();
	}
}

void ADormPlayerCharacter::UpdateSteps(float DeltaSeconds)
{
	// 걸음 박자 하나로 화면 흔들림과 발소리를 같이 움직임(사용자 12-01: "화면이 자연스럽게 움직이고 그 발걸음에 맞춰 소리")
	// 박자 0 = 발이 바닥에 닿는 순간 = 화면이 가장 낮음 = 발소리
	const UCharacterMovementComponent* M = GetCharacterMovement();
	const bool bGround = M && M->IsMovingOnGround();
	const float Speed = GetVelocity().Size2D();
	const float Stride = bIsCrouched ? StrideCrouch : StrideWalk;
	const bool bWalking = bGround && Speed > 20.f;
	if (bWalking)
	{
		StepPhase += Speed * DeltaSeconds / FMath::Max(Stride, 1.f);
		if (StepPhase >= 1.f)
		{
			StepPhase -= FMath::FloorToFloat(StepPhase);
			++StepCount;
			PlayStep(bIsCrouched ? CrouchStepVolume : StepVolume);
		}
	}
	// 흔들림 세기: 걷는 빠르기에 비례, 서거나 공중이면 0으로 부드럽게
	const float MaxSpeed = M ? M->GetMaxSpeed() : 260.f;
	const float WantWeight = bWalking ? FMath::Clamp(Speed / FMath::Max(MaxSpeed, 1.f), 0.f, 1.f) : 0.f;
	BobWeight = FMath::FInterpTo(BobWeight, WantWeight, DeltaSeconds, 6.f);
	if (!bWalking && BobWeight < 0.03f)
	{
		// 다 멈추면 박자를 "발 들린 중간"으로 — 다시 걸으면 반걸음 뒤 첫 발소리
		StepPhase = 0.5f;
	}
}

FVector ADormPlayerCharacter::HeadBobOffset() const
{
	if (!bHeadBob || BobWeight <= 0.f)
	{
		return FVector::ZeroVector;
	}
	const float K = BobWeight * HeadBobScale * (bIsCrouched ? 0.6f : 1.f);
	// 위아래: 발이 닿을 때(박자 0) 가장 낮고 한가운데(0.5)에서 가장 높음
	const float Z = -BobHeight * 0.5f * FMath::Cos(2.f * PI * StepPhase);
	// 좌우: 디딘 발 쪽으로 — 두 걸음에 한 번 왕복
	const float Side = (StepCount % 2 == 0) ? 1.f : -1.f;
	const float Y = Side * BobSway * FMath::Sin(PI * StepPhase);
	return FVector(0.f, Y * K, Z * K);
}

void ADormPlayerCharacter::PlayStep(float Volume)
{
	const FVector Start = GetActorLocation();
	const FVector End = Start - FVector(0.f, 0.f, GetCapsuleComponent()->GetScaledCapsuleHalfHeight() + 30.f);
	FHitResult Hit;
	FCollisionQueryParams Q(SCENE_QUERY_STAT(DormStep), false, this);
	const bool bHit = GetWorld()->LineTraceSingleByChannel(Hit, Start, End, ECC_Visibility, Q);
	const bool bWood = bHit && Hit.GetActor() && Hit.GetActor()->ActorHasTag(TEXT("Surface_Wood"));
	const TArray<TSoftObjectPtr<USoundBase>>& Set = bWood ? StepWood : StepTile;
	if (Set.Num() == 0)
	{
		return;
	}
	int32 I = FMath::RandRange(0, Set.Num() - 1);
	if (I == LastStep && Set.Num() > 1)
	{
		I = (I + 1) % Set.Num(); // 같은 소리 두 번 연속 안 나게
	}
	LastStep = I;
	UE_LOG(LogTemp, Log, TEXT("[DormStep] %.3f"), GetWorld()->GetTimeSeconds());
	if (USoundBase* Snd = Set[I].LoadSynchronous())
	{
		const FVector Foot = bHit ? Hit.ImpactPoint : End;
		FVector2D K(1.f, 1.f); // 분위기별 크기·음 높이(낮 = 낮고 조용히)
		if (const ADormGameMode* Gm = GetWorld()->GetAuthGameMode<ADormGameMode>())
		{
			K = Gm->GetStepScale();
		}
		UGameplayStatics::PlaySoundAtLocation(this, Snd, Foot, Volume * K.X * FMath::FRandRange(0.85f, 1.f), K.Y * FMath::FRandRange(0.95f, 1.05f), 0.f, StepAttenuation.LoadSynchronous());
	}
}

void ADormPlayerCharacter::Landed(const FHitResult& Hit)
{
	Super::Landed(Hit);
	PlayStep(StepVolume * 1.2f); // 점프 뒤 착지
	StepPhase = 0.f;
}

void ADormPlayerCharacter::UpdateFocus()
{
	const FVector Start = Camera->GetComponentLocation();
	const FVector End = Start + Camera->GetForwardVector() * InteractRange;
	FHitResult Hit;
	FCollisionQueryParams Params(SCENE_QUERY_STAT(DormInteract), false, this);
	Focus = GetWorld()->LineTraceSingleByChannel(Hit, Start, End, ECC_Visibility, Params)
		? Cast<ADormInteractable>(Hit.GetActor())
		: nullptr;
}

void ADormPlayerCharacter::Interact()
{
	if (IsTalking())
	{
		AdvanceTalk();
		return;
	}
	// 짧은 말 대답(UI 장치 2 "보고 고르기")을 보고 있으면 그걸 말함
	if (ADormPlayerController* Pc = Cast<ADormPlayerController>(GetController()))
	{
		if (UDormBarkComponent* B = Pc->GetBark(); B && B->PickReply())
		{
			return;
		}
	}
	if (Focus)
	{
		Focus->Interact(this);
		return;
	}
	if (TalkCandidate)
	{
		StartTalk(TalkCandidate);
	}
}

// ---------------------------------------------------------------- 대화 (12-02 사용자 「빌보드 그대로 대화로 · 자연스럽게 카메라가 줌되면서」)

namespace
{
	float SmoothStep01(float T)
	{
		T = FMath::Clamp(T, 0.f, 1.f);
		return T * T * T * (T * (T * 6.f - 15.f) + 10.f);   // 출발·도착 둘 다 부드럽게
	}

	float ViewAspect(const UWorld* World)
	{
		FVector2D Size(16.f, 9.f);
		if (World && World->GetGameViewport())
		{
			World->GetGameViewport()->GetViewportSize(Size);
		}
		return Size.Y > 1.f ? Size.X / Size.Y : 16.f / 9.f;
	}
}

ADormPaperCard* ADormPlayerCharacter::FindTalkCandidate() const
{
	const FVector Eye = Camera->GetComponentLocation();
	const FVector Fwd = Camera->GetForwardVector();
	ADormPaperCard* Best = nullptr;
	float BestDot = 0.85f;   // 시야 가운데 약 ±30° 안
	for (TActorIterator<ADormPaperCard> It(GetWorld()); It; ++It)
	{
		ADormPaperCard* C = *It;
		if (!C->CanTalk() || FVector::Dist2D(C->GetActorLocation(), GetActorLocation()) > C->TalkRange)
		{
			continue;
		}
		const FVector Mid = C->GetActorLocation() + FVector(0.f, 0.f, C->HeightCm * 0.65f);
		const float Dot = FVector::DotProduct(Fwd, (Mid - Eye).GetSafeNormal());
		if (Dot <= BestDot)
		{
			continue;
		}
		FCollisionQueryParams Q(SCENE_QUERY_STAT(DormTalkSight), false, this);
		Q.AddIgnoredActor(C);
		FHitResult Hit;
		if (GetWorld()->LineTraceSingleByChannel(Hit, Eye, Mid, ECC_Visibility, Q))
		{
			continue;   // 벽 너머
		}
		Best = C;
		BestDot = Dot;
	}
	return Best;
}

bool ADormPlayerCharacter::StartTalk(ADormPaperCard* Card)
{
	if (!Card || !Card->CanTalk() || IsTalking())
	{
		return false;
	}
	TalkCard = Card;
	TalkLine = 0;
	TalkReveal = 0.f;
	bTalkLeaving = false;
	// 대화 표에 이 캐릭터 "start" 장면이 있으면 그걸로(없으면 카드의 시험 대사)
	TalkChoices.Reset();
	bChoosing = false;
	ChoiceIndex = 0;
	TalkCast = UDormBarkComponent::CastKeyOf(Card);
	{
		TArray<FDormTalkLine> Lines;
		if (DormDialogue::LoadNode(GetDialogue(), TalkCast, TEXT("start"), Lines, TalkChoices) && Lines.Num() > 0)
		{
			Card->TalkLines = Lines;
		}
	}
	// 지금 보이는 카메라 자세에서 출발
	TalkFromLoc = Camera->GetComponentLocation();
	TalkFromRot = Camera->GetComponentQuat();
	TalkFromFov = Camera->FieldOfView;
	TalkBlend = 0.f;
	if (bIsCrouched)
	{
		UnCrouch();
	}
	GetCharacterMovement()->StopMovementImmediately();

	// 대화 구도: 카드 키의 TalkFrameBottom ~ TalkFrameTop을 화면 세로에 맞춤 · 카메라는 카드와 플레이어를 잇는 줄 위
	const float H = Card->HeightCm;
	const FVector Feet = Card->GetActorLocation();
	const float Zc = Feet.Z + H * 0.5f * (TalkFrameTop + TalkFrameBottom);
	const float Half = H * 0.5f * (TalkFrameTop - TalkFrameBottom);
	FVector Dir = GetActorLocation() - Feet;
	Dir.Z = 0.f;
	if (!Dir.Normalize())
	{
		Dir = -Camera->GetForwardVector().GetSafeNormal2D();
	}
	const float Aspect = ViewAspect(GetWorld());
	const float HalfV = FMath::Atan(FMath::Tan(FMath::DegreesToRadians(TalkFov * 0.5f)) / Aspect);
	float Dist = Half / FMath::Tan(HalfV);
	// 가까이 서 있으면 뒤로 물러나지 않고(벽 뚫기 방지) 그 자리에서 시야각을 넓혀 같은 구도로
	const float Here = FVector::Dist2D(Camera->GetComponentLocation(), Feet);
	Dist = FMath::Min(Dist, FMath::Max(Here * 0.85f, 90.f));   // 늘 조금은 앞으로(줌 느낌) · 가까우면 뒤로 안 물러남
	const FVector Center(Feet.X, Feet.Y, Zc);
	{
		FCollisionQueryParams Q(SCENE_QUERY_STAT(DormTalkCam), false, this);
		Q.AddIgnoredActor(Card);
		FHitResult Hit;
		if (GetWorld()->LineTraceSingleByChannel(Hit, Center, Center + Dir * Dist, ECC_Visibility, Q))
		{
			Dist = FMath::Max(Hit.Distance - 15.f, 60.f);
		}
	}
	const float NeedHalfV = FMath::Atan(Half / Dist);
	TalkFovNow = FMath::Clamp(FMath::RadiansToDegrees(2.f * FMath::Atan(FMath::Tan(NeedHalfV) * Aspect)), 20.f, 90.f);
	// 카드를 화면 왼쪽(TalkScreenX)에 두기: 카메라를 오른쪽으로 옮김(방향은 그대로 → 카드가 납작하게 정면)
	const FVector Fwd = -Dir;
	const FVector Right(-Fwd.Y, Fwd.X, 0.f);
	const float Side = (0.5f - TalkScreenX) * 2.f * FMath::Tan(FMath::DegreesToRadians(TalkFovNow * 0.5f)) * Dist;
	TalkLoc = Center + Dir * Dist + Right * Side;
	TalkRot = Fwd.Rotation().Quaternion();
	TalkFocus = Dist;
	{
		FPostProcessSettings& P = Camera->PostProcessSettings;
		P.bOverride_DepthOfFieldFocalDistance = true;
		P.bOverride_DepthOfFieldFstop = true;
		P.bOverride_DepthOfFieldMinFstop = true;
		P.bOverride_DepthOfFieldSensorWidth = true;
		P.DepthOfFieldMinFstop = FMath::Min(TalkFstop, 1.2f);
		P.DepthOfFieldSensorWidth = TalkSensorWidth;
	}

	// 대화가 끝나 돌아올 때 카드를 보고 있게: 시선을 미리 카드 쪽으로(카메라는 위 자세에서 부드럽게 출발)
	if (AController* C = GetController())
	{
		const FVector Eye = GetActorLocation() + FVector(0.f, 0.f, EyeHeight);
		FRotator Look = (Center - Eye).Rotation();
		Look.Pitch = FMath::Clamp(Look.Pitch, -25.f, 15.f);
		Look.Roll = 0.f;
		C->SetControlRotation(Look);
	}
	Camera->bUsePawnControlRotation = false;
	Card->BeginTalk();
	Card->SayLine(0);
	UE_LOG(LogTemp, Log, TEXT("[DormTalk] start %s dist %.0f fov %.1f"), *Card->GetName(), Dist, TalkFovNow);
	return true;
}

void ADormPlayerCharacter::AdvanceTalk()
{
	if (!TalkCard || bTalkLeaving)
	{
		return;
	}
	if (TalkBlend < 1.f)
	{
		TalkBlend = 1.f;   // 줌 중에 누르면 바로 대화 자세로
		return;
	}
	if (!IsTalkLineDone())
	{
		TalkReveal = 1.e6f;
		return;
	}
	if (TalkLine + 1 < TalkCard->TalkLines.Num())
	{
		++TalkLine;
		TalkReveal = 0.f;
		TalkCard->SayLine(TalkLine);
		return;
	}
	if (bChoosing)
	{
		ChooseTalk(ChoiceIndex);
		return;
	}
	if (TalkChoices.Num() > 0)
	{
		// 장면 끝: 선택지를 띄우고 고를 때까지 기다림
		bChoosing = true;
		ChoiceIndex = 0;
		return;
	}
	EndTalk();
}

UDataTable* ADormPlayerCharacter::GetDialogue()
{
	if (!Dialogue)
	{
		Dialogue = DialogueTable.LoadSynchronous();
	}
	return Dialogue;
}

FText ADormPlayerCharacter::GetTalkChoiceText(int32 Index) const
{
	return TalkChoices.IsValidIndex(Index) ? TalkChoices[Index].Text : FText::GetEmpty();
}

void ADormPlayerCharacter::MoveTalkChoice(int32 Dir)
{
	if (bChoosing && TalkChoices.Num() > 0)
	{
		ChoiceIndex = (ChoiceIndex + Dir + TalkChoices.Num()) % TalkChoices.Num();
	}
}

void ADormPlayerCharacter::ChooseTalk(int32 Index)
{
	if (!bChoosing || !TalkCard || !TalkChoices.IsValidIndex(Index))
	{
		return;
	}
	const FDormTalkChoice C = TalkChoices[Index];
	bChoosing = false;
	if (C.Affinity != 0)
	{
		TalkCard->SetAffinity(TalkCard->Affinity + C.Affinity);
	}
	UE_LOG(LogTemp, Log, TEXT("[DormTalk] choice %d '%s' -> %s (affinity %+d = %d)"), Index, *C.Text.ToString(), *C.Goto.ToString(), C.Affinity, TalkCard->Affinity);
	TArray<FDormTalkLine> Lines;
	TArray<FDormTalkChoice> Next;
	if (C.Goto.IsNone() || C.Goto == TEXT("end") || !DormDialogue::LoadNode(GetDialogue(), TalkCast, C.Goto, Lines, Next) || Lines.Num() == 0)
	{
		TalkChoices.Reset();
		EndTalk();
		return;
	}
	TalkCard->TalkLines = Lines;
	TalkChoices = Next;
	TalkLine = 0;
	TalkReveal = 0.f;
	TalkCard->SayLine(0);
	if (Lines[0].Expression.IsNone() && !C.Expression.IsNone())
	{
		TalkCard->SetExpression(C.Expression);
	}
}

float ADormPlayerCharacter::StruckUnits() const
{
	if (!TalkCard || !TalkCard->TalkLines.IsValidIndex(TalkLine) || TalkCard->TalkLines[TalkLine].Struck.IsEmpty())
	{
		return 0.f;
	}
	return TalkCard->TalkLines[TalkLine].Struck.ToString().Len() + StruckPause;
}

FText ADormPlayerCharacter::GetTalkStruckShown() const
{
	if (StruckUnits() <= 0.f)
	{
		return FText::GetEmpty();
	}
	const FString S = TalkCard->TalkLines[TalkLine].Struck.ToString();
	return FText::FromString(S.Left(FMath::FloorToInt(TalkReveal)));
}

bool ADormPlayerCharacter::IsTalkStruckCrossed() const
{
	const float U = StruckUnits();
	return U > 0.f && TalkReveal >= U - StruckPause * 0.5f;
}

void ADormPlayerCharacter::EndTalk()
{
	bTalkLeaving = true;
	bChoosing = false;
	TalkChoices.Reset();
	if (TalkCard)
	{
		TalkCard->EndTalk();
	}
	UE_LOG(LogTemp, Log, TEXT("[DormTalk] end"));
}

void ADormPlayerCharacter::UpdateTalk(float DeltaSeconds)
{
	if (!TalkCard)
	{
		return;
	}
	if (!bTalkLeaving)
	{
		TalkBlend = FMath::Min(1.f, TalkBlend + DeltaSeconds / FMath::Max(TalkInSeconds, 0.05f));
		if (TalkBlend >= 1.f)
		{
			TalkReveal += DeltaSeconds * TalkCharsPerSecond;
		}
		const float A = SmoothStep01(TalkBlend);
		Camera->SetWorldLocationAndRotation(FMath::Lerp(TalkFromLoc, TalkLoc, A), FQuat::Slerp(TalkFromRot, TalkRot, A));
		Camera->SetFieldOfView(FMath::Lerp(TalkFromFov, TalkFovNow, A));
		ApplyTalkBlur(A);
		return;
	}
	// 돌아오기: 대화 자세 → 지금 평소 눈(눈높이·시선은 매 틱 다시 셈)
	TalkBlend = FMath::Max(0.f, TalkBlend - DeltaSeconds / FMath::Max(TalkOutSeconds, 0.05f));
	const float A = SmoothStep01(TalkBlend);
	const FVector Eye = GetCapsuleComponent()->GetComponentLocation() + FVector(0.f, 0.f, EyeZ);
	const FQuat EyeRot = GetControlRotation().Quaternion();
	Camera->SetWorldLocationAndRotation(FMath::Lerp(Eye, TalkLoc, A), FQuat::Slerp(EyeRot, TalkRot, A));
	Camera->SetFieldOfView(FMath::Lerp(BaseFov, TalkFovNow, A));
	ApplyTalkBlur(A);
	if (TalkBlend <= 0.f)
	{
		Camera->PostProcessBlendWeight = 0.f;
		TalkCard = nullptr;
		bTalkLeaving = false;
		Camera->bUsePawnControlRotation = true;
		Camera->SetRelativeLocation(FVector(0.f, 0.f, EyeZ));
		Camera->SetFieldOfView(BaseFov);
	}
}

void ADormPlayerCharacter::ApplyTalkBlur(float A)
{
	// 조리개를 22(거의 안 흐림) → TalkFstop로 줄여 배경이 서서히 흐려짐 · 초점은 카드
	FPostProcessSettings& P = Camera->PostProcessSettings;
	P.DepthOfFieldFocalDistance = FMath::Max(TalkFocus, 10.f);
	P.DepthOfFieldFstop = FMath::Lerp(22.f, TalkFstop, A);
	Camera->PostProcessBlendWeight = A > 0.001f ? 1.f : 0.f;
}

float ADormPlayerCharacter::GetTalkUiAlpha() const
{
	if (!TalkCard)
	{
		return 0.f;
	}
	// 들어갈 땐 줌 뒤쪽 40%에서 서서히 · 나갈 땐 앞쪽에서 먼저 사라짐
	return bTalkLeaving ? FMath::Clamp((TalkBlend - 0.7f) / 0.3f, 0.f, 1.f) : FMath::Clamp((TalkBlend - 0.6f) / 0.4f, 0.f, 1.f);
}

bool ADormPlayerCharacter::IsTalkBoxShown() const
{
	return GetTalkUiAlpha() > 0.f;
}

FText ADormPlayerCharacter::GetTalkName() const
{
	return TalkCard ? TalkCard->DisplayName : FText::GetEmpty();
}

FText ADormPlayerCharacter::GetTalkShownText() const
{
	if (!TalkCard || !TalkCard->TalkLines.IsValidIndex(TalkLine))
	{
		return FText::GetEmpty();
	}
	const FString Full = TalkCard->TalkLines[TalkLine].Text.ToString();
	return FText::FromString(Full.Left(FMath::Max(0, FMath::FloorToInt(TalkReveal - StruckUnits()))));
}

bool ADormPlayerCharacter::IsTalkLineDone() const
{
	if (!TalkCard || !TalkCard->TalkLines.IsValidIndex(TalkLine))
	{
		return true;
	}
	return TalkReveal >= StruckUnits() + TalkCard->TalkLines[TalkLine].Text.ToString().Len();
}

void ADormPlayerCharacter::ToggleFlashlight()
{
	const bool bOn = !IsFlashlightOn();
	SetFlashlight(bOn);
	// 플레이어가 직접 누를 때만 소리(분위기·연출이 SetFlashlight로 바꿀 땐 조용히)
	if (USoundBase* Snd = FlashClick.LoadSynchronous())
	{
		UGameplayStatics::PlaySound2D(this, Snd, FlashClickVolume * FMath::FRandRange(0.92f, 1.f),
			(bOn ? 1.f : FlashOffPitch) * FMath::FRandRange(0.98f, 1.02f));
	}
}

void ADormPlayerCharacter::SetFlashlight(bool bOn)
{
	Flashlight->SetVisibility(bOn);
}

bool ADormPlayerCharacter::IsFlashlightOn() const
{
	return Flashlight->IsVisible();
}
