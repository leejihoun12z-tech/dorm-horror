#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "DormDialogue.h"
#include "DormPlayerCharacter.generated.h"

class UCameraComponent;
class USpotLightComponent;
class UInputAction;
class USoundBase;
class USoundAttenuation;
class ADormInteractable;
class ADormPaperCard;
struct FInputActionValue;

/** 사감 1인칭: 걷기·시선·점프·숙이기(누르는 동안)·손전등·E 상호작용. 키 연결은 IMC_Dorm 자산에. */
UCLASS(Config = Game)
class DORMHORROR_API ADormPlayerCharacter : public ACharacter
{
	GENERATED_BODY()

public:
	ADormPlayerCharacter();

	virtual void Tick(float DeltaSeconds) override;
	virtual void SetupPlayerInputComponent(UInputComponent* PlayerInputComponent) override;
	virtual void OnStartCrouch(float HalfHeightAdjust, float ScaledHalfHeightAdjust) override;
	virtual void OnEndCrouch(float HalfHeightAdjust, float ScaledHalfHeightAdjust) override;
	virtual void Landed(const FHitResult& Hit) override;

	UFUNCTION(BlueprintCallable, Category = "Dorm")
	void Interact();

	UFUNCTION(BlueprintCallable, Category = "Dorm")
	void ToggleFlashlight();

	UFUNCTION(BlueprintCallable, Category = "Dorm")
	void SetFlashlight(bool bOn);

	UFUNCTION(BlueprintPure, Category = "Dorm")
	bool IsFlashlightOn() const;

	UFUNCTION(BlueprintPure, Category = "Dorm")
	ADormInteractable* GetFocus() const { return Focus; }

	/** 대화(12-02 사용자 「빌보드 그대로 대화로 · 자연스럽게 카메라가 줌되면서」):
	 *  카드를 보고 E → 카메라가 카드 앞으로 다가가며 좁혀져(허벅지 위 구도) 대화창 → E·스페이스로 넘김 → 끝나면 제자리로 */
	UFUNCTION(BlueprintCallable, Category = "Dorm|Talk")
	bool StartTalk(ADormPaperCard* Card);

	/** 글이 다 안 나왔으면 다 보여 주고, 다 나왔으면 다음 줄(마지막이면 끝) */
	UFUNCTION(BlueprintCallable, Category = "Dorm|Talk")
	void AdvanceTalk();

	UFUNCTION(BlueprintPure, Category = "Dorm|Talk")
	bool IsTalking() const { return TalkCard != nullptr; }

	/** 지금 E를 누르면 말 걸 카드(없으면 null) */
	UFUNCTION(BlueprintPure, Category = "Dorm|Talk")
	ADormPaperCard* GetTalkCandidate() const { return TalkCandidate; }

	/** 대화창을 띄울 때인지(줌이 거의 끝난 뒤) */
	bool IsTalkBoxShown() const;
	/** 대화창 투명도 0~1(줌 끝 무렵 서서히 나타나고, 돌아갈 때 먼저 사라짐) */
	float GetTalkUiAlpha() const;
	FText GetTalkName() const;
	FText GetTalkShownText() const;
	bool IsTalkLineDone() const;

	/** 선택지(대화 표 data/dialogue.csv, 장면 끝): 고르는 중인지 · 몇 개 · 글 · 지금 가리킨 것. W/S로 옮기고 E·스페이스·클릭으로 정함 */
	bool IsChoosing() const { return bChoosing; }
	int32 GetTalkChoiceCount() const { return bChoosing ? TalkChoices.Num() : 0; }
	FText GetTalkChoiceText(int32 Index) const;
	int32 GetTalkChoiceIndex() const { return ChoiceIndex; }

	UFUNCTION(BlueprintCallable, Category = "Dorm|Talk")
	void ChooseTalk(int32 Index);

	UFUNCTION(BlueprintCallable, Category = "Dorm|Talk")
	void MoveTalkChoice(int32 Dir);

	UFUNCTION(BlueprintPure, Category = "Dorm|Talk")
	bool IsChoosingTalk() const { return bChoosing; }

