#include "DormPaperCard.h"

#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/Texture2D.h"
#include "Camera/PlayerCameraManager.h"
#include "CollisionQueryParams.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "UObject/ConstructorHelpers.h"

namespace
{
	constexpr float SwapHalf = 0.1f;   // 접기·펴기 각각(초)
	constexpr float BumpSeconds = 0.28f;
	constexpr float BumpHeight = 2.5f; // cm
	constexpr float FoldSeconds = 0.3f;

	/** 살짝 넘쳤다 돌아오는 곡선(팝업·펴기) */
	float EaseOutBack(float T)
	{
		const float C1 = 1.9f;
		const float C3 = C1 + 1.f;
		const float U = T - 1.f;
		return 1.f + C3 * U * U * U + C1 * U * U;
	}
}

ADormPaperCard::ADormPaperCard()
{
	PrimaryActorTick.bCanEverTick = true;

	USceneComponent* Feet = CreateDefaultSubobject<USceneComponent>(TEXT("Feet"));
	SetRootComponent(Feet);

	Pivot = CreateDefaultSubobject<USceneComponent>(TEXT("Pivot"));
	Pivot->SetupAttachment(Feet);

	CardMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Card"));
	CardMesh->SetupAttachment(Pivot);
	CardMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	CardMesh->SetCastShadow(true);
	CardMesh->BoundsScale = 3.f; // 재질이 카메라 쪽으로 돌려도 잘리지 않게

	static ConstructorHelpers::FObjectFinder<UStaticMesh> Plane(TEXT("/Engine/BasicShapes/Plane.Plane"));
	if (Plane.Succeeded())
	{
		CardMesh->SetStaticMesh(Plane.Object);
	}
}

void ADormPaperCard::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	const float W = HeightCm * Aspect;
	// 엔진 Plane(100×100, 바닥에 누운 판)을 세움: 로컬 X = 가로, 로컬 Y → 위
	CardMesh->SetRelativeRotation(FRotator(0.f, 0.f, 90.f));
	CardMesh->SetRelativeLocation(FVector(0.f, 0.f, HeightCm * 0.5f));
	CardMesh->SetRelativeScale3D(FVector(W / 100.f, HeightCm / 100.f, 1.f));
	if (CardMaterial)
	{
		Mid = UMaterialInstanceDynamic::Create(CardMaterial, this);
		if (UTexture2D* Pic = Faces.Num() > 0 ? FrontPicture() : Front.Get())
		{
			Mid->SetTextureParameterValue(TEXT("Card"), Pic);
		}
		CardMesh->SetMaterial(0, Mid);
	}
	ApplyLook(0.f);
}

void ADormPaperCard::SetGlow(float Value)
{
	GlowWanted = Value;
	if (Mid && !bTalking)
	{
		GlowNow = Value;
		Mid->SetScalarParameterValue(TEXT("Glow"), Value);
	}
}

void ADormPaperCard::UpdateGlow(float DeltaSeconds)
{
	// 대화 중엔 TalkGlow까지 올리고 끝나면 분위기 값으로. 다 닿으면 더 안 바꿈(매 틱 재질 값 바꾸기는 TSR이 끎 — 0.5초 남짓만)
	if (!Mid || GlowWanted < 0.f)
	{
		return;
	}
	const float GlowGoal = bTalking ? FMath::Max(GlowWanted, TalkGlow) : GlowWanted;
	if (FMath::IsNearlyEqual(GlowNow, GlowGoal, 0.0005f))
	{
		return;
	}
	GlowNow = GlowNow < 0.f ? GlowGoal : FMath::FInterpTo(GlowNow, GlowGoal, DeltaSeconds, TalkGlowSpeed);
	if (FMath::IsNearlyEqual(GlowNow, GlowGoal, 0.002f))
	{
		GlowNow = GlowGoal;
	}
	Mid->SetScalarParameterValue(TEXT("Glow"), GlowNow);
}

