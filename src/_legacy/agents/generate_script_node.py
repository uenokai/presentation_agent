"""読み上げ原稿生成ノード。

生成されたMarpスライドMarkdownからLLMで各スライドの読み上げ原稿を生成する。
"""

from langchain_core.exceptions import OutputParserException
from openai import APIError, APITimeoutError

from src.models.schema import NarrationScript, SlideScript
from src.models.state import AgentState
from src.prompts.generate_script import GENERATE_SCRIPT_PROMPT
from src.utils.llm_factory import create_chat_llm


def generate_script(
    state: AgentState,
) -> dict[str, list[SlideScript] | list[str]]:
    """スライドMarkdownから読み上げ原稿を生成する。

    Args:
        state: slides_markdown フィールドを含むエージェントステート。

    Returns:
        narration_script と errors を含む辞書。
    """
    slides_markdown = state.get("slides_markdown", "")
    errors: list[str] = list(state.get("errors", []))

    if not slides_markdown.strip():
        errors.append("原稿生成エラー: スライドMarkdownが空です")
        return {"narration_script": [], "errors": errors}

    llm = create_chat_llm()

    # NarrationScript Pydanticモデルで構造化出力を強制
    structured_llm = llm.with_structured_output(NarrationScript)
    chain = GENERATE_SCRIPT_PROMPT | structured_llm

    try:
        result: NarrationScript = chain.invoke(
            {"slides_markdown": slides_markdown}
        )
    except (OutputParserException, APIError, APITimeoutError) as api_error:
        errors.append(f"原稿生成エラー: {api_error}")
        return {"narration_script": [], "errors": errors}

    return {"narration_script": result.slides, "errors": errors}
