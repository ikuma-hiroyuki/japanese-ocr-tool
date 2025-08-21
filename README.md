# Japanese OCR Tool

Google Cloud Vision APIを使用した日本語PDF OCRツール（CLI・GUI対応）

## 概要

このツールは、Google Cloud Vision APIを使用してPDFファイルから日本語テキストを抽出します。縦書き・横書きの両方に対応し、結果をテキストファイルまたはMarkdown形式で出力できます。コマンドライン（CLI）とグラフィカルユーザーインターフェース（GUI）の両方に対応しています。

## 機能

- 📄 PDFファイルからの日本語テキスト抽出
- 📝 縦書き・横書き文書の両方に対応
- 🖥️ GUI・CLIの両方に対応
- 📊 Markdown・テキスト形式での出力
- 🎯 特定ページ範囲の処理
- 🧪 テストモード（最初の3ページのみ）
- ☁️ Google Cloud Vision APIの高精度OCR

## セットアップ

### 1. 依存関係のインストール

```bash
# 開発インストール（推奨）
pip install -e .

# または通常のインストール
pip install .
```

### 2. Google Cloud設定

1. Google Cloudプロジェクトを作成
2. Cloud Vision APIを有効化
3. Cloud Storageバケットを作成
4. サービスアカウントを作成し、以下の権限を付与：
   - Cloud Vision API User
   - Storage Object Admin（作成したバケットに対して）
5. サービスアカウントキー（JSON）をダウンロード

#### バケットへの権限付与（重要）

作成したバケットに対してサービスアカウントに権限を付与する必要があります：

```bash
# サービスアカウントのメールアドレスを確認（JSONファイル内の"client_email"）
# 例: your-service-account@your-project.iam.gserviceaccount.com

# バケットに対してStorage Object Adminロールを付与
gsutil iam ch serviceAccount:your-service-account@your-project.iam.gserviceaccount.com:objectAdmin gs://your-bucket-name
```

または、Google Cloud Consoleから：
1. Cloud Storageページでバケットを選択
2. 「権限」タブをクリック
3. 「プリンシパルを追加」をクリック
4. サービスアカウントのメールアドレスを入力
5. ロール「Storage オブジェクト管理者」を選択
6. 保存

### 3. 環境設定

`.env`ファイルを作成し、以下の内容を設定：

```bash
cp .env.example .env
```

`.env`ファイルを編集：
```
GOOGLE_APPLICATION_CREDENTIALS=/path/to/your/service-account-key.json
GCS_BUCKET_NAME=your-bucket-name
```

## 使用方法

### GUI モード（推奨）

```bash
python main.py --gui
```

または引数なしで実行した場合、ガイダンスが表示されます：

```bash
python main.py
```

GUIモードでは、直感的なインターフェースでPDFファイルを選択し、各種設定を行えます。

### CLI モード

#### 基本的な使用

```bash
python main.py documents/sample.pdf
```

#### オプション

- `-O`, `--orientation`: テキストの向き
  - `horizontal` または `h`: 横書き
  - `vertical` または `v`: 縦書き（デフォルト）

- `--output-format`: 出力形式
  - `txt`: テキストファイルのみ
  - `md`: Markdownファイルのみ（デフォルト）
  - `both`: 両方

- `--language`: OCR言語（デフォルト: ja）

- `--pages`: 処理するページ範囲
  - `1-5`: 1～5ページ
  - `1,3,5`: 1、3、5ページ
  - `all`: 全ページ（デフォルト）

- `--test-mode`: テストモード（最初の3ページのみ処理）

#### 使用例

```bash
# 縦書き文書をMarkdown形式で出力（短縮形）
python main.py tate.pdf -O v

# または長い形式で
python main.py tate.pdf --orientation vertical

# 特定のページ範囲を処理
python main.py large_document.pdf --pages 10-20

# テストモード（最初の3ページのみ）
python main.py document.pdf --test-mode

# 英語文書の処理
python main.py english.pdf --language en
```

## 出力

OCR結果は、元のPDFファイルと同じディレクトリに保存されます：
- `document.txt`: プレーンテキスト形式（ページ番号・区切り線なし）
- `document.md`: Markdown形式（ページ見出しなし）

## 注意事項

- PDFファイルは最大2000ページまで処理可能
- 大きなファイルの処理には時間がかかる場合があります
- Cloud Storageの使用料金が発生します

## トラブルシューティング

### 認証エラー
- サービスアカウントキーのパスが正しいか確認
- キーファイルの権限を確認

### バケットアクセスエラー（403 Forbidden）
エラーメッセージ例：
```
Permission 'storage.objects.create' denied on resource
```

解決方法：
1. バケット名が正しいか確認
2. サービスアカウントにバケットへのアクセス権限があるか確認
3. 上記「バケットへの権限付与」の手順を実行
4. サービスアカウントのメールアドレスが正しいか確認（JSONファイル内の"client_email"）

### OCRの精度が低い場合
- PDFの画質を確認
- `--orientation`オプションで正しい向きを指定
- 適切な言語コードを指定