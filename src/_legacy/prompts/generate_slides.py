"""スライド生成用プロンプトテンプレート。

ParsedInput の内容を元に Marp 形式のスライド Markdown を生成する。
"""

from langchain_core.prompts import ChatPromptTemplate

GENERATE_SLIDES_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            (
                "あなたはプレゼンテーション資料の作成者です。\n"
                "与えられた情報を元に、Marp形式のスライドMarkdownを生成してください。\n\n"
                "## Marp形式のルール\n"
                "1. 先頭に以下のフロントマターを必ず含めること:\n"
                "```\n"
                "---\n"
                "marp: true\n"
                "theme: default\n"
                "paginate: true\n"
                "---\n"
                "```\n"
                "2. スライドの区切りは `---` を使用すること\n"
                "3. 最初のスライドはタイトルスライドとすること\n"
                "4. 最後のスライドは「まとめ」スライドとすること\n"
                "5. 各スライドは見出し（## または ###）で始めること\n"
                "6. 箇条書きを活用し、1スライドあたり3〜5項目以内に収めること\n"
                "7. Markdown以外のテキスト（説明文やコメント）は出力しないこと\n\n"
                "## 注意事項\n"
                "- 指定されたスライド枚数に合わせて内容を調整すること\n"
                "- 対象者に合わせた表現レベルにすること\n"
                "- 日本語で出力すること"
            ),
        ),
        (
            "human",
            (
                "以下の内容でスライドを作成してください。\n\n"
                "テーマ: {theme}\n"
                "対象者: {target_audience}\n"
                "スライド枚数: {slide_count}枚\n"
                "要点:\n{key_points}"
            ),
        ),
    ]
)