	/** 지워지는 대사(UI 장치 3): 먼저 써지는 말(보이는 만큼) · 줄이 그어졌는지 */
	FText GetTalkStruckShown() const;
	bool IsTalkStruckCrossed() const;

protected:
	virtual void BeginPlay() override;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Dorm")
	TObjectPtr<UCameraComponent> Camera;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Dorm")
	TObjectPtr<USpotLightComponent> Flashlight;

	UPROPERTY(Config)
	TSoftObjectPtr<UInputAction> MoveAction;

	UPROPERTY(Config)
	TSoftObjectPtr<UInputAction> LookAction;

	UPROPERTY(Config)
	TSoftObjectPtr<UInputAction> JumpAction;

	UPROPERTY(Config)
	TSoftObjectPtr<UInputAction> CrouchAction;

	UPROPERTY(Config)
	TSoftObjectPtr<UInputAction> InteractAction;

	UPROPERTY(Config)
	TSoftObjectPtr<UInputAction> FlashlightAction;

	/** 긴 대화 표(data/dialogue.csv → DT_Dialogue). 그 캐릭터 "start" 장면이 있으면 카드의 시험 대사 대신 씀 */
	UPROPERTY(Config)
	TSoftObjectPtr<UDataTable> DialogueTable;

	/** 선택지 고를 때 W/S 한 칸 옮기는 간격(초) [작업값] */
	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Talk")
	float ChoiceMoveInterval = 0.22f;

	/** 지워지는 대사: 줄 긋기 전 멈춤(글자 단위, 28글자/초면 약 0.4초) [작업값] */
	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Talk")
	float StruckPause = 12.f;

	/** 서 있을 때 눈높이(캡슐 중심 기준, cm). 캡슐 반높이 88 + 64 = 바닥에서 152 [작업값] — 사용자 11-29 "키가 좀 큼" (160 → 152). DefaultGame.ini에서 바꿀 수 있음 */
	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Move")
	float EyeHeight = 64.f;

	/** 숙였을 때 눈높이(캡슐 중심 기준). 반높이 50 + 40 = 바닥에서 90 [작업값] */
	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Move")
	float CrouchEyeHeight = 40.f;

	/** 걷는 빠르기(cm/s) [작업값]. DefaultGame.ini에서 바꿈 */
	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Move")
	float WalkSpeed = 260.f;

	/** 숙여 걷는 빠르기 */
	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Move")
	float CrouchWalkSpeed = 120.f;

	/** 눈높이가 따라가는 빠르기 */
	UPROPERTY(EditAnywhere, Category = "Dorm|Move")
	float EyeInterpSpeed = 10.f;

	UPROPERTY(EditAnywhere, Category = "Dorm|Interact")
	float InteractRange = 250.f;

	/** 마우스로 화면 돌리는 빠르기 배율 [작업값] — 사용자 11-29 "너무 빠름" (1 → 0.5). DefaultGame.ini에서 바꿈 */
	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Look")
	float LookScale = 0.5f;

	/** 발소리(합성 슬리퍼, tools/audio/make_steps.py): 발밑 바닥에 태그 Surface_Wood가 있으면 나무, 아니면 타일. 경로는 DefaultGame.ini */
	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Sound")
	TArray<TSoftObjectPtr<USoundBase>> StepTile;

	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Sound")
	TArray<TSoftObjectPtr<USoundBase>> StepWood;

	/** 발소리 거리 감쇠 + 울림(리버브) 보내기 */
	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Sound")
	TSoftObjectPtr<USoundAttenuation> StepAttenuation;

	/** 한 걸음 거리(cm) [작업값] — 걷기 260 cm/s면 약 0.29초마다 */
	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Sound")
	float StrideWalk = 75.f;

	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Sound")
	float StrideCrouch = 55.f;

	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Sound")
	float StepVolume = 0.8f;

	/** 걸을 때 화면 흔들림(발걸음 박자) — 끄기·세기는 설정(멀미 대비) [작업값] */
	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Move")
	bool bHeadBob = true;

	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Move", meta = (ClampMin = "0"))
	float HeadBobScale = 1.f;

	/** 위아래 흔들림 폭(cm, 가장 낮은 곳~높은 곳). 발이 닿는 순간이 가장 낮음 = 그때 발소리 */
	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Move")
	float BobHeight = 5.f;

	/** 좌우 흔들림 폭(cm, 한쪽). 두 걸음에 한 번 왕복 */
	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Move")
	float BobSway = 2.5f;

