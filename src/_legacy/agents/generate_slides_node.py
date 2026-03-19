"""スライド生成ノード。

ParsedInput を元に LLM で Marp 形式のスライド Markdown を生成する。
"""

import re

from langchain_core.exceptions import OutputParserException
from openai import APIError, APITimeoutError

from src.models.state import AgentState
from src.prompts.generate_slides import GENERATE_SLIDES_PROMPT
from src.utils.llm_factory import create_chat_llm
from src.utils.marp_validator import validate_marp_markdown


def _strip_code_fence(text: str) -> str:
    """LLM出力に含まれるコードブロックの囲みを除去する。

    Args:
        text: LLMの生成テキスト。

    Returns:
        コードブロックの囲み（```markdown ... ```）を除去したテキスト。
    """
    stripped = text.strip()
    # ```markdown\n ... \n``` や ```\n ... \n``` を除去
    pattern = r"^```(?:markdown|md)?\s*\n(.*?)\n```\s*$"
    match = re.match(pattern, stripped, re.DOTALL)
    if match:
        return match.group(1).strip()
    return stripped


def generate_slides(state: AgentState) -> dict[str, str | list[str]]:
    """ParsedInput からスライドMarkdownを生成する。

    Args:
        state: parsed_input フィールドを含むエージェントステート。

    Returns:
        slides_markdown と errors を含む辞書。
    """
    parsed_input = state["parsed_input"]
    llm = create_chat_llm()

    # 要点リストを箇条書きテキストに変換
    key_points_text = "\n".join(
        f"- {point}" for point in parsed_input.key_points
    ) if parsed_input.key_points else "- （指定なし。テーマから適切な要点を考えてください）"

    chain = GENERATE_SLIDES_PROMPT | llm

    try:
        result = chain.invoke({
            "theme": parsed_input.theme,
            "target_audience": parsed_input.target_audience,
            "slide_count": parsed_input.slide_count,
            "key_points": key_points_text,
        })
        markdown = _strip_code_fence(result.content)
    except (OutputParserException, APIError, APITimeoutError) as api_error:
        return {
            "slides_markdown": "",
            "errors": state.get("errors", []) + [f"スライド生成エラー: {api_error}"],
        }

    # Marp形式のバリデーション
    is_valid, validation_errors = validate_marp_markdown(markdown)
    errors = state.get("errors", [])
    if not is_valid:
        errors = errors + [
            f"Marpバリデーション警告: {validation_msg}"
            for validation_msg in validation_errors
        ]

    return {"slides_markdown": markdown, "errors": errors}

