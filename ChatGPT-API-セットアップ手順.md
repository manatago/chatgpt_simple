# ChatGPT API モジュール セットアップ手順

## 概要
このドキュメントでは、ChatGPT APIとやりとりするためのPythonモジュールのセットアップ手順を説明します。

## 機能
- ✅ テキストメッセージの送信
- ✅ 画像付きメッセージの送信
- ✅ 会話履歴の管理（メモリ内）
- ✅ 複数モデルのサポート（GPT-4 Vision, GPT-4, GPT-3.5 Turbo）
- ✅ 新しい会話の開始
- ✅ 会話のエクスポート機能

## 前提条件
- Python 3.7以上
- OpenAI APIキー
- Apache Web Server（CGI有効）

## セットアップ手順

### 1. 依存関係のインストール
```bash
# 必要なパッケージをインストール
cd /Library/WebServer/Documents
python3 install_requirements.py

# または手動でインストール
pip3 install requests Pillow python-dotenv
```

### 2. OpenAI APIキーの設定
```bash
# 環境変数を設定
export OPENAI_API_KEY="your-api-key-here"

# 永続化する場合は ~/.zshrc または ~/.bashrc に追加
echo 'export OPENAI_API_KEY="your-api-key-here"' >> ~/.zshrc
source ~/.zshrc
```

### 3. ディレクトリの作成
```bash
# アップロードディレクトリを作成
mkdir -p /Library/WebServer/uploads

# 権限を設定
chmod 755 /Library/WebServer/uploads
```

### 4. 実行権限の設定
```bash
# Pythonスクリプトに実行権限を付与
chmod +x /Library/WebServer/CGI-Executables/chatgpt_api.py
chmod +x /Library/WebServer/CGI-Executables/chatgpt_chat.py
```

### 5. Apache設定の確認
CGIが有効になっていることを確認してください。

## 使用方法

### 1. Webインターフェース
ブラウザで以下のURLにアクセス：
```
http://localhost/cgi-bin/chatgpt_chat.py
```

### 2. 基本的な使い方
1. メッセージを入力
2. 必要に応じて画像をアップロード
3. モデルを選択
4. 「送信」ボタンをクリック

### 3. 画像付きメッセージ
- 画像ファイル（JPEG, PNG等）をアップロード
- 画像について質問するメッセージを入力
- GPT-4 Visionモデルを使用

## 設定オプション

### キャッシュ設定
```python
# キャッシュディレクトリを変更
chatgpt = ChatGPTAPI(api_key="your-key", cache_dir="custom_cache")

# 古いキャッシュを削除（7日以上古いもの）
chatgpt.clear_cache(older_than_days=7)
```

### モデル設定
```python
# 利用可能なモデル
models = [
    "gpt-4-vision-preview",  # 画像認識対応
    "gpt-4",                 # 高精度テキスト
    "gpt-3.5-turbo"         # 高速・低コスト
]
```

### パラメータ調整
```python
# チャット時のパラメータ
response = chatgpt.chat(
    messages=messages,
    model="gpt-4",
    max_tokens=1000,      # 最大トークン数
    temperature=0.7        # 創造性（0.0-2.0）
)
```

## トラブルシューティング

### よくある問題

#### 1. モジュールの読み込みエラー
```
ImportError: No module named 'requests'
```
**解決方法**: 依存関係をインストール
```bash
pip3 install requests
```

#### 2. APIキーエラー
```
ValueError: OpenAI APIキーが必要です
```
**解決方法**: 環境変数を設定
```bash
export OPENAI_API_KEY="your-api-key"
```

#### 3. 権限エラー
```
Permission denied: '/Library/WebServer/cache'
```
**解決方法**: ディレクトリの権限を確認
```bash
chmod 755 /Library/WebServer/cache
```

#### 4. 画像アップロードエラー
```
画像保存エラー: [Errno 13] Permission denied
```
**解決方法**: アップロードディレクトリの権限を確認
```bash
chmod 755 /Library/WebServer/uploads
```

### ログの確認
```bash
# Apacheエラーログ
tail -f /var/log/apache2/error_log

# カスタムログ（設定されている場合）
tail -f /var/log/apache2/cgi_error.log
```

## セキュリティ考慮事項

### 1. APIキーの保護
- 環境変数として設定
- ソースコードにハードコーディングしない
- 適切なアクセス制御を設定

### 2. ファイルアップロード
- 画像ファイルのみ許可
- ファイルサイズの制限
- 悪意のあるファイルのチェック

### 3. アクセス制御
```apache
# 特定のIPアドレスからのアクセスのみ許可
<Directory "/Library/WebServer/CGI-Executables">
    Require ip 127.0.0.1
    Require ip ::1
</Directory>
```

## パフォーマンス最適化

### 1. キャッシュの活用
- 同じ質問に対する回答はキャッシュから取得
- 24時間の有効期限
- 定期的な古いキャッシュの削除

### 2. 画像の最適化
- 画像サイズの制限
- 適切なフォーマットの使用
- 圧縮の検討

### 3. リクエストの最適化
- 適切なmax_tokensの設定
- モデルの選択（用途に応じて）

## 監視とメンテナンス

### 1. キャッシュの監視
```python
# キャッシュ情報の取得
cache_info = chatgpt.get_cache_info()
print(f"キャッシュファイル数: {cache_info['file_count']}")
print(f"総サイズ: {cache_info['total_size_mb']} MB")
```

### 2. 定期的なクリーンアップ
```bash
# cronで定期的に古いキャッシュを削除
0 2 * * * cd /Library/WebServer && python3 -c "from chatgpt_api import ChatGPTAPI; ChatGPTAPI().clear_cache(7)"
```

### 3. ログローテーション
```bash
# logrotateの設定例
/var/log/apache2/cgi_*.log {
    daily
    missingok
    rotate 52
    compress
    delaycompress
    notifempty
    create 644 root root
}
```

## 参考資料
- [OpenAI API Documentation](https://platform.openai.com/docs/api)
- [ChatGPT API Reference](https://platform.openai.com/docs/api-reference/chat)
- [Python Requests Library](https://requests.readthedocs.io/)
- [Apache CGI Configuration](https://httpd.apache.org/docs/current/howto/cgi.html)

## サポート
問題が発生した場合は、以下を確認してください：
1. ログファイルの内容
2. 環境変数の設定
3. ファイル権限
4. 依存関係のインストール状況
