import os
import time
from pathlib import Path

# pygameのサポートプロンプトを隠すためインポート前に環境変数を設定
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "hide"
import pygame

def run_auto_presentation(pptx_path: str, audio_dir: str) -> None:
    """
    PowerPointプレゼンテーションを自動再生する。
    各スライド表示時に対応する音声ファイル(mp3)を再生し、再生完了後に次のスライドへ進む。
    
    Args:
        pptx_path: 再生するPowerPointファイルのパス
        audio_dir: 音声ファイルが配置されているディレクトリのパス
    """
    pptx_path_obj = Path(pptx_path).resolve()
    audio_dir_obj = Path(audio_dir).resolve()

    if not pptx_path_obj.exists():
        raise FileNotFoundError(f"プレゼンファイルが見つかりません: {pptx_path_obj}")
    if not audio_dir_obj.exists():
        raise FileNotFoundError(f"音声ディレクトリが見つかりません: {audio_dir_obj}")

    try:
        import win32com.client
    except ImportError:
        raise ImportError("win32comライブラリがインストールされていません。'pip install pywin32' を実行してください。")

    # 音声再生用ライブラリ(pygame)を初期化
    pygame.mixer.init()

    # PowerPoint アプリケーションへのディスパッチを取得し起動
    powerpoint = win32com.client.Dispatch("PowerPoint.Application")
    powerpoint.Visible = True

    try:
        # プレゼンテーションを開く
        # ※絶対パスによる指定が必須
        presentation = powerpoint.Presentations.Open(str(pptx_path_obj))
        
        # 発表者ツールを無効にし、視聴者側の全画面スライドショーのみを表示する設定
        presentation.SlideShowSettings.ShowPresenterView = False
        
        # スライドショーを開始
        slide_show = presentation.SlideShowSettings.Run()
        
        total_slides = presentation.Slides.Count
        print(f"全 {total_slides} スライドのプレゼンテーション再生を開始します。")

        # 最初のスライドが完全に表示されるまで少し待機
        time.sleep(1)

        for slide_index in range(1, total_slides + 1):
            audio_path = audio_dir_obj / f"{slide_index}.mp3"
            
            # 再生する音声があれば再生し完了まで待つ、なければ少し待機して次へ
            if audio_path.exists():
                print(f"スライド {slide_index}: 音声 {audio_path.name} を再生中...")
                pygame.mixer.music.load(str(audio_path))
                pygame.mixer.music.play()
                
                # MP3が再生中であれば待機し続ける
                while pygame.mixer.music.get_busy():
                    time.sleep(0.1)
            else:
                print(f"スライド {slide_index}: 対応する音声ファイルが見つかりません。デフォルトの待機時間(3秒)で進行します。")
                time.sleep(3.0)

            # 次のスライドへ進む（最後のスライドでなければ）
            if slide_index < total_slides:
                slide_show.View.Next()
                time.sleep(0.5) # スライド切り替えなどのアニメーション待機
                
        print("プレゼンテーションが完了しました。")
        
        # 終了前に少し待機してスライドショーを閉じる
        time.sleep(1)
        slide_show.View.Exit()
        
    finally:
        # PowerPointアプリケーション自体のプロセスを落とすかどうか
        # presentation.Close()
        # powerpoint.Quit()
        pygame.mixer.quit()

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="PowerPoint 自動再生スクリプト")
    parser.add_argument("--pptx", default="docs/presentation.pptx", help="PPTXファイルのパス")
    parser.add_argument("--audio-dir", default="output/audio", help="音声ファイルディレクトリのパス")
    
    args = parser.parse_args()
    
    try:
        run_auto_presentation(args.pptx, args.audio_dir)
    except Exception as e:
        print(f"エラーが発生しました: {e}")
