#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "DormPlayerCharacter.generated.h"

class UCameraComponent;
class USpotLightComponent;
class UInputAction;
class USoundBase;
class USoundAttenuation;
class ADormInteractable;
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

	/** 숙여 걸으면 조용히 */
	UPROPERTY(EditAnywhere, Config, Category = "Dorm|Sound")
	float CrouchStepVolume = 0.4f;

private:
	void Move(const FInputActionValue& Value);
	void Look(const FInputActionValue& Value);
	void CrouchStart();
	void CrouchStop();
	void UpdateFocus();
	void UpdateSteps(float DeltaSeconds);
	void PlayStep(float Volume);

	UPROPERTY(Transient)
	TObjectPtr<ADormInteractable> Focus;

	float EyeZ = 64.f;
	float StepDist = 0.f;
	int32 LastStep = -1;
};
