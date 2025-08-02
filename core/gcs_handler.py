"""
Google Cloud Storage handler for PDF upload and management.
"""
import os
import uuid
from pathlib import Path
from typing import Optional, Callable
from google.cloud import storage
from google.cloud.exceptions import GoogleCloudError


class GCSHandler:
    """Handle Google Cloud Storage operations for PDF files."""
    
    def __init__(self, bucket_name: str):
        """
        Initialize GCS handler.
        
        Args:
            bucket_name: Name of the GCS bucket to use
        """
        self.bucket_name = bucket_name
        self.client = storage.Client()
        self.bucket = self.client.bucket(bucket_name)
        
    def upload_pdf(self, pdf_path: str, prefix: str = "ocr-pdfs") -> str:
        """
        Upload PDF to Google Cloud Storage.
        
        Args:
            pdf_path: Local path to PDF file
            prefix: Folder prefix in GCS bucket
            
        Returns:
            GCS URI of uploaded file (gs://bucket/path/to/file.pdf)
            
        Raises:
            FileNotFoundError: If PDF file doesn't exist
            GoogleCloudError: If upload fails
        """
        pdf_path = Path(pdf_path)
        if not pdf_path.exists():
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")
            
        # Generate unique filename to avoid conflicts
        unique_name = f"{uuid.uuid4()}_{pdf_path.name}"
        blob_name = f"{prefix}/{unique_name}"
        
        try:
            blob = self.bucket.blob(blob_name)
            blob.upload_from_filename(str(pdf_path))
            
            gcs_uri = f"gs://{self.bucket_name}/{blob_name}"
            print(f"Uploaded PDF to: {gcs_uri}")
            return gcs_uri
            
        except GoogleCloudError as e:
            raise GoogleCloudError(f"Failed to upload PDF: {e}")
            
    def delete_pdf(self, gcs_uri: str, progress_callback: Optional[Callable[[str], None]] = None) -> None:
        """
        Delete PDF from Google Cloud Storage.
        
        Args:
            gcs_uri: GCS URI of the file to delete
            progress_callback: Callback function for progress updates
        """
        def log(message: str):
            """Log message to callback or print."""
            if progress_callback:
                progress_callback(message)
            else:
                print(message)
        
        # Extract blob name from URI
        if gcs_uri.startswith(f"gs://{self.bucket_name}/"):
            blob_name = gcs_uri.replace(f"gs://{self.bucket_name}/", "")
        else:
            raise ValueError(f"Invalid GCS URI for bucket {self.bucket_name}: {gcs_uri}")
            
        try:
            blob = self.bucket.blob(blob_name)
            blob.delete()
            log(f"PDFファイルを削除: {gcs_uri}")
        except GoogleCloudError as e:
            log(f"警告: 削除に失敗 {gcs_uri}: {e}")
            
    def download_json(self, gcs_output_uri: str, local_path: str) -> None:
        """
        Download JSON output from GCS.
        
        Args:
            gcs_output_uri: GCS URI of the output JSON
            local_path: Local path to save the JSON
        """
        # Extract blob name from URI
        if gcs_output_uri.startswith(f"gs://{self.bucket_name}/"):
            blob_name = gcs_output_uri.replace(f"gs://{self.bucket_name}/", "")
        else:
            raise ValueError(f"Invalid GCS URI: {gcs_output_uri}")
            
        blob = self.bucket.blob(blob_name)
        blob.download_to_filename(local_path)
        
    def ensure_bucket_exists(self) -> bool:
        """
        Check if bucket exists and is accessible.
        
        Returns:
            True if bucket exists and is accessible
            
        Raises:
            GoogleCloudError: If bucket doesn't exist or isn't accessible
        """
        try:
            self.bucket.reload()
            return True
        except GoogleCloudError as e:
            raise GoogleCloudError(
                f"Bucket '{self.bucket_name}' not accessible. "
                f"Please create it or check permissions: {e}"
            )