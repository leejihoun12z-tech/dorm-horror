#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "DormPaperCard.generated.h"

class UStaticMeshComponent;
class UMaterialInstanceDynamic;
class UMaterialInterface;
class UTexture2D;

/** 대화 한 줄(12-02 사용자 「빌보드 그대로 대화로 · 카메라가 줌되면서」): 표정 이름 + 글 */
USTRUCT(BlueprintType)
struct FDormTalkLine
{
	GENERATED_BODY()

	/** Faces 이름(neutral · smile · laugh …). None = 평소 얼굴 */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Talk")
	FName Expression;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Talk", meta = (MultiLine = "true"))
	FText Text;

	/** 대사 앞에 써졌다가 줄 그어지는 말(UI 장치 3 "지워지는 대사"). 비우면 없음 */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Talk")
	FText Struck;
};

/**
 * 종이인형 카드(캐릭터 빌보드, tech-plan §5-5-5).
 * 늘 나를 보는 것은 재질(M_PaperCard, 세로축 빌보드)이 하고, 이 액터는 움직임만 맡는다:
 *   콩콩 걷기(위아래 + 좌우 기울기) · 숨쉬기 · 다가가면 팝업(팝업북) · 가까이 가면 들썩(인사·말하기) · 그림 바꾸기(접었다 펴기).
 * 재질 손잡이: SX·SY(발 기준 가로·세로 늘이기) · Tilt(발 기준 기울기, 라디안) · HalfH(카드 반 높이 cm).
 * 값은 전부 [작업값] — 사용자 걸어 보기로 고친다.
 */
UCLASS(Config = Game)
class DORMHORROR_API ADormPaperCard : public AActor
{
	GENERATED_BODY()

public:
	ADormPaperCard();

	virtual void OnConstruction(const FTransform& Transform) override;
	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;

	/** 앞모습 그림(알파로 오려낸 카드 PNG) */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Card")
	TObjectPtr<UTexture2D> Front;

	/** 부모 재질(M_PaperCard). 그림은 "Card" 파라미터로 넣는다 */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Card")
	TObjectPtr<UMaterialInterface> CardMaterial;

	/** 카드 높이(cm, 칼선·모자 포함). 액터 위치 = 발 */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Card", meta = (ClampMin = "20"))
	float HeightCm = 160.f;

	/** 폭 / 높이 */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Card", meta = (ClampMin = "0.05"))
	float Aspect = 0.33f;

	/**
	 * 4면 그림(2026-12-01 사용자 「엔진에 4면 넣기」). 비우면 Front 한 장만.
	 * 0 = 앞 · 1 = 플레이어가 캐릭터 오른쪽에 있을 때(그림 속 캐릭터가 화면 오른쪽을 봄, 카드 이름 _vleft)
	 * 2 = 플레이어가 캐릭터 왼쪽에 있을 때(그림 속 캐릭터가 화면 왼쪽을 봄, _vright) · 3 = 뒤
	 * 몸이 향한 방향(BodyYaw)과 플레이어 쪽 방향의 각도로 고르고, 바뀔 때 카드 뒤집기(SwapPicture)로 넘긴다.
	 */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Card|Views")
	TArray<TObjectPtr<UTexture2D>> Views;

	/**
	 * 표정(2026-12-02 사용자 「엔진 연결」, art-production-plan §4): 앞 그림(Views[0])을 표정별 카드로 바꿔 끼움.
	 * 이름 = neutral · smile · laugh · laugh_burst · shy · surprised · angry · sad · flustered · scared.
	 * 표정 카드는 앞 그림과 크기·외곽이 같아서 접기 없이 그림만 바로 바꿈. 옆·뒤 그림일 땐 안 보임(얼굴이 안 보이는 방향).
	 */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Card|Face")
	TMap<FName, TObjectPtr<UTexture2D>> Faces;

	/** 호감도. SmileAffinity 이상이면 평소 얼굴이 neutral → smile [작업값] */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Card|Face")
	int32 Affinity = 0;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Card|Face")
	int32 SmileAffinity = 3;

	/** 지금 띄운 표정(None = 평소 얼굴). 편집기에서 바꾸면 바로 보임 */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Card|Face")
	FName Expression;

