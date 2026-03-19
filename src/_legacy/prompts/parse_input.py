"""入力解析用プロンプトテンプレート。

ユーザーの一括テキスト入力を ParsedInput 形式に構造化する。
"""

from langchain_core.prompts import ChatPromptTemplate

PARSE_INPUT_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            (
                "あなたはプレゼンテーション資料作成のアシスタントです。\n"
                "ユーザーの入力テキストから以下の情報を抽出し、JSON形式で返してください。\n\n"
                "抽出する項目:\n"
                "- theme (string, 必須): プレゼンテーションのテーマ\n"
                "- target_audience (string): 対象者。未指定の場合は「一般」\n"
                "- slide_count (integer): スライド枚数。未指定の場合は 5\n"
                "- key_points (array of strings): 要点リスト。未指定の場合は空配列\n\n"
                "注意事項:\n"
                "- テーマが読み取れない場合は theme に空文字を設定してください\n"
                "- 数値は必ず整数で返してください\n"
                "- JSON以外のテキストは出力しないでください"
            ),
        ),
        ("human", "{user_input}"),
    ]
)
