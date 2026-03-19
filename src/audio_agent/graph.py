from langgraph.graph import StateGraph, START, END

from audio_agent.models.state import AudioAgentState
from audio_agent.nodes.parse_text_node import parse_text_node
from audio_agent.nodes.generate_audio_node import generate_audio_node

def create_audio_agent_graph() -> StateGraph:
    """
    音声生成エージェントのLangGraphワークフローを構築する。
    パース処理 -> 音声生成処理 の直線パイプライン。
    
    Returns:
        構築済みのStateGraphコンパイルオブジェクト
    """
    workflow = StateGraph(AudioAgentState)
    
    # ノードの追加
    workflow.add_node("parse_text", parse_text_node)
    workflow.add_node("generate_audio", generate_audio_node)
    
    # エッジの追加（直線パイプライン）
    workflow.add_edge(START, "parse_text")
    
    # パース処理完了後、エラーがあれば終了、なければ音声生成へ
    def route_after_parse(state: AudioAgentState) -> str:
        if state.error:
            return END
        return "generate_audio"
        
    workflow.add_conditional_edges("parse_text", route_after_parse)
    
    # 音声生成が完了したら終了
    workflow.add_edge("generate_audio", END)
    
    return workflow.compile()
