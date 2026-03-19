import argparse
import sys
from pathlib import Path

from audio_agent.models.state import AudioAgentState
from audio_agent.graph import create_audio_agent_graph

def main():
    parser = argparse.ArgumentParser(description="読み上げ音声生成エージェント")
    parser.add_argument(
        "--draft",
        type=str,
        default="docs/draft.md",
        help="入力元となる原稿ファイル（Markdown）のパス"
    )
    parser.add_argument(
        "--voice",
        type=str,
        default=None,
        help="使用する音声（ボイス名）。指定がない場合は設定ファイルのデフォルト値を使用します。"
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="output/audio",
        help="音声ファイルの出力先ディレクトリ"
    )
    args = parser.parse_args()

    draft_path = Path(args.draft)
    if not draft_path.exists():
        print(f"エラー: 元原稿が見つかりません: {draft_path}", file=sys.stderr)
        sys.exit(1)

    print("=== 音声生成エージェントを開始します ===")
    print(f"入力ファイル: {draft_path}")
    
    # グラフの構築と初期状態の設定
    graph = create_audio_agent_graph()
    
    # voice か output_dir が指定されている場合はステートに反映
    state_args = {"draft_file_path": str(draft_path)}
    if args.voice:
        state_args["voice"] = args.voice
        print(f"使用ボイス: {args.voice}")
    
    if args.output_dir:
        state_args["output_dir"] = args.output_dir
        print(f"出力ディレクトリ: {args.output_dir}")
    
    initial_state = AudioAgentState(**state_args)
    
    try:
        # 実行
        print("テキストを解析し、音声を生成中...")
        result = graph.invoke(initial_state)
        
        if result.get("error"):
            print(f"エラー終了: {result['error']}", file=sys.stderr)
            sys.exit(1)
            
        slides = result.get("slides", [])
        print(f"処理完了: {len(slides)}スライド分の音声を生成しました。")
        for slide in slides:
            print(f"  - スライド {slide.slide_number}: -> {slide.audio_file_path}")
            
    except Exception as e:
        print(f"予期せぬエラーが発生しました: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
