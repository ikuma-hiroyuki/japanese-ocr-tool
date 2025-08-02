#!/usr/bin/env python3
"""
Japanese OCR Tool - Main CLI entry point.
"""
import argparse
import os
import sys
from pathlib import Path
from dotenv import load_dotenv
from core import OCRProcessor


def validate_environment():
    """Validate environment variables are set."""
    required_vars = ["GOOGLE_APPLICATION_CREDENTIALS", "GCS_BUCKET_NAME"]
    missing_vars = []
    
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print("Error: Missing required environment variables:")
        for var in missing_vars:
            print(f"  - {var}")
        print("\nPlease create a .env file based on .env.example")
        sys.exit(1)
    
    # Check if credentials file exists
    creds_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
    if not Path(creds_path).exists():
        print(f"Error: Google Cloud credentials file not found: {creds_path}")
        sys.exit(1)


def parse_arguments():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="OCR tool for Japanese PDFs using Google Cloud Vision API",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic usage
  python main.py document.pdf
  
  # Vertical text with markdown output only
  python main.py tate.pdf --orientation vertical --output-format md
  
  # Process specific pages
  python main.py large.pdf --pages 1-10
  
  # Test mode (first 3 pages only)
  python main.py document.pdf --test-mode
        """
    )
    
    # Required arguments
    parser.add_argument(
        "pdf_path",
        help="Path to the PDF file to process"
    )
    
    # Optional arguments
    parser.add_argument(
        "-O", "--orientation",
        choices=["horizontal", "vertical", "h", "v"],
        default="vertical",
        help="Text orientation: horizontal/h or vertical/v (default: vertical)"
    )
    
    parser.add_argument(
        "--output-format",
        choices=["txt", "md", "both"],
        default="md",
        help="Output format (default: md)"
    )
    
    parser.add_argument(
        "--language",
        default="ja",
        help="OCR language code (default: ja for Japanese)"
    )
    
    parser.add_argument(
        "--pages",
        help="Page range to process (e.g., '1-5', '1,3,5', 'all')"
    )
    
    parser.add_argument(
        "--test-mode",
        action="store_true",
        help="Process only first 3 pages (for testing)"
    )
    
    return parser.parse_args()


def main():
    """Main entry point."""
    # Load environment variables
    load_dotenv()
    
    # Validate environment
    validate_environment()
    
    # Parse arguments
    args = parse_arguments()
    
    # Validate PDF file exists
    pdf_path = Path(args.pdf_path)
    if not pdf_path.exists():
        print(f"Error: PDF file not found: {pdf_path}")
        sys.exit(1)
    
    if not pdf_path.suffix.lower() == ".pdf":
        print(f"Error: File must be a PDF: {pdf_path}")
        sys.exit(1)
    
    # Initialize processor
    bucket_name = os.getenv("GCS_BUCKET_NAME")
    processor = OCRProcessor(bucket_name)
    
    try:
        print(f"\nProcessing: {pdf_path}")
        print(f"Settings:")
        print(f"  - Orientation: {args.orientation}")
        print(f"  - Output format: {args.output_format}")
        print(f"  - Language: {args.language}")
        if args.pages:
            print(f"  - Pages: {args.pages}")
        if args.test_mode:
            print(f"  - Test mode: First 3 pages only")
        print()
        
        # Normalize orientation argument (h -> horizontal, v -> vertical)
        orientation = args.orientation
        if orientation == "h":
            orientation = "horizontal"
        elif orientation == "v":
            orientation = "vertical"
        
        # Process PDF
        output_files = processor.process_pdf(
            pdf_path=str(pdf_path),
            output_format=args.output_format,
            language=args.language,
            orientation=orientation,
            pages=args.pages,
            test_mode=args.test_mode
        )
        
        print("\nOCR processing completed!")
        print("Output files:")
        for format_type, file_path in output_files.items():
            print(f"  - {format_type.upper()}: {file_path}")
            
    except Exception as e:
        print(f"\nError during OCR processing: {e}")
        sys.exit(1)


def main_gui():
    """Main entry point for GUI mode."""
    import gui
    gui.main()


if __name__ == "__main__":
    # Check if running in GUI mode
    if len(sys.argv) > 1 and sys.argv[1] == "--gui":
        main_gui()
    elif len(sys.argv) == 1:
        # No arguments - show help and suggest GUI
        print("日本語OCRツール")
        print("\nGUIモードで起動するには:")
        print("  python main.py --gui")
        print("\nCLIモードで使用するには:")
        print("  python main.py <PDFファイル> [オプション]")
        print("\n詳細なヘルプを表示:")
        print("  python main.py -h")
    else:
        # CLI mode
        main()