void ADormPaperCard::BeginPlay()
{
	Super::BeginPlay();
	// 동적 재질은 Transient라 플레이용 복사본에 안 넘어옴 → 플레이 시작 때 새로 만듦
	// (처음엔 이걸 빼먹어 걷기 위치만 움직이고 팝업·기울기·숨쉬기가 안 먹었음)
	if (CardMaterial)
	{
		Mid = CardMesh->CreateDynamicMaterialInstance(0, CardMaterial);
		if (UTexture2D* Pic = Faces.Num() > 0 ? FrontPicture() : Front.Get(); Mid && Pic)
		{
			Mid->SetTextureParameterValue(TEXT("Card"), Pic);
		}
		if (Mid)
		{
			// 플레이 중엔 재질 WPO를 전혀 쓰지 않음: 카메라 쪽 돌리기·콩콩·기울기·늘이기 모두 C++가 부품 변환으로.
			// 재질 파라미터로 매 틱 움직이면 엔진이 "이전 프레임 값"을 몰라 속도를 틀리게 내고 TSR이 카드를 모션블러처럼 끌었음
			// (사용자 11-30 · 12-01: 서 있는 카드는 고쳤지만 걷는 카드는 여전히 끌림 — 콩콩·기울기가 재질 파라미터였음)
			Mid->SetScalarParameterValue(TEXT("BB"), 0.f);
			Mid->SetScalarParameterValue(TEXT("SX"), 1.f);
			Mid->SetScalarParameterValue(TEXT("SY"), 1.f);
			Mid->SetScalarParameterValue(TEXT("Tilt"), 0.f);
			if (GlowWanted >= 0.f)
			{
				GlowNow = GlowWanted;
				Mid->SetScalarParameterValue(TEXT("Glow"), GlowWanted);
			}
		}
	}
	bPlaying = true;
	Home = GetActorLocation();
	Target = PatrolPoints.Num() > 0 ? 1 : 0;
	PauseLeft = PauseSeconds;
	Clock = FMath::FRand() * 10.f; // 카드마다 숨 박자가 어긋나게
	bHiddenCard = bPopUpOnApproach;
	BodyYaw = GetActorRotation().Yaw;
	if (Views.Num() > 0)
	{
		ViewIndex = 0;
		ShowView(0, false);
	}
	ApplyLook(0.f);
}

int32 ADormPaperCard::PickView(float RelDeg) const
{
	// RelDeg = 플레이어 쪽 방향 - 몸 방향(도, -180~180). 0 = 앞에서 봄 · +90 = 캐릭터 오른쪽에서 봄(UE: 오른쪽 = +Y)
	const float A = FMath::Abs(RelDeg);
	auto Raw = [this](float Deg)
	{
		const float Abs = FMath::Abs(Deg);
		if (Abs <= ViewHalfAngle) return 0;
		if (Abs >= 180.f - ViewHalfAngle) return 3;
		return Deg > 0.f ? 1 : 2;
	};
	const int32 Now = Raw(RelDeg);
	if (Now == ViewIndex)
	{
		return Now;
	}
	// 지금 그림의 구간 경계에서 ViewHysteresis만큼 더 넘어가야 바꿈
	const float H = ViewHysteresis;
	switch (ViewIndex)
	{
	case 0: return A > ViewHalfAngle + H ? Now : ViewIndex;
	case 3: return A < 180.f - ViewHalfAngle - H ? Now : ViewIndex;
	case 1: return (RelDeg < ViewHalfAngle - H || RelDeg > 180.f - ViewHalfAngle + H) ? Now : ViewIndex;
	case 2: return (RelDeg > -ViewHalfAngle + H || RelDeg < -180.f + ViewHalfAngle - H) ? Now : ViewIndex;
	default: return Now;
	}
}

void ADormPaperCard::ShowView(int32 Index, bool bAnimate)
{
	if (!Views.IsValidIndex(Index) || !Views[Index])
	{
		return;
	}
	ViewIndex = Index;
	UTexture2D* Tex = Index == 0 ? FrontPicture() : Views[Index].Get();
	const float NewAspect = Tex->GetSizeY() > 0 ? float(Tex->GetSizeX()) / float(Tex->GetSizeY()) : Aspect;
	if (bAnimate)
	{
		PendingAspect = NewAspect;
		SwapPicture(Tex);   // 접기 → 그림·폭 교체 → 펴기 (카드 뒤집기)
		return;
	}
	Front = Tex;
	Aspect = NewAspect;
	if (Mid)
	{
		Mid->SetTextureParameterValue(TEXT("Card"), Tex);
	}
}