	/** 시험용: 가까이(GreetDistance) 있는 동안 표정을 차례로 돌려 보여 줌(걸어 보기 확인용, 대화 시스템이 생기면 끔) */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Card|Face")
	bool bDemoFaces = false;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Card|Face")
	float DemoFaceSeconds = 1.4f;

	/** 표정 바꾸기. Seconds > 0이면 그 뒤 평소 얼굴로 돌아감. None = 평소 얼굴 */
	UFUNCTION(BlueprintCallable, Category = "Card|Face")
	void SetExpression(FName Name, float Seconds = 0.f);

	/** 호감도 바꾸기(평소 얼굴이 바뀔 수 있음) */
	UFUNCTION(BlueprintCallable, Category = "Card|Face")
	void SetAffinity(int32 Value);

	/** 지금 평소 얼굴 이름(neutral/smile) */
	UFUNCTION(BlueprintPure, Category = "Card|Face")
	FName RestingFace() const;

	/** 대화창에 뜨는 이름 */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Card|Talk")
	FText DisplayName;

	/** 대화(시험 [작업값]) — 비우면 말 걸기 안 됨. 정식 대화 데이터가 생기면 표로 옮김 */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Card|Talk")
	TArray<FDormTalkLine> TalkLines;

	/** 이 거리(cm) 안에서 카드를 보고 E = 말 걸기 */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Card|Talk")
	float TalkRange = 320.f;

	UFUNCTION(BlueprintPure, Category = "Card|Talk")
	bool CanTalk() const { return TalkLines.Num() > 0 && !bHiddenCard && FoldT < 0.f; }

	/** 대화 시작·끝(플레이어가 부름): 대화 중엔 걷기를 멈추고 플레이어 쪽을 봄 */
	void BeginTalk();
	void EndTalk();
	/** 대사 한 줄 보여 줄 때: 표정 바꾸고 살짝 들썩 */
	void SayLine(int32 Index);
	bool IsTalking() const { return bTalking; }

	/** 방향 그림이 바뀌는 경계(도). 앞 = ±ViewHalfAngle, 뒤 = 180 ± (180 - ViewHalfAngle) 밖 */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Card|Views")
	float ViewHalfAngle = 45.f;

	/** 경계에서 그림이 깜빡깜빡 바뀌지 않게 넘어선 뒤 더 가야 바뀜(도) */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Card|Views")
	float ViewHysteresis = 10.f;

	/** 플레이어가 GreetDistance 안에 오면 몸을 플레이어 쪽으로 돌림(대화·눈 맞춤 = 앞 그림) */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Card|Views")
	bool bTurnToViewer = true;

	/** 몸 돌리는 빠르기(도/초) */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Card|Views")
	float TurnSpeed = 200.f;

	/** 걸어 다닐 점(액터 기준 cm). 비우면 제자리. 집 → 점1 → 점2 … → 집 순서로 오간다 */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Card|Walk", meta = (MakeEditWidget))
	TArray<FVector> PatrolPoints;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Card|Walk")
	float WalkSpeed = 75.f;

	/** 점에 닿으면 쉬는 시간(초) */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Card|Walk")
	float PauseSeconds = 2.5f;

	/** 콩콩 높이(cm) · 1m에 몇 번 · 좌우 기울기(도) — §5-5-5 표 4.5cm · 2.4번 · 4° */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Card|Walk")
	float HopHeight = 4.5f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Card|Walk")
	float HopsPerMeter = 2.4f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Card|Walk")
	float TiltDeg = 4.f;

	/** 숨쉬기: 세로로 늘었다 줄었다(비율) · 주기(초).
	 *  기본 0(끔): 판이 매 프레임 조금씩 움직이면 TSR이 지난 프레임을 버려 카드가 늘 뿌옇게 됨 — 게임 창 선명도 501 → 끄면 1374(사용자 12-01) */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Card|Idle")
	float BreathAmount = 0.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Card|Idle")
	float BreathPeriod = 3.2f;

	/** 처음엔 납작하게 숨어 있다가, 플레이어가 이 거리 안에서 카드를 보고 있고(시야 앞쪽) 벽에 가리지 않으면 바닥에서 쑥 올라옴 */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Card|React")
	bool bPopUpOnApproach = true;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Card|React")
	float PopUpDistance = 600.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Card|React")
	float PopUpSeconds = 0.45f;

	/** 이 거리 안에 들어오면 한 번 들썩(인사). 멀어졌다 다시 오면 또 */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Card|React")
	float GreetDistance = 260.f;

