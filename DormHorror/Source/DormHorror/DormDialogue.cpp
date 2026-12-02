#include "DormDialogue.h"

bool DormDialogue::LoadNode(const UDataTable* Table, FName Cast, FName Node, TArray<FDormTalkLine>& OutLines, TArray<FDormTalkChoice>& OutChoices)
{
	OutLines.Reset();
	OutChoices.Reset();
	if (!Table || Cast.IsNone() || Node.IsNone())
	{
		return false;
	}
	TArray<const FDormDialogueRow*> Lines;
	TArray<const FDormDialogueRow*> Choices;
	static const FName ChoiceKind(TEXT("choice"));
	Table->ForeachRow<FDormDialogueRow>(TEXT("DormDialogue"), [&](const FName&, const FDormDialogueRow& Row)
	{
		if (Row.Cast == Cast && Row.Node == Node)
		{
			(Row.Kind == ChoiceKind ? Choices : Lines).Add(&Row);
		}
	});
	if (Lines.Num() == 0 && Choices.Num() == 0)
	{
		return false;
	}
	auto ByOrder = [](const FDormDialogueRow& A, const FDormDialogueRow& B) { return A.Order < B.Order; };
	Lines.Sort(ByOrder);
	Choices.Sort(ByOrder);
	for (const FDormDialogueRow* R : Lines)
	{
		FDormTalkLine L;
		L.Expression = R->Expression;
		L.Text = R->Text;
		L.Struck = R->Struck;
		OutLines.Add(L);
	}
	for (int32 i = 0; i < Choices.Num() && i < 3; ++i)
	{
		FDormTalkChoice C;
		C.Text = Choices[i]->Text;
		C.Goto = Choices[i]->Goto;
		C.Expression = Choices[i]->Expression;
		C.Affinity = Choices[i]->Affinity;
		OutChoices.Add(C);
	}
	return true;
}