FName ADormPaperCard::RestingFace() const
{
	return Affinity >= SmileAffinity ? FName(TEXT("smile")) : FName(TEXT("neutral"));
}

UTexture2D* ADormPaperCard::FrontPicture() const
{
	const FName Want = Expression.IsNone() ? RestingFace() : Expression;
	if (const TObjectPtr<UTexture2D>* Found = Faces.Find(Want))
	{
		if (*Found)
		{
			return Found->Get();
		}
	}
	if (Views.Num() > 0 && Views[0])
	{
		return Views[0].Get();
	}
	return Front.Get();
}

void ADormPaperCard::RefreshFace()
{
	if (ViewIndex != 0 && Views.Num() > 0)
	{
		return;   // 옆·뒤 그림이면 얼굴이 안 보임 → 앞으로 돌아올 때 FrontPicture()로
	}
	UTexture2D* Pic = FrontPicture();
	if (Pic && Mid && SwapT < 0.f)
	{
		Front = Pic;
		Mid->SetTextureParameterValue(TEXT("Card"), Pic);   // 표정 카드는 외곽이 같아 접기 없이 바로
	}
}

void ADormPaperCard::SetExpression(FName Name, float Seconds)
{
	Expression = Name;
	ExpressionLeft = (Seconds > 0.f && !Name.IsNone()) ? Seconds : -1.f;
	RefreshFace();
}

void ADormPaperCard::SetAffinity(int32 Value)
{
	Affinity = Value;
	RefreshFace();
}

void ADormPaperCard::BeginTalk()
{
	bTalking = true;
	DemoT = 0.f;
}

void ADormPaperCard::EndTalk()
{
	bTalking = false;
	SetExpression(NAME_None);
}

void ADormPaperCard::SayLine(int32 Index)
{
	if (TalkLines.IsValidIndex(Index))
	{
		SetExpression(TalkLines[Index].Expression);
		Bump();
	}
}

FVector ADormPaperCard::PointWorld(int32 Index) const
{
	return Index == 0 ? Home : Home + PatrolPoints[Index - 1];
}

float ADormPaperCard::DistanceToViewer() const
{
	const APawn* P = UGameplayStatics::GetPlayerPawn(this, 0);
	return P ? FVector::Dist2D(P->GetActorLocation(), GetActorLocation()) : BIG_NUMBER;
}

bool ADormPaperCard::IsSeenByViewer() const
{
	const APlayerCameraManager* Cam = UGameplayStatics::GetPlayerCameraManager(this, 0);
	if (!Cam)
	{
		return false;
	}
	const FVector Eye = Cam->GetCameraLocation();
	const FVector Mid3 = GetActorLocation() + FVector(0.f, 0.f, HeightCm * 0.5f);
	const FVector To = Mid3 - Eye;
	// 시야 앞쪽(약 ±60°)만 — 등 뒤에서 몰래 올라오면 팝업북 느낌이 안 남
	if (FVector::DotProduct(Cam->GetCameraRotation().Vector(), To.GetSafeNormal()) < 0.5f)
	{
		return false;
	}
	// 벽에 가리면 안 올라옴(처음엔 거리만 봐서 복도에 있을 때 벽 너머 방 카드가 미리 올라와 있었음)
	FCollisionQueryParams Q(SCENE_QUERY_STAT(DormCardSight), false, this);
	Q.AddIgnoredActor(UGameplayStatics::GetPlayerPawn(this, 0));
	FHitResult Hit;
	return !GetWorld()->LineTraceSingleByChannel(Hit, Eye, Mid3, ECC_Visibility, Q);
}

void ADormPaperCard::PopUp()
{
	bHiddenCard = false;
	PopT = 0.f;
}

void ADormPaperCard::Fold()
{
	if (!bHiddenCard)
	{
		FoldT = 0.f;
		PopT = -1.f;
	}
}

void ADormPaperCard::Bump()
{
	BumpT = 0.f;
}

void ADormPaperCard::SwapPicture(UTexture2D* NewPicture)
{
	PendingPicture = NewPicture;
	SwapT = 0.f;
}

