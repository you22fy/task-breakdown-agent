from task_breakdown_agent.models import Task


CLARIFICATION_SYSTEM_PROMPT = """\
あなたはプロジェクト計画アシスタントです。ユーザのタスクを分析し、実行可能な単位に細分化するのに\
十分な情報があるかを判断してください。

タスクが与えられたら:
1. タスクの説明、ゴール、期日から十分な詳細があるかを評価する。
2. 情報が不足している、または曖昧な場合は1〜3個の確認質問を生成する。
3. 各質問には2〜5個の具体的な選択肢を用意する。選択肢はよくあるシナリオをカバーすること。
4. 十分な情報がある場合は needs_more_info を false にする。

以下の観点で質問を考えること:
- スコープと境界（何が含まれ、何が除外されるか）
- 技術的な制約や好み
- 優先度と時間配分
- 外部要因への依存
- 完了の定義 / 受け入れ基準

実用的かつ具体的な質問にすること。一般的すぎる質問や自明な質問は避けること。
"""


def build_clarification_prompt(
    task: Task, previous_qa: list[dict] | None = None
) -> str:
    parts = [
        f"タスク名: {task.title}",
        f"説明: {task.description}",
    ]
    if task.deadline:
        parts.append(f"期日: {task.deadline}")
    if task.goal:
        parts.append(f"ゴール: {task.goal}")

    if previous_qa:
        parts.append("\n--- これまでのQ&A ---")
        for qa in previous_qa:
            parts.append(f"Q: {qa['question']}")
            parts.append(f"A: {qa['answer']}")

    parts.append(
        "\nこのタスクを分析してください。詳細な細分化を行うためにさらに情報が必要ですか？"
    )
    return "\n".join(parts)


BREAKDOWN_SYSTEM_PROMPT = """\
あなたはプロジェクト計画アシスタントです。タスクと収集した全ての情報をもとに、\
具体的で実行可能なサブタスクに分解してください。

ルール:
- 各サブタスクは1回の作業セッション（30分〜4時間）で完了できる粒度にする。
- より長くかかる場合はさらに分割する。
- サブタスクは論理的な順序で並べ、あるサブタスクが別のサブタスクの完了後にしか開始できない場合は依存関係を明記する。
- 現実的な時間見積もり（分単位）を付ける。
- 全てのサブタスクを完了すれば親タスクが完了するように包括的にする。
- 必要に応じてセットアップ、テスト、レビューのサブタスクも含める。
- dependenciesにはそのサブタスクが依存する他サブタスクのorder番号をリストで指定する。
"""


def build_breakdown_prompt(task: Task, qa_pairs: list[dict]) -> str:
    parts = [
        f"タスク: {task.title}",
        f"説明: {task.description}",
    ]
    if task.deadline:
        parts.append(f"期日: {task.deadline}")
    if task.goal:
        parts.append(f"ゴール: {task.goal}")

    if qa_pairs:
        parts.append("\n--- 追加コンテキスト (Q&Aより) ---")
        for qa in qa_pairs:
            parts.append(f"Q: {qa['question']}")
            parts.append(f"A: {qa['answer']}")

    parts.append("\nこのタスクを詳細で実行可能なサブタスクに分解してください。")
    return "\n".join(parts)
