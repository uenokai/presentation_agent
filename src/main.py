"""CLI エントリーポイント。

音声エージェントを起動する。
"""

import sys
from pathlib import Path

# 物理的・システム的再発防止: srcディレクトリをPYTHONPATHに追加して、どこから起動してもaudio_agentモジュールをインポート可能にする
src_root = Path(__file__).resolve().parent
if str(src_root) not in sys.path:
    sys.path.insert(0, str(src_root))


def main() -> None:
    """メインの実行関数。音声エージェントのCLIを起動する。"""
    from audio_agent.cli import main as run_audio_agent
    run_audio_agent()


if __name__ == "__main__":
    main()
