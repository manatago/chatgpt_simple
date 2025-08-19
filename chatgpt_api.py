#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import json
import requests
import base64
import hashlib
import time
from datetime import datetime
from typing import Dict, List, Optional, Union
import logging

class ChatGPTAPI:
    """ChatGPT APIとのやりとりを行うクラス"""
    
    def __init__(self, api_key: str = None, conversation_id: str = None):
        """
        ChatGPT APIクライアントを初期化
        
        Args:
            api_key: OpenAI APIキー（環境変数OPENAI_API_KEYからも取得可能）
            conversation_id: 会話ID（指定しない場合は自動生成）
        """
        self.api_key = api_key or os.environ.get('OPENAI_API_KEY')
        if not self.api_key:
            raise ValueError("OpenAI APIキーが必要です。環境変数OPENAI_API_KEYを設定するか、api_keyパラメータを指定してください。")
        
        self.base_url = "https://api.openai.com/v1/chat/completions"
        self.conversation_id = conversation_id or f"conv_{int(time.time())}"
        
        # 会話履歴を保持（メモリ内）
        self.conversation_history = []
        
        # ログ設定
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
    
    def add_message_to_history(self, message: Dict):
        """会話履歴にメッセージを追加"""
        self.conversation_history.append(message)
        self.logger.info(f"会話履歴にメッセージを追加: {message.get('role', 'unknown')}")
    
    def get_conversation_history(self) -> List[Dict]:
        """現在の会話履歴を取得"""
        return self.conversation_history.copy()
    
    def clear_conversation_history(self):
        """会話履歴をクリア"""
        self.conversation_history.clear()
        self.logger.info("会話履歴をクリアしました")
    
    def start_new_conversation(self):
        """新しい会話を開始"""
        self.conversation_history.clear()
        self.conversation_id = f"conv_{int(time.time())}"
        self.logger.info(f"新しい会話を開始: {self.conversation_id}")
    
    def encode_image(self, image_path: str) -> str:
        """画像ファイルをbase64エンコード"""
        try:
            with open(image_path, "rb") as image_file:
                return base64.b64encode(image_file.read()).decode('utf-8')
        except Exception as e:
            self.logger.error(f"画像エンコードエラー: {e}")
            raise
    
    def create_message_with_image(self, text: str, image_path: str, role: str = "user") -> Dict:
        """画像付きメッセージを作成"""
        try:
            base64_image = self.encode_image(image_path)
            return {
                "role": role,
                "content": [
                    {
                        "type": "text",
                        "text": text
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{base64_image}"
                        }
                    }
                ]
            }
        except Exception as e:
            self.logger.error(f"画像付きメッセージ作成エラー: {e}")
            raise
    
    def create_text_message(self, text: str, role: str = "user") -> Dict:
        """テキストメッセージを作成"""
        return {
            "role": role,
            "content": text
        }
    
    def chat(self, message: str, image_path: str = None, model: str = "gpt-4-vision-preview", 
             max_tokens: int = 1000, temperature: float = 0.7, use_history: bool = True) -> Dict:
        """
        ChatGPT APIとチャット
        
        Args:
            message: ユーザーのメッセージ
            image_path: 画像ファイルのパス（オプション）
            model: 使用するモデル
            max_tokens: 最大トークン数
            temperature: 創造性（0.0-2.0）
            use_history: 会話履歴を使用するかどうか
        
        Returns:
            APIレスポンス
        """
        # メッセージを作成
        if image_path:
            user_message = self.create_message_with_image(message, image_path, "user")
        else:
            user_message = self.create_text_message(message, "user")
        
        # 会話履歴にユーザーメッセージを追加
        self.add_message_to_history(user_message)
        
        # APIリクエスト用のメッセージリストを作成
        if use_history and self.conversation_history:
            # 会話履歴を含む（ただし、画像付きメッセージは最新のもののみ）
            api_messages = []
            for hist_msg in self.conversation_history[:-1]:  # 最新以外の履歴
                if isinstance(hist_msg['content'], str):
                    # テキストメッセージはそのまま使用
                    api_messages.append(hist_msg)
                else:
                    # 画像付きメッセージはテキストのみに変換
                    text_content = ""
                    for content_item in hist_msg['content']:
                        if content_item['type'] == 'text':
                            text_content = content_item['text']
                            break
                    if text_content:
                        api_messages.append({
                            'role': hist_msg['role'],
                            'content': text_content
                        })
            
            # 最新のメッセージを追加
            api_messages.append(user_message)
        else:
            # 会話履歴を使用しない場合は現在のメッセージのみ
            api_messages = [user_message]
        
        # APIリクエスト
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": model,
            "messages": api_messages,
            "max_tokens": max_tokens,
            "temperature": temperature
        }
        
        try:
            self.logger.info(f"ChatGPT APIにリクエスト送信: {model}")
            response = requests.post(self.base_url, headers=headers, json=data, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            
            # レスポンスを会話履歴に追加
            if 'choices' in result and len(result['choices']) > 0:
                assistant_message = {
                    'role': 'assistant',
                    'content': result['choices'][0]['message']['content']
                }
                self.add_message_to_history(assistant_message)
            
            return result
            
        except requests.exceptions.RequestException as e:
            self.logger.error(f"APIリクエストエラー: {e}")
            raise
        except Exception as e:
            self.logger.error(f"予期しないエラー: {e}")
            raise
    
    def get_conversation_summary(self) -> Dict:
        """会話の概要を取得"""
        user_messages = [msg for msg in self.conversation_history if msg['role'] == 'user']
        assistant_messages = [msg for msg in self.conversation_history if msg['role'] == 'assistant']
        
        return {
            'conversation_id': self.conversation_id,
            'total_messages': len(self.conversation_history),
            'user_messages': len(user_messages),
            'assistant_messages': len(assistant_messages),
            'has_images': any(isinstance(msg.get('content'), list) for msg in user_messages)
        }
    
    def export_conversation(self) -> Dict:
        """会話履歴をエクスポート"""
        return {
            'conversation_id': self.conversation_id,
            'timestamp': datetime.now().isoformat(),
            'messages': self.conversation_history.copy()
        }
