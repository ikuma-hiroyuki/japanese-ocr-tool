#!/usr/bin/env python3
"""Build script for Japanese OCR Tool desktop applications."""

import os
import sys
import shutil
import subprocess
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors."""
    print(f"\n{description}...")
    print(f"Running: {command}")
    
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print("✓ Success")
        if result.stdout:
            print(f"Output: {result.stdout}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Failed: {e}")
        if e.stdout:
            print(f"STDOUT: {e.stdout}")
        if e.stderr:
            print(f"STDERR: {e.stderr}")
        return False

def clean_dist():
    """Clean previous build artifacts."""
    print("Cleaning previous build artifacts...")
    
    for path in ["dist", "build", "__pycache__"]:
        if Path(path).exists():
            shutil.rmtree(path)
            print(f"Removed: {path}")
    
    # Clean .pyc files
    for pyc_file in Path(".").rglob("*.pyc"):
        pyc_file.unlink()
    
    print("✓ Cleanup complete")

def install_dependencies():
    """Install required dependencies."""
    print("\nInstalling dependencies...")
    
    # Check if we're in a virtual environment
    if hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        pip_cmd = "pip"
    else:
        pip_cmd = "pip3"
    
    # Install project in editable mode
    if not run_command(f"{pip_cmd} install -e .", "Installing project dependencies"):
        return False
    
    return True

def build_gui():
    """Build GUI application."""
    print("\n" + "="*50)
    print("Building GUI Application")
    print("="*50)
    
    spec_file = "japanese-ocr-gui.spec"
    
    if not Path(spec_file).exists():
        print(f"Error: {spec_file} not found")
        return False
    
    return run_command(f"pyinstaller {spec_file}", "Building GUI application")

def build_cli():
    """Build CLI application."""
    print("\n" + "="*50)
    print("Building CLI Application")
    print("="*50)
    
    spec_file = "japanese-ocr-cli.spec"
    
    if not Path(spec_file).exists():
        print(f"Error: {spec_file} not found")
        return False
    
    return run_command(f"pyinstaller {spec_file}", "Building CLI application")

def show_results():
    """Show build results."""
    print("\n" + "="*50)
    print("Build Results")
    print("="*50)
    
    dist_dir = Path("dist")
    
    if not dist_dir.exists():
        print("No dist directory found - build may have failed")
        return
    
    print(f"\nBuilt applications in: {dist_dir.absolute()}")
    
    for item in dist_dir.iterdir():
        if item.is_file():
            size_mb = item.stat().st_size / (1024 * 1024)
            print(f"  📄 {item.name} ({size_mb:.1f} MB)")
        elif item.is_dir():
            print(f"  📁 {item.name}/")
            if item.name.endswith(".app"):  # macOS app bundle
                print(f"      macOS app bundle - can be moved to Applications folder")

def main():
    """Main build process."""
    print("Japanese OCR Tool - Desktop App Builder")
    print("="*50)
    
    # Check if PyInstaller is available
    try:
        subprocess.run(["pyinstaller", "--version"], check=True, capture_output=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("Error: PyInstaller not found. Please install it:")
        print("pip install pyinstaller")
        sys.exit(1)
    
    # Parse command line arguments
    build_gui_app = True
    build_cli_app = True
    
    if len(sys.argv) > 1:
        if "gui" in sys.argv:
            build_cli_app = False
        elif "cli" in sys.argv:
            build_gui_app = False
        elif "clean" in sys.argv:
            clean_dist()
            return
    
    # Build process
    clean_dist()
    
    if not install_dependencies():
        print("Failed to install dependencies")
        sys.exit(1)
    
    success = True
    
    if build_gui_app:
        if not build_gui():
            success = False
    
    if build_cli_app:
        if not build_cli():
            success = False
    
    if success:
        show_results()
        print("\n✓ Build completed successfully!")
        print("\nNext steps:")
        print("1. Test the applications in the dist/ directory")
        print("2. For distribution, you may want to:")
        print("   - Code sign the applications (macOS/Windows)")
        print("   - Create installers (DMG for macOS, MSI for Windows)")
        print("   - Test on different systems")
    else:
        print("\n✗ Build failed. Check the errors above.")
        sys.exit(1)

if __name__ == "__main__":
    main()