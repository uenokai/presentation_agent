"""LangGraphエージェントのステート定義。

全ノード間で共有されるデータフローを型安全に定義する。
"""

from typing import TypedDict

from src.models.schema import ParsedInput, SlideScript


class AgentState(TypedDict, total=False):
    """LangGraphワークフロー全体で共有されるステート。

    Attributes:
        user_input: ユーザーの生入力テキスト。
        parsed_input: パース済みの構造化入力データ。
        slides_markdown: 生成されたMarp形式のスライドMarkdown。
        narration_script: スライドごとの読み上げ原稿リスト。
        audio_file_paths: 生成された音声ファイルのパスリスト。
        output_directory: 出力先ディレクトリのパス。
        errors: 処理中に発生したエラーメッセージのリスト。
    """

    user_input: str
    parsed_input: ParsedInput
    slides_markdown: str
    narration_script: list[SlideScript]
    audio_file_paths: list[str]
    output_directory: str
    errors: list[str]
