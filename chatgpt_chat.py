#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import json
import cgi
import cgitb
from urllib.parse import parse_qs

# CGIエラー表示を有効化
cgitb.enable()

# カスタムモジュールのパスを追加
sys.path.insert(0, '/Library/WebServer/CGI-Executables')

try:
    from chatgpt_api import ChatGPTAPI
except ImportError as e:
    print("Content-Type: text/html; charset=utf-8")
    print("")
    print(f"<h1>エラー: モジュールの読み込みに失敗しました</h1>")
    print(f"<p>{e}</p>")
    sys.exit(1)

def get_form_data():
    """フォームデータを取得"""
    form = cgi.FieldStorage()
    
    # アクション
    action = form.getvalue('action', '')
    
    # テキストメッセージ
    text_message = form.getvalue('message', '')
    
    # 画像ファイル
    image_file = form.getfile('image') if 'image' in form else None
    
    # モデル選択
    model = form.getvalue('model', 'gpt-4-vision-preview')
    
    # 会話履歴の表示フラグ
    show_history = form.getvalue('show_history', 'false') == 'true'
    
    return {
        'action': action,
        'text_message': text_message,
        'image_file': image_file,
        'model': model,
        'show_history': show_history
    }

def save_uploaded_image(image_file, upload_dir="uploads"):
    """アップロードされた画像を保存"""
    if not os.path.exists(upload_dir):
        os.makedirs(upload_dir)
    
    # ファイル名を安全にする
    filename = os.path.basename(image_file.filename or 'uploaded_image.jpg')
    safe_filename = "".join(c for c in filename if c.isalnum() or c in '._-')
    
    file_path = os.path.join(upload_dir, safe_filename)
    
    try:
        with open(file_path, 'wb') as f:
            f.write(image_file.file.read())
        return file_path
    except Exception as e:
        raise Exception(f"画像保存エラー: {e}")

def format_response(response_data):
    """APIレスポンスを整形"""
    try:
        if 'choices' in response_data and len(response_data['choices']) > 0:
            content = response_data['choices'][0]['message']['content']
            usage = response_data.get('usage', {})
            
            return {
                'content': content,
                'model': response_data.get('model', 'unknown'),
                'usage': {
                    'prompt_tokens': usage.get('prompt_tokens', 0),
                    'completion_tokens': usage.get('completion_tokens', 0),
                    'total_tokens': usage.get('total_tokens', 0)
                }
            }
        else:
            return {'error': 'APIレスポンスの形式が不正です'}
    except Exception as e:
        return {'error': f'レスポンス処理エラー: {e}'}

