#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import subprocess
import sys
import os

def install_package(package):
    """パッケージをインストール"""
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        print(f"✅ {package} のインストールが完了しました")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {package} のインストールに失敗しました: {e}")
        return False

def main():
    """メイン処理"""
    print("ChatGPT APIモジュールの依存関係をインストールします...")
    print("=" * 50)
    
    # 必要なパッケージのリスト
    required_packages = [
        "requests",
        "Pillow",  # 画像処理用
        "python-dotenv"  # 環境変数用
    ]
    
    success_count = 0
    total_count = len(required_packages)
    
    for package in required_packages:
        print(f"\n📦 {package} をインストール中...")
        if install_package(package):
            success_count += 1
    
    print("\n" + "=" * 50)
    print(f"インストール完了: {success_count}/{total_count}")
    
    if success_count == total_count:
        print("🎉 すべての依存関係のインストールが完了しました！")
        print("\n次のステップ:")
        print("1. 環境変数 OPENAI_API_KEY を設定してください")
        print("2. http://localhost/cgi-bin/chatgpt_chat.py にアクセスしてください")
    else:
        print("⚠️  一部のパッケージのインストールに失敗しました")
        print("手動でインストールしてください:")
        for package in required_packages:
            print(f"   pip install {package}")

if __name__ == '__main__':
    main()
