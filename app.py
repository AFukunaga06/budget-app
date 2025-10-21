"""
家計簿アプリ - Flask バックエンド
サーバー側でデータを管理し、Web経由でアクセス可能にします
"""

from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import json
import os
from datetime import datetime

app = Flask(__name__)
CORS(app)

# データファイルのパス
DATA_FILE = 'data.json'

# ===============================
# データファイルの初期化
# ===============================
def init_data_file():
    """データファイルが存在しない場合は作成"""
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump([], f, ensure_ascii=False)

# ===============================
# データの読み込み
# ===============================
def load_expenses():
    """JSONファイルから支出データを読み込み"""
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return []
    except json.JSONDecodeError:
        return []

# ===============================
# データの保存
# ===============================
def save_expenses(expenses):
    """支出データをJSONファイルに保存"""
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(expenses, f, ensure_ascii=False, indent=2)

# ===============================
# ルート - メインページの表示
# ===============================
@app.route('/')
def index():
    """メインページを表示"""
    return render_template('index.html')

# ===============================
# API - 全支出データの取得
# ===============================
@app.route('/api/expenses', methods=['GET'])
def get_expenses():
    """全ての支出データを返す"""
    expenses = load_expenses()
    return jsonify(expenses)

# ===============================
# API - 新しい支出の追加
# ===============================
@app.route('/api/expenses', methods=['POST'])
def add_expense():
    """新しい支出を追加"""
    try:
        data = request.get_json()
        
        # 必須フィールドのチェック
        if not all(key in data for key in ['date', 'category', 'amount']):
            return jsonify({'error': '必須フィールドが不足しています'}), 400
        
        # 新しい支出データを作成
        new_expense = {
            'id': int(datetime.now().timestamp() * 1000),  # ミリ秒タイムスタンプ
            'date': data['date'],
            'category': data['category'],
            'amount': int(data['amount']),
            'store': data.get('store', ''),  # 購入先を追加
            'memo': data.get('memo', '')
        }
        
        # 既存のデータに追加
        expenses = load_expenses()
        expenses.append(new_expense)
        save_expenses(expenses)
        
        return jsonify(new_expense), 201
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ===============================
# API - 支出の更新
# ===============================
@app.route('/api/expenses/<int:expense_id>', methods=['PUT'])
def update_expense(expense_id):
    """指定されたIDの支出を更新"""
    try:
        data = request.get_json()
        
        # 必須フィールドのチェック
        if not all(key in data for key in ['date', 'category', 'amount']):
            return jsonify({'error': '必須フィールドが不足しています'}), 400
        
        expenses = load_expenses()
        
        # IDに一致する支出を探して更新
        updated_expense = None
        for i, expense in enumerate(expenses):
            if expense['id'] == expense_id:
                # 既存のIDを保持しつつデータを更新
                updated_expense = {
                    'id': expense_id,
                    'date': data['date'],
                    'category': data['category'],
                    'amount': int(data['amount']),
                    'store': data.get('store', ''),
                    'memo': data.get('memo', '')
                }
                expenses[i] = updated_expense
                break
        
        if not updated_expense:
            return jsonify({'error': '指定されたIDの支出が見つかりません'}), 404
        
        save_expenses(expenses)
        return jsonify(updated_expense), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ===============================
# API - 支出の削除
# ===============================
@app.route('/api/expenses/<int:expense_id>', methods=['DELETE'])
def delete_expense(expense_id):
    """指定されたIDの支出を削除"""
    try:
        expenses = load_expenses()
        
        # IDに一致する支出を削除
        original_length = len(expenses)
        expenses = [exp for exp in expenses if exp['id'] != expense_id]
        
        if len(expenses) == original_length:
            return jsonify({'error': '指定されたIDの支出が見つかりません'}), 404
        
        save_expenses(expenses)
        return jsonify({'message': '削除しました'}), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ===============================
# アプリケーションの起動
# ===============================
if __name__ == '__main__':
    # データファイルを初期化
    init_data_file()
    
    # Flaskアプリを起動（全てのホストからアクセス可能）
    app.run(host='0.0.0.0', port=5000, debug=True)
