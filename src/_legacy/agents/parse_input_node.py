"""入力解析ノード。

ユーザーの一括テキスト入力を LLM で解析し、ParsedInput に変換する。
"""

from langchain_core.exceptions import OutputParserException
from openai import APIError, APITimeoutError

from src.models.schema import ParsedInput
from src.models.state import AgentState
from src.prompts.parse_input import PARSE_INPUT_PROMPT
from src.utils.llm_factory import create_chat_llm


def parse_input(state: AgentState) -> dict[str, ParsedInput | list[str]]:
    """ユーザー入力を構造化データにパースする。

    Args:
        state: user_input フィールドを含むエージェントステート。

    Returns:
        parsed_input と errors を含む辞書。
    """
    llm = create_chat_llm()

    # LLMに構造化出力を要求
    structured_llm = llm.with_structured_output(ParsedInput)
    chain = PARSE_INPUT_PROMPT | structured_llm

    try:
        parsed: ParsedInput = chain.invoke({"user_input": state["user_input"]})
    except (OutputParserException, APIError, APITimeoutError) as api_error:
        return {
            "parsed_input": ParsedInput(theme="", key_points=[]),
            "errors": [f"入力解析エラー: {api_error}"],
        }

    # テーマが空の場合はエラーとして記録
    errors: list[str] = []
    if not parsed.theme:
        errors.append("テーマが入力から読み取れませんでした。テーマを指定してください。")

    return {"parsed_input": parsed, "errors": errors}
