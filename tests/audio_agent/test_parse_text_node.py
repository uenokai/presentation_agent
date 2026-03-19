import os
import pytest
import tempfile
from audio_agent.models.state import AudioAgentState
from audio_agent.nodes.parse_text_node import parse_text_node

@pytest.fixture
def sample_draft_file():
    content = """# スライド1
ここはスライド1のテキストです。
改行も含まれます。

## スライド2
スライド2のテキストです。

# スライド3

スライド3のテキストです。
"""
    fd, path = tempfile.mkstemp(suffix=".md")
    with os.fdopen(fd, 'w', encoding='utf-8') as f:
        f.write(content)
    
    yield path
    
    os.remove(path)

def test_parse_text_node_valid(sample_draft_file):
    # 初期状態として、一時ファイルのパスを渡す
    state = AudioAgentState(draft_file_path=sample_draft_file)
    
    result = parse_text_node(state)
    
    assert "error" not in result
    assert "slides" in result
    
    slides = result["slides"]
    assert len(slides) == 3
    
    assert slides[0].slide_number == 1
    assert "ここはスライド1のテキストです。" in slides[0].original_text
    assert "改行も含まれます。" in slides[0].original_text
    
    assert slides[1].slide_number == 2
    assert "スライド2のテキストです。" in slides[1].original_text
    
    assert slides[2].slide_number == 3
    assert "スライド3のテキストです。" in slides[2].original_text

def test_parse_text_node_file_not_found():
    state = AudioAgentState(draft_file_path="dummy_not_exist.md")
    result = parse_text_node(state)
    
    assert "error" in result
    assert "入力ファイルが見つかりません" in result["error"]
