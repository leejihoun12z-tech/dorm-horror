#pragma once

#include "CoreMinimal.h"
#include "GameFramework/HUD.h"
#include "Styling/SlateBrush.h"
#include "Styling/SlateTypes.h"
#include "DormHUD.generated.h"

class SWidget;

/** 회색 상자 판 글자 화면: 며칠째·시간대·할 일 / 가운데 점 / 상호작용 안내 / 잠깐 뜨는 말 */
UCLASS()
class DORMHORROR_API ADormHUD : public AHUD
{
	GENERATED_BODY()

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;

private:
	FText GetPromptText() const;
	FText GetMessageText() const;
	/** 대화(12-02): 대화창 · 이름 · 글 · 넘김 표시 / 대화 중엔 위 글·가운데 점·안내를 숨김 */
	EVisibility GetTalkBoxVisibility() const;
	EVisibility GetWorldUiVisibility() const;
	EVisibility GetTalkNextVisibility() const;
	FLinearColor GetTalkTint() const;
	FText GetTalkName() const;
	FText GetTalkText() const;
	const class ADormPlayerCharacter* Player() const;

	TSharedPtr<SWidget> Root;

	/** 대화창 판·이름표 둥근 모양(위젯이 가리켜 쓰므로 HUD가 들고 있음) */
	FSlateBrush BoxBrush;
	FSlateBrush NameBrush;
	/** 선택지 판(둥근) · 지워지는 대사 줄 긋기 글 모양 */
	FSlateBrush ChoiceBrush;
	FTextBlockStyle StruckStyle;
};
