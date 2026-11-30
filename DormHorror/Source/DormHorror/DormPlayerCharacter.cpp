#include "DormPlayerCharacter.h"
#include "DormInteractable.h"
#include "DormGameMode.h"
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
		Input->BindAction(A, ETriggerEvent::Started, this, &ACharacter::Jump);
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
	const FVector2D V = Value.Get<FVector2D>();
	AddMovementInput(GetActorForwardVector(), V.Y);
	AddMovementInput(GetActorRightVector(), V.X);
}

void ADormPlayerCharacter::Look(const FInputActionValue& Value)
{
	const FVector2D V = Value.Get<FVector2D>();
	AddControllerYawInput(V.X * LookScale);
	AddControllerPitchInput(V.Y * LookScale);
}

void ADormPlayerCharacter::CrouchStart()
{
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
	Camera->SetRelativeLocation(FVector(0.f, 0.f, EyeZ) + HeadBobOffset());
	UpdateFocus();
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
	if (Focus)
	{
		Focus->Interact(this);
	}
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
