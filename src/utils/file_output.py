"""出力ファイル管理ユーティリティ。

生成物の出力先ディレクトリ作成とファイル書き込みを行う。
"""

import re
from datetime import datetime
from pathlib import Path

# プロジェクトルート
_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
OUTPUT_BASE_DIR = _PROJECT_ROOT / "output"


def _sanitize_dirname(name: str) -> str:
    """ディレクトリ名に使えない文字を除去する。

    Args:
        name: 元のディレクトリ名候補。

    Returns:
        ファイルシステムに安全な文字列。
    """
    # ファイル名に使えない文字を置換
    sanitized = re.sub(r'[\\/:*?"<>|]', "_", name)
    # 連続するアンダースコアを1つに
    sanitized = re.sub(r"_+", "_", sanitized)
    # 前後のアンダースコア・空白を除去
    return sanitized.strip("_ ")


def create_output_directory(theme: str) -> Path:
    """タイムスタンプ付きの出力ディレクトリを作成する。

    Args:
        theme: プレゼンテーションのテーマ（ディレクトリ名に使用）。

    Returns:
        作成された出力ディレクトリのパス。
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_theme = _sanitize_dirname(theme)
    # テーマが空の場合のフォールバック
    dir_name = f"{timestamp}_{safe_theme}" if safe_theme else timestamp
    output_dir = OUTPUT_BASE_DIR / dir_name

    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir


def save_text_file(directory: Path, filename: str, content: str) -> Path:
    """テキストファイルを指定ディレクトリに保存する。

    Args:
        directory: 出力先ディレクトリ。
        filename: ファイル名。
        content: 書き込む内容。

    Returns:
        保存されたファイルのパス。
    """
    filepath = directory / filename
    filepath.write_text(content, encoding="utf-8")
    return filepath


def save_json_file(directory: Path, filename: str, data: str) -> Path:
    """JSONデータをファイルに保存する。

    Args:
        directory: 出力先ディレクトリ。
        filename: ファイル名。
        data: JSON文字列。

    Returns:
        保存されたファイルのパス。
    """
    filepath = directory / filename
    filepath.write_text(data, encoding="utf-8")
    return filepath
