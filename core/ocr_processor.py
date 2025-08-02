"""
OCR processor using Google Cloud Vision API.
"""
import json
import time
import uuid
from pathlib import Path
from typing import List, Optional, Tuple, Dict, Callable
from google.cloud import vision
from google.cloud import storage
from .gcs_handler import GCSHandler


class OCRProcessor:
    """Process PDFs using Google Cloud Vision API."""
    
    def __init__(self, gcs_bucket: str):
        """
        Initialize OCR processor.
        
        Args:
            gcs_bucket: Name of the GCS bucket to use
        """
        self.vision_client = vision.ImageAnnotatorClient()
        self.gcs_handler = GCSHandler(gcs_bucket)
        
    def process_pdf(
        self,
        pdf_path: str,
        output_format: str = "both",
        language: str = "ja",
        orientation: str = "horizontal",
        pages: Optional[str] = None,
        test_mode: bool = False,
        progress_callback: Optional[Callable[[str], None]] = None
    ) -> Dict[str, str]:
        """
        Process PDF file with OCR.
        
        Args:
            pdf_path: Path to input PDF file
            output_format: Output format (txt/md/both)
            language: OCR language code
            orientation: Text orientation (horizontal/vertical)
            pages: Page range to process (e.g., "1-5", "1,3,5", None for all)
            test_mode: If True, process only first 3 pages
            progress_callback: Callback function for progress updates
            
        Returns:
            Dictionary with output file paths
        """
        def log(message: str):
            """Log message to callback or print."""
            if progress_callback:
                progress_callback(message)
            else:
                print(message)
        
        # Upload PDF to GCS
        log(f"PDFをCloud Storageにアップロード中...")
        gcs_uri = self.gcs_handler.upload_pdf(pdf_path)
        
        try:
            # Prepare output configuration
            gcs_destination_uri = f"gs://{self.gcs_handler.bucket_name}/ocr-results/{uuid.uuid4()}/"
            
            # Configure OCR request
            gcs_source = vision.GcsSource(uri=gcs_uri)
            input_config = vision.InputConfig(
                gcs_source=gcs_source,
                mime_type='application/pdf'
            )
            
            # Configure output
            gcs_destination = vision.GcsDestination(uri=gcs_destination_uri)
            output_config = vision.OutputConfig(
                gcs_destination=gcs_destination,
                batch_size=1  # 1 page per output file
            )
            
            # Configure features
            feature = vision.Feature(
                type_=vision.Feature.Type.DOCUMENT_TEXT_DETECTION
            )
            
            # Configure language hints
            language_hints = [language]
            if language == "ja":
                # Add Chinese as hint for kanji recognition
                language_hints.extend(["zh-Hant", "zh-Hans"])
            
            # Create async annotation request
            async_request = vision.AsyncAnnotateFileRequest(
                input_config=input_config,
                features=[feature],
                output_config=output_config,
                image_context=vision.ImageContext(
                    language_hints=language_hints
                )
            )
            
            # Process OCR using async batch annotate
            log(f"OCR処理を実行中 (言語: {language}, 方向: {orientation})...")
            operation = self.vision_client.async_batch_annotate_files(
                requests=[async_request]
            )
            
            # Wait for the operation to complete
            log("OCR操作の完了を待機中...")
            result = operation.result(timeout=420)
            
            # Download and process results
            log("OCR結果をダウンロード中...")
            extracted_text = self._download_and_process_results(
                gcs_destination_uri, orientation, pages, test_mode, progress_callback
            )
            
            # Save outputs
            log("出力ファイルを保存中...")
            output_files = self._save_outputs(
                pdf_path, extracted_text, output_format, progress_callback
            )
            
            # Clean up OCR results from GCS
            log("OCR結果ファイルを削除中...")
            self._cleanup_ocr_results(gcs_destination_uri, progress_callback)
            
            return output_files
            
        finally:
            # Clean up uploaded PDF from GCS
            log("アップロードしたPDFファイルを削除中...")
            self.gcs_handler.delete_pdf(gcs_uri, progress_callback)
    
    def _parse_pages(self, pages: Optional[str], test_mode: bool) -> Optional[List[int]]:
        """
        Parse page specification string with validation.
        
        Args:
            pages: Page spec (e.g., "1-5", "1,3,5", None for all)
            test_mode: If True, return [1, 2, 3]
            
        Returns:
            List of page numbers (1-indexed) or None for all pages
            
        Raises:
            ValueError: If page specification is invalid
        """
        if test_mode:
            return [1, 2, 3]
            
        if not pages or pages.lower() == "all":
            return None
            
        page_list = []
        
        try:
            # Handle comma-separated list
            if "," in pages:
                for p in pages.split(","):
                    page_num = int(p.strip())
                    if page_num <= 0:
                        raise ValueError(f"ページ番号は1以上の整数を指定してください: {page_num}")
                    if page_num > 2000:
                        raise ValueError(f"ページ番号は2000以下を指定してください: {page_num}")
                    page_list.append(page_num)
            # Handle range
            elif "-" in pages:
                parts = pages.split("-")
                if len(parts) != 2:
                    raise ValueError("ページ範囲の形式が正しくありません。例: 1-5")
                    
                start, end = int(parts[0].strip()), int(parts[1].strip())
                
                if start <= 0 or end <= 0:
                    raise ValueError("ページ番号は1以上の整数を指定してください")
                if start > end:
                    raise ValueError(f"開始ページ({start})は終了ページ({end})以下にしてください")
                if end > 2000:
                    raise ValueError("最大2000ページまで処理可能です")
                    
                page_list.extend(range(start, end + 1))
            # Single page
            else:
                page_num = int(pages.strip())
                if page_num <= 0:
                    raise ValueError(f"ページ番号は1以上の整数を指定してください: {page_num}")
                if page_num > 2000:
                    raise ValueError(f"ページ番号は2000以下を指定してください: {page_num}")
                page_list.append(page_num)
                
        except ValueError as e:
            if "invalid literal" in str(e):
                raise ValueError(f"ページ番号は整数で指定してください: {pages}")
            raise
            
        return page_list
    

    
    def _process_vertical_text(self, text: str) -> str:
        """
        Process vertical Japanese text.
        
        Args:
            text: Raw text from OCR
            
        Returns:
            Processed text
        """
        # Vertical text often needs special handling
        # This is a placeholder for vertical text processing
        # You might need to adjust line breaks, character spacing, etc.
        return text

    def _download_and_process_results(
        self,
        gcs_destination_uri: str,
        orientation: str,
        pages: Optional[str] = None,
        test_mode: bool = False,
        progress_callback: Optional[Callable[[str], None]] = None
    ) -> List[Tuple[int, str]]:
        """
        Download and process OCR results from GCS.
        
        Args:
            gcs_destination_uri: GCS URI where results are stored
        orientation: Text orientation (horizontal/vertical)
        pages: Page specification
        test_mode: If True, process only first 3 pages
        progress_callback: Callback function for progress updates
            
        Returns:
            List of (page_number, text) tuples
        """
        def log(message: str):
            """Log message to callback or print."""
            if progress_callback:
                progress_callback(message)
            else:
                print(message)
        
        storage_client = storage.Client()
        
        # Parse GCS URI
        if gcs_destination_uri.startswith("gs://"):
            parts = gcs_destination_uri[5:].split("/", 1)
            bucket_name = parts[0]
            prefix = parts[1] if len(parts) > 1 else ""
        else:
            raise ValueError(f"Invalid GCS URI: {gcs_destination_uri}")
            
        bucket = storage_client.bucket(bucket_name)
        blobs = list(bucket.list_blobs(prefix=prefix))
        
        # Parse pages to process
        page_list = self._parse_pages(pages, test_mode)
        
        extracted_pages = []
        total_blobs = len([blob for blob in blobs if blob.name.endswith('.json')])
        processed_count = 0
        
        # Process each output file
        for blob in blobs:
            if blob.name.endswith('.json'):
                processed_count += 1
                log(f"ページ処理中: {processed_count}/{total_blobs}")
                # Extract page number from filename (e.g., output-1-to-1.json)
                try:
                    # The filename format is output-X-to-Y.json where X and Y are page numbers
                    filename_parts = blob.name.split('/')[-1].replace('.json', '').split('-')
                    if len(filename_parts) >= 4 and filename_parts[0] == 'output':
                        page_num = int(filename_parts[1])
                    else:
                        # Fallback to sequential numbering
                        page_num = len(extracted_pages) + 1
                except:
                    page_num = len(extracted_pages) + 1
                
                # Download JSON
                json_content = blob.download_as_text()
                data = json.loads(json_content)
                
                # Extract text from each page
                if 'responses' in data:
                    for response in data['responses']:
                        # Skip if not in requested pages
                        if page_list and page_num not in page_list:
                            continue
                            
                        if 'error' in response:
                            log(f"ページ {page_num} でエラー: {response['error']['message']}")
                            extracted_pages.append((page_num, f"Error: {response['error']['message']}"))
                        elif 'fullTextAnnotation' in response:
                            text = response['fullTextAnnotation']['text']
                            
                            # Apply orientation-specific processing
                            if orientation == "vertical":
                                text = self._process_vertical_text(text)
                                
                            extracted_pages.append((page_num, text))
                        else:
                            extracted_pages.append((page_num, "No text detected"))
        
        # Sort by page number
        extracted_pages.sort(key=lambda x: x[0])
        
        return extracted_pages
    
    def _cleanup_ocr_results(self, gcs_destination_uri: str, progress_callback: Optional[Callable[[str], None]] = None) -> None:
        """
        Clean up OCR result files from GCS.
        
        Args:
            gcs_destination_uri: GCS URI where results are stored
            progress_callback: Callback function for progress updates
        """
        def log(message: str):
            """Log message to callback or print."""
            if progress_callback:
                progress_callback(message)
            else:
                print(message)
        
        storage_client = storage.Client()
        
        # Parse GCS URI
        if gcs_destination_uri.startswith("gs://"):
            parts = gcs_destination_uri[5:].split("/", 1)
            bucket_name = parts[0]
            prefix = parts[1] if len(parts) > 1 else ""
        else:
            return
            
        bucket = storage_client.bucket(bucket_name)
        blobs = list(bucket.list_blobs(prefix=prefix))
        
        total_blobs = len(blobs)
        deleted_count = 0
        
        # Delete all blobs with the prefix
        for blob in blobs:
            try:
                blob.delete()
                deleted_count += 1
                log(f"OCR結果削除中: {deleted_count}/{total_blobs}")
            except Exception as e:
                log(f"警告: 削除に失敗 {blob.name}: {e}")
    
    def _save_outputs(
        self,
        pdf_path: str,
        extracted_text: List[Tuple[int, str]],
        output_format: str,
        progress_callback: Optional[Callable[[str], None]] = None
    ) -> Dict[str, str]:
        """
        Save OCR results to files.
        
        Args:
            pdf_path: Original PDF path
            extracted_text: List of (page_number, text) tuples
            output_format: Output format (txt/md/both)
            progress_callback: Callback function for progress updates
            
        Returns:
            Dictionary with output file paths
        """
        def log(message: str):
            """Log message to callback or print."""
            if progress_callback:
                progress_callback(message)
            else:
                print(message)
        
        # Use the same directory as the input PDF
        pdf_path_obj = Path(pdf_path)
        output_dir = pdf_path_obj.parent
        
        # Base filename
        pdf_name = pdf_path_obj.stem
        output_files = {}
        
        # Save as text
        if output_format in ["txt", "both"]:
            txt_path = output_dir / f"{pdf_name}.txt"
            with open(txt_path, "w", encoding="utf-8") as f:
                for i, (page_num, text) in enumerate(extracted_text):
                    if i > 0:
                        f.write("\n\n")
                    f.write(text)
            output_files["txt"] = str(txt_path)
            log(f"Saved text output: {txt_path}")
            
        # Save as markdown
        if output_format in ["md", "both"]:
            md_path = output_dir / f"{pdf_name}.md"
            with open(md_path, "w", encoding="utf-8") as f:
                for i, (page_num, text) in enumerate(extracted_text):
                    if i > 0:
                        f.write("\n\n")
                    if text == "No text detected":
                        f.write("*No text detected*")
                    else:
                        f.write(text)
            output_files["md"] = str(md_path)
            log(f"Saved markdown output: {md_path}")
            
        return output_files