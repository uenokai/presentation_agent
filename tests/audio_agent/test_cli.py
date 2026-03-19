import pytest
from unittest.mock import patch, MagicMock
import sys
from pathlib import Path

from audio_agent.cli import main

@patch("audio_agent.cli.Path.exists")
@patch("audio_agent.cli.create_audio_agent_graph")
@patch("audio_agent.cli.sys.argv", ["cli.py", "--draft", "docs/dummy.md"])
def test_cli_success(mock_create_graph, mock_path_exists):
    mock_path_exists.return_value = True
    
    mock_graph = MagicMock()
    # 成功時の結果をモック
    slide_mock = MagicMock()
    slide_mock.slide_number = 1
    slide_mock.audio_file_path = "output/audio/1.mp3"
    
    mock_graph.invoke.return_value = {
        "slides": [slide_mock]
    }
    mock_create_graph.return_value = mock_graph
    
    # 標準出力をキャプチャしてエラーにならないかテスト
    main()
    
    assert mock_graph.invoke.called
    args, _ = mock_graph.invoke.call_args
    state = args[0]
    expected_path = str(Path("docs/dummy.md"))
    assert state.draft_file_path == expected_path

@patch("audio_agent.cli.Path.exists")
@patch("audio_agent.cli.sys.argv", ["cli.py", "--draft", "not_exist.md"])
def test_cli_file_not_found(mock_path_exists):
    mock_path_exists.return_value = False
    
    with pytest.raises(SystemExit) as excinfo:
        main()
    
    assert excinfo.value.code == 1

@patch("audio_agent.cli.Path.exists")
@patch("audio_agent.cli.create_audio_agent_graph")
@patch("audio_agent.cli.sys.argv", ["cli.py", "--draft", "docs/dummy.md"])
def test_cli_graph_error(mock_create_graph, mock_path_exists):
    mock_path_exists.return_value = True
    
    mock_graph = MagicMock()
    mock_graph.invoke.return_value = {
        "error": "何らかのエラー"
    }
    mock_create_graph.return_value = mock_graph
    
    with pytest.raises(SystemExit) as excinfo:
        main()
    
    assert mock_graph.invoke.called
    assert excinfo.value.code == 1