def main():
    """メイン処理"""
    print("Content-Type: text/html; charset=utf-8")
    print("")
    
    try:
        # 環境変数からAPIキーを取得
        api_key = os.environ.get('OPENAI_API_KEY')
        if not api_key:
            print("""
            <h1>設定エラー</h1>
            <p>OpenAI APIキーが設定されていません。</p>
            <p>環境変数 <code>OPENAI_API_KEY</code> を設定してください。</p>
            """)
            return
        
        # ChatGPT APIクライアントを初期化
        chatgpt = ChatGPTAPI(api_key=api_key)
        
        # フォームデータを取得
        form_data = get_form_data()
        
        # 新しい会話を開始する場合
        if form_data['action'] == 'new_conversation':
            chatgpt.start_new_conversation()
            form_data['text_message'] = ''  # メッセージをクリア
        
        # HTMLヘッダー
        html = """
        <!DOCTYPE html>
        <html lang="ja">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>ChatGPT API チャット</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; background-color: #f5f5f5; }}
                .container {{ max-width: 800px; margin: 0 auto; background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
                h1 {{ color: #333; border-bottom: 2px solid #007acc; padding-bottom: 10px; }}
                .form-group {{ margin-bottom: 15px; }}
                label {{ display: block; margin-bottom: 5px; font-weight: bold; }}
                input[type="text"], textarea, select {{ width: 100%; padding: 8px; border: 1px solid #ddd; border-radius: 4px; box-sizing: border-box; }}
                textarea {{ height: 100px; resize: vertical; }}
                button {{ background-color: #007acc; color: white; padding: 10px 20px; border: none; border-radius: 4px; cursor: pointer; }}
                button:hover {{ background-color: #005a9e; }}
                .response {{ background: #e7f3ff; padding: 15px; border-radius: 5px; margin: 15px 0; }}
                .error {{ background: #ffe7e7; color: #d32f2f; padding: 15px; border-radius: 5px; margin: 15px 0; }}
                .cache-info {{ background: #f8f9fa; padding: 10px; border-radius: 3px; margin: 10px 0; font-family: monospace; }}
                .history-item {{ background: #f8f9fa; padding: 10px; margin: 5px 0; border-radius: 3px; border-left: 3px solid #007acc; }}
            </style>
        </head>
        <body>
            <div class="container">
                <h1>🤖 ChatGPT API チャット</h1>
        """
        
        # フォーム
        html += """
                <form method="post" enctype="multipart/form-data">
                    <div class="form-group">
                        <label for="message">メッセージ:</label>
                        <textarea name="message" id="message" placeholder="ChatGPTに送信するメッセージを入力してください...">""" + (form_data['text_message'] or '') + """</textarea>
                    </div>
                    
                    <div class="form-group">
                        <label for="image">画像（オプション）:</label>
                        <input type="file" name="image" id="image" accept="image/*">
                    </div>
                    
                    <div class="form-group">
                        <label for="model">モデル:</label>
                        <select name="model" id="model">
                            <option value="gpt-4-vision-preview" """ + ('selected' if form_data['model'] == 'gpt-4-vision-preview' else '') + """>GPT-4 Vision</option>
                            <option value="gpt-4" """ + ('selected' if form_data['model'] == 'gpt-4' else '') + """>GPT-4</option>
                            <option value="gpt-3.5-turbo" """ + ('selected' if form_data['model'] == 'gpt-3.5-turbo' else '') + """>GPT-3.5 Turbo</option>
                        </select>
                    </div>
                    
                    <div class="form-group">
                        <label>
                            <input type="checkbox" name="show_history" value="true" """ + ('checked' if form_data['show_history'] else '') + """>
                            会話履歴を表示
                        </label>
                    </div>
                    
                    <button type="submit">送信</button>
                </form>
                
                <form method="post" style="margin-top: 20px;">
                    <input type="hidden" name="action" value="new_conversation">
                    <button type="submit" style="background-color: #28a745;">新しい会話を開始</button>
                </form>
        """
        
        # メッセージが送信された場合の処理
        if form_data['text_message']:
            try:
                messages = []
                
                # 画像がある場合は画像付きメッセージを作成
                if form_data['image_file']:
                    image_path = save_uploaded_image(form_data['image_file'])
                    messages.append(chatgpt.create_message_with_image(
                        form_data['text_message'], 
                        image_path
                    ))
                else:
                    # テキストのみのメッセージ
                    messages.append(chatgpt.create_text_message(form_data['text_message']))
                
                # ChatGPT APIにリクエスト
                response = chatgpt.chat(
                    message=form_data['text_message'],
                    image_path=image_path if form_data['image_file'] else None,
                    model=form_data['model']
                )
                formatted_response = format_response(response)
                
                if 'error' in formatted_response:
                    html += f'<div class="error"><h3>エラー</h3><p>{formatted_response["error"]}</p></div>'
                else:
                    html += f"""
                    <div class="response">
                        <h3>ChatGPTの回答:</h3>
                        <p>{formatted_response['content']}</p>
                        <div class="cache-info">
                            <strong>モデル:</strong> {formatted_response['model']}<br>
                            <strong>使用トークン:</strong> {formatted_response['usage']['total_tokens']} (入力: {formatted_response['usage']['prompt_tokens']}, 出力: {formatted_response['usage']['completion_tokens']})
                        </div>
                    </div>
                    """
                
            except Exception as e:
                html += f'<div class="error"><h3>エラー</h3><p>{str(e)}</p></div>'
        
        # 会話情報の表示
        try:
            conv_summary = chatgpt.get_conversation_summary()
            html += f"""
            <div class="cache-info">
                <h3>会話情報:</h3>
                <p>会話ID: {conv_summary['conversation_id']}</p>
                <p>総メッセージ数: {conv_summary['total_messages']}</p>
                <p>ユーザーメッセージ: {conv_summary['user_messages']}</p>
                <p>アシスタントメッセージ: {conv_summary['assistant_messages']}</p>
                <p>画像使用: {'はい' if conv_summary['has_images'] else 'いいえ'}</p>
            </div>
            """
        except Exception as e:
            html += f'<div class="error"><p>会話情報の取得に失敗: {e}</p></div>'
        
        # 会話履歴の表示
        if form_data['show_history']:
            try:
                history = chatgpt.get_conversation_history()
                if history:
                    html += '<h3>会話履歴:</h3>'
                    for i, msg in enumerate(history):
                        role = "ユーザー" if msg['role'] == 'user' else "アシスタント"
                        content = msg['content']
                        
                        if isinstance(content, list):
                            # 画像付きメッセージの場合
                            text_content = ""
                            for item in content:
                                if item['type'] == 'text':
                                    text_content = item['text']
                                    break
                            content = text_content + " [画像付き]"
                        
                        # 長いメッセージは省略
                        display_content = content[:150] + "..." if len(content) > 150 else content
                        html += f'<div class="history-item"><strong>{role}:</strong> {display_content}</div>'
                else:
                    html += '<p>会話履歴はありません。</p>'
            except Exception as e:
                html += f'<div class="error"><p>会話履歴の取得に失敗: {e}</p></div>'
        
        # HTMLフッター
        html += """
            </div>
        </body>
        </html>
        """
        
        print(html)
        
    except Exception as e:
        print(f"""
        <h1>システムエラー</h1>
        <p>予期しないエラーが発生しました: {str(e)}</p>
        <p>ログを確認してください。</p>
        """)

if __name__ == '__main__':
    main()
