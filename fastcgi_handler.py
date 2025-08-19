#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import json
from urllib.parse import parse_qs

def get_environment_vars():
    """環境変数を取得"""
    env_vars = {}
    for key, value in os.environ.items():
        if key.startswith('HTTP_') or key.startswith('SERVER_') or key.startswith('REQUEST_'):
            env_vars[key] = value
    return env_vars

def get_query_params():
    """クエリパラメータを取得"""
    query_string = os.environ.get('QUERY_STRING', '')
    return parse_qs(query_string)

def get_post_data():
    """POSTデータを取得"""
    content_length = int(os.environ.get('CONTENT_LENGTH', 0))
    if content_length > 0:
        return sys.stdin.read(content_length)
    return ''

def send_response(status_code, content_type, body):
    """レスポンスを送信"""
    print(f"Status: {status_code}")
    print(f"Content-Type: {content_type}")
    print("")
    print(body)

def main():
    """メイン処理"""
    try:
        # リクエストメソッドを取得
        request_method = os.environ.get('REQUEST_METHOD', 'GET')
        
        # リクエストURIを取得
        request_uri = os.environ.get('REQUEST_URI', '/')
        
        # 環境変数を取得
        env_vars = get_environment_vars()
        
        # クエリパラメータを取得
        query_params = get_query_params()
        
        # POSTデータを取得
        post_data = get_post_data()
        
        # レスポンスボディを作成
        response_data = {
            'message': 'Python FastCGI が正常に動作しています！',
            'request_method': request_method,
            'request_uri': request_uri,
            'query_params': query_params,
            'post_data': post_data,
            'environment_vars': env_vars,
            'timestamp': __import__('datetime').datetime.now().isoformat()
        }
        
        # JSONレスポンスを送信
        send_response(200, 'application/json; charset=utf-8', json.dumps(response_data, ensure_ascii=False, indent=2))
        
    except Exception as e:
        # エラーが発生した場合
        error_response = {
            'error': str(e),
            'type': type(e).__name__
        }
        send_response(500, 'application/json; charset=utf-8', json.dumps(error_response, ensure_ascii=False, indent=2))

if __name__ == '__main__':
    main()
