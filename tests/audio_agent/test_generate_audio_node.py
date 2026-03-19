import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock

from audio_agent.models.state import AudioAgentState, SlideAudioData
from audio_agent.nodes.generate_audio_node import generate_audio_node

@pytest.fixture
def sample_state():
    return AudioAgentState(
        draft_file_path="dummy.md",
        slides=[
            SlideAudioData(slide_number=1, original_text="こんにちは。"),
            SlideAudioData(slide_number=2, original_text="これはテストです。")
        ]
    )

@patch("audio_agent.nodes.generate_audio_node.synthesize_speech")
def test_generate_audio_node_valid(mock_synthesize, sample_state):
    # synthesize_speech が出力パスをそのまま返すモック
    mock_synthesize.side_effect = lambda text, output_path, **kwargs: output_path
    
    result = generate_audio_node(sample_state)
    
    assert "error" not in result
    assert "slides" in result
    
    slides = result["slides"]
    assert len(slides) == 2
    
    # モックが正しく呼ばれたか確認
    assert mock_synthesize.call_count == 2
    
    # 状態が更新され、パスが設定されていること
    assert slides[0].audio_file_path is not None
    assert str(Path("output/audio/1.mp3")) in slides[0].audio_file_path
    
    assert slides[1].audio_file_path is not None
    assert str(Path("output/audio/2.mp3")) in slides[1].audio_file_path

@patch("audio_agent.nodes.generate_audio_node.synthesize_speech")
def test_generate_audio_node_empty_slides(mock_synthesize):
    state = AudioAgentState(slides=[])
    result = generate_audio_node(state)
    
    assert "error" in result
    assert "スライドデータがありません" in result["error"]
    assert mock_synthesize.call_count == 0

@patch("audio_agent.nodes.generate_audio_node.synthesize_speech")
def test_generate_audio_node_api_error(mock_synthesize, sample_state):
    # API呼び出し中にエラーが発生した場合のテスト
    mock_synthesize.side_effect = Exception("API呼び出しエラー")
    
    result = generate_audio_node(sample_state)
    
    assert "error" in result
    assert "音声生成中にエラーが発生しました" in result["error"]
    assert "API呼び出しエラー" in result["error"]