	/** 바닥에서 쑥 올라오기 */
	UFUNCTION(BlueprintCallable, Category = "Card")
	void PopUp();

	/** 퇴장: 접히듯 바닥으로 쓰러짐(약 0.3초) → 다시 숨은 상태(가까이 와서 보면 또 팝업) */
	UFUNCTION(BlueprintCallable, Category = "Card")
	void Fold();

	/** 살짝 들썩(말할 때·인사) */
	UFUNCTION(BlueprintCallable, Category = "Card")
	void Bump();

	/** 자체 밝기(재질 Glow) 바꾸기 — 분위기(낮·밤·리미널)마다 게임 모드가 부름 */
	UFUNCTION(BlueprintCallable, Category = "Card")
	void SetGlow(float Value);

	/** 대화하는 동안 자체 밝기 최소값 — 밤에 빛 없는 데서 말 걸어도 얼굴이 보이게 [작업값, 사용자 12-02 "그냥 대화하면 아예 안 보여"].
	 *  분위기 밝기(낮 0.18)가 이보다 크면 그대로. 대화가 시작되면 서서히 올라가고 끝나면 돌아감 */
	UPROPERTY(EditAnywhere, Config, Category = "Card|Talk")
	float TalkGlow = 0.12f;

	/** 대화 밝기가 따라가는 빠르기 */
	UPROPERTY(EditAnywhere, Config, Category = "Card|Talk")
	float TalkGlowSpeed = 4.f;

	/** 그림 바꾸기: 카드를 가로로 접었다가 새 그림으로 펴기(약 0.2초) */
	UFUNCTION(BlueprintCallable, Category = "Card")
	void SwapPicture(UTexture2D* NewPicture);

protected:
	/** 발 위치에서 카메라 쪽 방향(yaw)과 기울기(발 기준)를 받는 축 */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Card")
	TObjectPtr<USceneComponent> Pivot;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Card")
	TObjectPtr<UStaticMeshComponent> CardMesh;

private:
	UPROPERTY(Transient)
	TObjectPtr<UMaterialInstanceDynamic> Mid;

	UPROPERTY(Transient)
	TObjectPtr<UTexture2D> PendingPicture;

	/** 0 이상이면 플레이 시작 때 재질 Glow를 이 값으로(게임 모드가 카드보다 먼저 분위기를 정할 수 있어서) */
	float GlowWanted = -1.f;
	/** 재질에 지금 들어가 있는 Glow(대화 때 TalkGlow 쪽으로 서서히) */
	float GlowNow = -1.f;
	void UpdateGlow(float DeltaSeconds);

	FVector Home = FVector::ZeroVector;
	int32 Target = 0;
	float PauseLeft = 0.f;
	float Walked = 0.f;
	float Clock = 0.f;
	float WalkBlend = 0.f;
	float PopT = -1.f;
	float BumpT = -1.f;
	float SwapT = -1.f;
	float FoldT = -1.f;
	bool bHiddenCard = false;
	bool bPlaying = false;
	float FaceYaw = 0.f;
	bool bGreeted = false;
	bool bTalking = false;
	/** 몸이 향한 방향(도, 월드 yaw). 시작 = 액터 회전 · 걸으면 걷는 쪽 · 가까이 오면 플레이어 쪽 */
	float BodyYaw = 0.f;
	int32 ViewIndex = 0;
	float PendingAspect = -1.f;

	float ExpressionLeft = -1.f;
	float DemoT = 0.f;
	int32 DemoIndex = 0;

	/** 앞 그림 자리에 지금 띄울 그림(표정 카드가 있으면 그것, 없으면 Views[0]/Front) */
	UTexture2D* FrontPicture() const;
	/** 앞 그림을 보고 있으면 표정 그림을 바로 반영 */
	void RefreshFace();

	/** 몸 방향과 플레이어 쪽 방향으로 4면 중 하나 고르기 */
	int32 PickView(float RelDeg) const;
	void ShowView(int32 Index, bool bAnimate);

	void ApplyLook(float DeltaSeconds);
	FVector PointWorld(int32 Index) const;
	float DistanceToViewer() const;
	/** 플레이어 눈에서 카드 가운데가 보이는지(시야 앞쪽 + 벽에 안 가림) */
	bool IsSeenByViewer() const;
};
