"""LangGraphエージェントのグラフ定義。

ワークフロー全体のノード接続と実行順序を定義する。
"""

from langgraph.graph import END, StateGraph

from src.agents.generate_audio_node import generate_audio
from src.agents.generate_script_node import generate_script
from src.agents.generate_slides_node import generate_slides
from src.agents.parse_input_node import parse_input
from src.models.state import AgentState


def _check_state_field(
    state: AgentState,
    field_name: str,
    next_node: str,
) -> str:
    """ステート上のフィールドを検査し、次ノードを決定する共通ヘルパー。

    フィールドが空（空文字列・空リスト）の場合は END を返し、
    値が存在する場合は next_node を返す。

    Args:
        state: 現在のエージェントステート。
        field_name: 検査対象のフィールド名。
        next_node: フィールドに値がある場合の遷移先ノード名。

    Returns:
        次のノード名、または END。
    """
    value = state.get(field_name, None)
    # 文字列フィールドの場合は strip() で空白のみも検出
    if isinstance(value, str):
        return next_node if value.strip() else END
    # リスト・その他の場合は真偽値で判定
    return next_node if value else END


def _should_continue_after_parse(state: AgentState) -> str:
    """入力パース後の条件分岐。エラーがあれば終了する。"""
    if state.get("errors", []):
        return END
    return "generate_slides"


def _should_continue_after_slides(state: AgentState) -> str:
    """スライド生成後の条件分岐。

    errorsにはMarpバリデーション警告が含まれる場合があるため、
    slides_markdownの存在をもって成功と判定する。
    """
    return _check_state_field(state, "slides_markdown", "generate_script")


def _should_continue_after_script(state: AgentState) -> str:
    """原稿生成後の条件分岐。原稿があれば音声生成に進む。"""
    return _check_state_field(state, "narration_script", "generate_audio")


def build_graph() -> StateGraph:
    """全パイプライン用のLangGraphワークフローを構築する。

    Returns:
        コンパイル済みのStateGraphインスタンス。
    """
    workflow = StateGraph(AgentState)

    workflow.add_node("parse_input", parse_input)
    workflow.add_node("generate_slides", generate_slides)
    workflow.add_node("generate_script", generate_script)
    workflow.add_node("generate_audio", generate_audio)

    workflow.set_entry_point("parse_input")
    workflow.add_conditional_edges(
        "parse_input",
        _should_continue_after_parse,
        {"generate_slides": "generate_slides", END: END},
    )
    workflow.add_conditional_edges(
        "generate_slides",
        _should_continue_after_slides,
        {"generate_script": "generate_script", END: END},
    )
    workflow.add_conditional_edges(
        "generate_script",
        _should_continue_after_script,
        {"generate_audio": "generate_audio", END: END},
    )
    workflow.add_edge("generate_audio", END)

    return workflow.compile()
