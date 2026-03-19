import pytest
from unittest.mock import patch, MagicMock

from audio_agent.models.state import AudioAgentState, SlideAudioData
from audio_agent.graph import create_audio_agent_graph

@patch("audio_agent.graph.parse_text_node")
@patch("audio_agent.graph.generate_audio_node")
def test_audio_agent_graph_success(mock_generate, mock_parse):
    # モックの設定
    mock_parse.return_value = {
        "slides": [SlideAudioData(slide_number=1, original_text="Test")]
    }
    mock_generate.return_value = {
        "slides": [SlideAudioData(slide_number=1, original_text="Test", audio_file_path="output/1.mp3")]
    }
    
    graph = create_audio_agent_graph()
    initial_state = AudioAgentState(draft_file_path="dummy.md")
    
    result = graph.invoke(initial_state)
    
    assert mock_parse.called
    assert mock_generate.called
    
    assert "error" not in result or result["error"] is None
    assert len(result["slides"]) == 1
    assert result["slides"][0].audio_file_path == "output/1.mp3"

@patch("audio_agent.graph.parse_text_node")
@patch("audio_agent.graph.generate_audio_node")
def test_audio_agent_graph_parse_error(mock_generate, mock_parse):
    # パースでエラーになった場合の設定
    mock_parse.return_value = {
        "error": "パースに失敗しました"
    }
    
    graph = create_audio_agent_graph()
    initial_state = AudioAgentState(draft_file_path="dummy.md")
    
    result = graph.invoke(initial_state)
    
    assert mock_parse.called
    # パースエラーがあるので音声生成ノードは呼ばれないはず
    assert not mock_generate.called
    
    assert result["error"] == "パースに失敗しました"