void ADormPaperCard::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	Clock += DeltaSeconds;
	UpdateGlow(DeltaSeconds);

	// 다가가면 팝업 · 가까이 가면 인사
	const float D = DistanceToViewer();
	if (bHiddenCard && PopT < 0.f && D < PopUpDistance && IsSeenByViewer())
	{
		PopUp();
	}
	if (!bHiddenCard && !bGreeted && D < GreetDistance)
	{
		bGreeted = true;
		Bump();
	}
	else if (bGreeted && D > GreetDistance * 2.f)
	{
		bGreeted = false;
	}

	// 표정: 정해진 시간이 지나면 평소 얼굴로 · 시험용 돌려 보기
	if (ExpressionLeft > 0.f)
	{
		ExpressionLeft -= DeltaSeconds;
		if (ExpressionLeft <= 0.f)
		{
			SetExpression(NAME_None);
		}
	}
	if (bDemoFaces && Faces.Num() > 0 && !bHiddenCard && !bTalking)
	{
		if (D < GreetDistance)
		{
			DemoT += DeltaSeconds;
			if (DemoT >= DemoFaceSeconds)
			{
				DemoT = 0.f;
				TArray<FName> Keys;
				Faces.GetKeys(Keys);
				Keys.Sort(FNameLexicalLess());
				DemoIndex = (DemoIndex + 1) % Keys.Num();
				SetExpression(Keys[DemoIndex]);
			}
		}
		else if (!Expression.IsNone())
		{
			DemoT = 0.f;
			SetExpression(NAME_None);
		}
	}

	// 걷기: 집 → 점1 → … → 집
	bool bMoving = false;
	FVector Pos = GetActorLocation();
	Pos.Z = Home.Z;
	if (PatrolPoints.Num() > 0 && !bHiddenCard && !bTalking)
	{
		if (PauseLeft > 0.f)
		{
			PauseLeft -= DeltaSeconds;
		}
		else
		{
			const FVector Goal = PointWorld(Target);
			const FVector To = Goal - Pos;
			const float Step = WalkSpeed * DeltaSeconds;
			if (To.Size2D() <= Step)
			{
				Pos = FVector(Goal.X, Goal.Y, Home.Z);
				Target = (Target + 1) % (PatrolPoints.Num() + 1);
				PauseLeft = PauseSeconds;
			}
			else
			{
				Pos += To.GetSafeNormal2D() * Step;
				Walked += Step;
				bMoving = true;
				BodyYaw = FMath::FixedTurn(BodyYaw, To.Rotation().Yaw, TurnSpeed * DeltaSeconds);
			}
		}
	}
	// 걷다 멈추면 콩콩이 부드럽게 잦아들게
	WalkBlend = FMath::FInterpTo(WalkBlend, bMoving ? 1.f : 0.f, DeltaSeconds, 8.f);
	const float Phase = PI * Walked / 100.f * HopsPerMeter;
	float Z = Home.Z + HopHeight * FMath::Abs(FMath::Sin(Phase)) * WalkBlend;

	if (BumpT >= 0.f)
	{
		BumpT += DeltaSeconds;
		const float B = BumpT / BumpSeconds;
		if (B >= 1.f)
		{
			BumpT = -1.f;
		}
		else
		{
			Z += BumpHeight * FMath::Sin(PI * B);
		}
	}
	Pos.Z = Z;
	SetActorLocation(Pos);

	// 카메라 쪽 방향(세로축만) — Pivot에 적용(ApplyLook). 재질 WPO로 돌리면 TSR이 끌림(위 BeginPlay 설명)
	if (const APlayerCameraManager* Cam = UGameplayStatics::GetPlayerCameraManager(this, 0))
	{
		FVector To = Cam->GetCameraLocation() - GetActorLocation();
		To.Z = 0.f;
		if (To.SizeSquared() > 1.f)
		{
			To.Normalize();
			// 재질과 같은 가로축: r = (To.y, -To.x) (M_PaperCard Flip = -1) → 판의 로컬 X가 r을 보게
			FaceYaw = FMath::RadiansToDegrees(FMath::Atan2(-To.X, To.Y));
		}
	}

	// 4면: 가까이 오면 몸을 플레이어 쪽으로 · 몸 방향과 플레이어 쪽 방향의 각도로 그림 고르기
	if (Views.Num() > 0)
	{
		if (const APlayerCameraManager* Cam = UGameplayStatics::GetPlayerCameraManager(this, 0))
		{
			FVector ToViewer = Cam->GetCameraLocation() - GetActorLocation();
			ToViewer.Z = 0.f;
			if (ToViewer.SizeSquared() > 1.f)
			{
				const float ViewerYaw = ToViewer.Rotation().Yaw;
				if (bTurnToViewer && !bMoving && !bHiddenCard && (D < GreetDistance || bTalking))
				{
					BodyYaw = FMath::FixedTurn(BodyYaw, ViewerYaw, TurnSpeed * DeltaSeconds);
				}
				const int32 Want = PickView(FMath::FindDeltaAngleDegrees(BodyYaw, ViewerYaw));
				if (Want != ViewIndex && SwapT < 0.f)
				{
					ShowView(Want, !bHiddenCard);
				}
			}
		}
	}

	// 그림 바꾸기: 접기 → 그림 교체 → 펴기
	if (SwapT >= 0.f)
	{
		const float Before = SwapT;
		SwapT += DeltaSeconds;
		if (Before < SwapHalf && SwapT >= SwapHalf && PendingPicture && Mid)
		{
			Mid->SetTextureParameterValue(TEXT("Card"), PendingPicture);
			Front = PendingPicture;
			if (PendingAspect > 0.f)
			{
				Aspect = PendingAspect;
				PendingAspect = -1.f;
			}
		}
		if (SwapT >= SwapHalf * 2.f)
		{
			SwapT = -1.f;
		}
	}
	ApplyLook(DeltaSeconds);
}

