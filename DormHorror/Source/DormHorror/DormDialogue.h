#pragma once

#include "CoreMinimal.h"
#include "Engine/DataTable.h"
#include "DormPaperCard.h"
#include "DormDialogue.generated.h"

/**
 * 긴 대화(카메라 줌 대화창) 한 줄. 원본 data/dialogue.csv → DT_Dialogue.
 * 대화 = 캐릭터(Cast)마다 장면(Node) 묶음. 말 걸면 Node "start"부터.
 * Kind = line(대사, Order 순) | choice(장면 끝에 나오는 선택지, 최대 3개, Order 순 — 고르면 Goto 장면으로, 비우거나 end면 끝)
 */
USTRUCT(BlueprintType)
struct FDormDialogueRow : public FTableRowBase
{
	GENERATED_BODY()

	/** 카드 그림 이름 card_<Cast>_front 의 Cast */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dorm")
	FName Cast;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dorm")
	FName Node;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dorm")
	int32 Order = 0;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dorm")
	FName Kind;

	/** 대사: 그 줄 표정 · 선택지: 고른 뒤 캐릭터 표정(비우면 그대로) */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dorm")
	FName Expression;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dorm")
	FText Text;

	/** 대사 앞에 잠깐 보였다가 줄 그어지는 말(UI 장치 3 "지워지는 대사", 비우면 없음) */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dorm")
	FText Struck;

	/** 선택지가 가는 장면 */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dorm")
	FName Goto;

	/** 선택지 호감도 변화 */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Dorm")
	int32 Affinity = 0;
};

/** 화면에 띄울 선택지 하나 */
USTRUCT(BlueprintType)
struct FDormTalkChoice
{
	GENERATED_BODY()

	UPROPERTY(BlueprintReadOnly, Category = "Dorm")
	FText Text;

	UPROPERTY(BlueprintReadOnly, Category = "Dorm")
	FName Goto;

	UPROPERTY(BlueprintReadOnly, Category = "Dorm")
	FName Expression;

	UPROPERTY(BlueprintReadOnly, Category = "Dorm")
	int32 Affinity = 0;
};

namespace DormDialogue
{
	/** Cast의 Node 장면을 읽음(대사 → OutLines, 선택지 → OutChoices). 그 장면이 표에 없으면 false */
	bool LoadNode(const UDataTable* Table, FName Cast, FName Node, TArray<FDormTalkLine>& OutLines, TArray<FDormTalkChoice>& OutChoices);
}
