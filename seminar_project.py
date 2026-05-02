import os
import yaml
from dotenv import load_dotenv

# .envファイルをロード（このファイルと同じディレクトリの .env を参照）
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

# コンテンツのベースディレクトリ
CONTENT_BASE_DIR = os.path.join(os.path.dirname(__file__), "content")
THREADS_CONTEXT_DIR = os.path.join(os.path.dirname(__file__), "threads_context")
EXTERNAL_CONTENT_BASE_DIR = os.getenv("EXTERNAL_CONTENT_BASE_DIR", "") # .envから読み込む

def load_content_from_file(filename: str, max_length: int = -1) -> str:
    """
    指定されたファイルからコンテンツを読み込み、指定された長さに制限する関数。
    まずCONTENT_BASE_DIRを検索し、見つからなければTHREADS_CONTEXT_DIRを検索します。
    """
    possible_paths = [
        os.path.join(CONTENT_BASE_DIR, filename),
        os.path.join(THREADS_CONTEXT_DIR, filename),
        os.path.join(EXTERNAL_CONTENT_BASE_DIR, filename)
    ]

    for file_path in possible_paths:
        if os.path.exists(file_path):
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    if max_length > 0:
                        return content[:max_length]
                    return content
            except Exception as e:
                return f"エラー: ファイル '{file_path}' の読み込み中にエラーが発生しました: {e}"
    
    return f"エラー: ファイル '{filename}' がCONTENT_BASE_DIR ({CONTENT_BASE_DIR}), THREADS_CONTEXT_DIR ({THREADS_CONTEXT_DIR}) および EXTERNAL_CONTENT_BASE_DIR ({EXTERNAL_CONTENT_BASE_DIR}) のどちらにも見つかりません。"

def load_seminar_config(config_file_path: str = "seminar_config.yaml"):
    """
    セミナー構成ファイルを読み込む関数。
    """
    try:
        with open(config_file_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    except FileNotFoundError:
        return f"エラー: 設定ファイル '{config_file_path}' が見つかりません。"
    except Exception as e:
        return f"エラーが発生しました: {e}"

def generate_slide_content(seminar_data: dict) -> str:
    """
    セミナーデータからプレゼンテーションスライドのテキストコンテンツを生成する関数。
    """
    slide_output = []
    slide_output.append(f"# {seminar_data.get('seminar_title', 'セミナータイトル')}")
    slide_output.append(f"## 対象聴衆: {seminar_data.get('target_audience', '未設定')}")
    slide_output.append(f"## 開催時間: {seminar_data.get('duration_minutes', '未設定')}分")
    slide_output.append("\n---\n")

    for i, section in enumerate(seminar_data.get('structure', [])):
        slide_output.append(f"# スライド {i+1}: {section.get('section_title', 'セクションタイトル')}")
        slide_output.append(f"\n## 概要（約 {section.get('duration_minutes', '-')}分）")
        slide_output.append("\n### 主要なコンテキストポイント:")
        for cp in section.get('context_points', []):
            slide_output.append(f"- {cp}")
        
        if section.get('related_content_files'):
            slide_output.append("\n### 関連コンテンツからの抜粋:")
            for content_file in section.get('related_content_files', []):
                content = load_content_from_file(content_file, max_length=200) # 抜粋を200文字に制限
                cleaned_content = content.replace("\n", " ")
                slide_output.append(f"> {cleaned_content}")
        slide_output.append("\n---\n")

    # CPAとCall to Action
    slide_output.append("# まとめと次のステップ")
    slide_output.append(f"\n## 主なCPA目標: {seminar_data.get('cpa_goals', {}).get('primary', '未設定')}")
    if seminar_data.get('call_to_action'):
        slide_output.append("\n### Call to Action:")
        for cta in seminar_data['call_to_action']:
            slide_output.append(f"- {cta.get('text', '未設定')}: {cta.get('url', '未設定')}")
    slide_output.append("\n---\n")

    return "\n".join(slide_output)


if __name__ == "__main__":
    # コンテンツフォルダの作成を試みる（存在しない場合）
    if not os.path.exists(CONTENT_BASE_DIR):
        os.makedirs(CONTENT_BASE_DIR)
        print(f"コンテンツディレクトリ '{CONTENT_BASE_DIR}' を作成しました。")

    # Threadsコンテキストフォルダの作成を試みる（存在しない場合）
    if not os.path.exists(THREADS_CONTEXT_DIR):
        os.makedirs(THREADS_CONTEXT_DIR)
        print(f"Threadsコンテキストディレクトリ '{THREADS_CONTEXT_DIR}' を作成しました。")

    # サンプルコンテンツファイルの作成 (存在しない場合) - contentフォルダ内
    sample_content_files = [
        ("intro_overview.txt", "これはイントロダクションの概要です。AIがビジネスに与える影響について説明します。データに基づいた意思決定が重要です。"),
        ("customer_understanding.txt", "顧客理解に関するコンテンツです。顧客データの収集、セグメンテーション、行動分析の重要性を強調します。ペルソナ作成やカスタマージャーニーマップの活用法も紹介します。"),
        ("personalization_case_study.txt", "パーソナライゼーションの成功事例を紹介します。A社のレコメンデーションシステム導入による売上向上、B社のメールマガジン最適化によるエンゲージメント改善など。"),
        ("cpa_optimization.txt", "CPA最適化の戦略と手法を解説します。リードスコアリングモデルの構築、入札戦略の自動化、広告クリエイティブのA/Bテストなど、具体的なアプローチを説明します。"),
        ("ad_automation_guide.txt", "広告自動化ガイドです。Google AdsやFacebook Adsの自動化ルール設定、予算配分の最適化、レポート自動生成について詳述します。API連携による高度な自動化も視野に入れます。"),
        ("q_and_a_tips.txt", "質疑応答のヒントと効果的なファシリテーション方法。よくある質問とその回答例、時間管理のコツ、参加者からの質問を引き出すテクニックを共有します。")
    ]

    for filename, content_text in sample_content_files:
        file_path = os.path.join(CONTENT_BASE_DIR, filename)
        if not os.path.exists(file_path):
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content_text)
    
    # サンプルコンテンツファイルの作成 (存在しない場合) - threads_contextフォルダ内
    sample_threads_files = [
        ("threads_strategy.txt", "Threads運用の基本的な戦略:\n- 短く魅力的な投稿\n- 視覚的なコンテンツの活用\n- コミュニティとのインタラクション\n- トレンドハッシュタグの利用\n- 定期的な投稿"),
        ("threads_buzz_factors.txt", "Threadsでバズる要素:\n- 短文でインパクトのあるメッセージ\n- リアルタイム性（旬な話題への迅速な反応）\n- ユーザー参加型コンテンツ（質問、投票など）\n- 著名人やインフルエンサーとのコラボレーション\n- ユーモアや共感を呼ぶコンテンツ\n- 独自性のある視点や情報\n- 高品質な画像や動画の活用\n- 投稿の継続性と一貫性\n- コミュニティ内での積極的な交流")
    ]

    for filename, content_text in sample_threads_files:
        file_path = os.path.join(THREADS_CONTEXT_DIR, filename)
        if not os.path.exists(file_path):
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content_text)

    print("--- セミナー構成の読み込み ---")
    seminar_data = load_seminar_config()

    if isinstance(seminar_data, dict):
        print("\n--- プレゼンテーションスライドコンテンツの生成 ---")
        slide_content = generate_slide_content(seminar_data)
        print(slide_content)
    else:
        print(seminar_data)