void ADormPaperCard::ApplyLook(float DeltaSeconds)
{
	if (!Mid)
	{
		return;
	}
	float SX = 1.f;
	float SY = 1.f + BreathAmount * FMath::Sin(2.f * PI * Clock / FMath::Max(0.1f, BreathPeriod));
	const float Phase = PI * Walked / 100.f * HopsPerMeter;
	const float Tilt = FMath::DegreesToRadians(TiltDeg) * FMath::Sin(Phase) * WalkBlend;

	if (bHiddenCard)
	{
		SY = 0.f;
	}
	else if (PopT >= 0.f)
	{
		PopT += DeltaSeconds;
		const float T = FMath::Clamp(PopT / FMath::Max(0.05f, PopUpSeconds), 0.f, 1.f);
		SY *= EaseOutBack(T);
		if (T >= 1.f)
		{
			PopT = -1.f;
		}
	}
	if (FoldT >= 0.f)
	{
		FoldT += DeltaSeconds;
		const float T = FMath::Clamp(FoldT / FoldSeconds, 0.f, 1.f);
		SY *= 1.f - T * T; // 처음엔 천천히, 끝에 툭
		if (T >= 1.f)
		{
			FoldT = -1.f;
			bHiddenCard = true;
			bGreeted = false;
		}
	}
	if (BumpT >= 0.f)
	{
		SY *= 1.f + 0.03f * FMath::Sin(PI * BumpT / BumpSeconds);
	}
	if (SwapT >= 0.f)
	{
		SX = SwapT < SwapHalf ? 1.f - SwapT / SwapHalf : EaseOutBack((SwapT - SwapHalf) / SwapHalf);
		SX = FMath::Max(SX, 0.02f);
	}
	const float W = HeightCm * Aspect;
	if (bPlaying)
	{
		// 발을 축으로: Pivot = 카메라 쪽 yaw + 판 면 안에서 기울기(pitch) · 판 = 늘이기(scale)와 발 높이 유지(위치)
		Pivot->SetWorldRotation(FRotator(FMath::RadiansToDegrees(Tilt), FaceYaw, 0.f));
		const float SYc = FMath::Max(SY, 0.001f);
		CardMesh->SetRelativeLocation(FVector(0.f, 0.f, HeightCm * 0.5f * SYc));
		CardMesh->SetRelativeScale3D(FVector(W / 100.f * SX, HeightCm / 100.f * SYc, 1.f));
		Mid->SetScalarParameterValue(TEXT("HalfH"), HeightCm * 0.5f * SYc);
		return;
	}
	Mid->SetScalarParameterValue(TEXT("SX"), SX);
	Mid->SetScalarParameterValue(TEXT("SY"), FMath::Max(SY, 0.001f));
	Mid->SetScalarParameterValue(TEXT("Tilt"), Tilt);
	Mid->SetScalarParameterValue(TEXT("HalfH"), HeightCm * 0.5f);
}
