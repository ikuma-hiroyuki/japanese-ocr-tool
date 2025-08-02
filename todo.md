# Japanese OCR Tool - 実装TODO

## 進捗状況

### ✅ 完了
- [x] Create todo.md file for progress tracking
- [x] Add dependencies to pyproject.toml
- [x] Create .env.example file with configuration template
- [x] Implement gcs_handler.py for Cloud Storage operations
- [x] Implement ocr_processor.py for Vision API OCR processing
- [x] Implement main.py with CLI argument parsing
- [x] Update output location to same directory as PDF

### 📋 未着手
- [ ] Test the application with sample PDFs
- [ ] Update README.md with usage instructions

## 実装詳細

### 1. 依存関係の追加
- google-cloud-vision
- google-cloud-storage
- python-dotenv

### 2. 環境設定
- GOOGLE_APPLICATION_CREDENTIALS: サービスアカウントキーのパス
- GCS_BUCKET_NAME: Cloud Storageバケット名

### 3. CLI仕様
```bash
python main.py <pdf_path> [options]
  --orientation: vertical/horizontal (default: horizontal)
  --output-format: txt/md/both (default: both)
  --language: ja/en (default: ja)
  --pages: page range (e.g., "1-5", "1,3,5", "all")
  --test-mode: process only first 3 pages
```

### 4. ファイル構造
```
├── main.py          # CLIエントリーポイント
├── ocr_processor.py # OCR処理ロジック
├── gcs_handler.py   # Cloud Storage操作
├── .env            # 環境変数
├── .env.example    # 環境変数テンプレート
└── output/         # 出力ディレクトリ
```