	/** 숙여 걸으면 조용히 */
	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Sound")
	float CrouchStepVolume = 0.4f;

	/** 손전등 켜고 끌 때 "철컥"(Freesound CC0, tools/audio/slice_flash.py) — 경로는 DefaultGame.ini [사용자 12-01 "6"] */
	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Sound")
	TSoftObjectPtr<USoundBase> FlashClick;

	/** [작업값] 게임 중 녹음으로 맞춤 */
	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Sound")
	float FlashClickVolume = 0.5f;

	/** 끌 때는 음을 조금 낮춰 켤 때와 구별 */
	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Sound")
	float FlashOffPitch = 0.9f;

	/** 대화 카메라: 가로 시야각(도) · 다가가는/돌아오는 시간(초) · 보여 줄 범위(카드 키 비율: 위 = 머리 위 여백, 아래 = 허벅지) [작업값] */
	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Talk")
	float TalkFov = 46.f;

	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Talk")
	float TalkInSeconds = 0.75f;

	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Talk")
	float TalkOutSeconds = 0.55f;

	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Talk")
	float TalkFrameTop = 1.05f;

	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Talk")
	float TalkFrameBottom = 0.48f;

	/** 카드 가운데가 화면 가로 어디에 오나(0.5 = 가운데, 작을수록 왼쪽) — 기준 그림처럼 왼쪽 조금 [작업값] */
	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Talk")
	float TalkScreenX = 0.40f;

	/** 배경 흐림(카메라 초점 흐림): 조리개 값(작을수록 많이 흐림) · 센서 폭(mm, 클수록 많이 흐림) [작업값] */
	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Talk")
	float TalkFstop = 1.0f;

	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Talk")
	float TalkSensorWidth = 70.f;

	/** 글자 나오는 빠르기(글자/초) */
	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Talk")
	float TalkCharsPerSecond = 28.f;

private:
	void Move(const FInputActionValue& Value);
	void Look(const FInputActionValue& Value);
	void CrouchStart();
	void CrouchStop();
	void UpdateFocus();
	void JumpPressed();
	void UpdateTalk(float DeltaSeconds);
	void ApplyTalkBlur(float A);
	ADormPaperCard* FindTalkCandidate() const;
	void EndTalk();
	void UpdateSteps(float DeltaSeconds);
	void PlayStep(float Volume);
	FVector HeadBobOffset() const;

	UPROPERTY(Transient)
	TObjectPtr<ADormInteractable> Focus;

	UPROPERTY(Transient)
	TObjectPtr<ADormPaperCard> TalkCard;

	UPROPERTY(Transient)
	TObjectPtr<ADormPaperCard> TalkCandidate;

	UPROPERTY(Transient)
	TObjectPtr<UDataTable> Dialogue;

	TArray<FDormTalkChoice> TalkChoices;
	int32 ChoiceIndex = 0;
	bool bChoosing = false;
	double LastChoiceMove = 0.0;
	FName TalkCast;
	UDataTable* GetDialogue();
	/** 지금 줄의 지워지는 말이 차지하는 글자 단위(없으면 0) */
	float StruckUnits() const;

	/** 대화 카메라: 0 = 평소 눈 · 1 = 카드 앞. 들어갈 땐 시작 자세 → 카드 앞, 나올 땐 카드 앞 → 지금 평소 눈 */
	float TalkBlend = 0.f;
	bool bTalkLeaving = false;
	int32 TalkLine = 0;
	float TalkReveal = 0.f;
	FVector TalkFromLoc = FVector::ZeroVector;
	FQuat TalkFromRot = FQuat::Identity;
	float TalkFromFov = 80.f;
	FVector TalkLoc = FVector::ZeroVector;
	FQuat TalkRot = FQuat::Identity;
	float TalkFovNow = 46.f;
	/** 카메라 → 카드 거리(초점) */
	float TalkFocus = 200.f;
	float BaseFov = 80.f;

	float EyeZ = 64.f;
	/** 걸음 박자 0~1(0 = 발이 닿는 순간) · 몇 번째 걸음(좌우 번갈아) · 흔들림 세기(서면 0, 걸으면 1로 부드럽게) */
	float StepPhase = 0.5f;
	int32 StepCount = 0;
	float BobWeight = 0.f;
	int32 LastStep = -1;
};
