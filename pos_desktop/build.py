"""Build script for creating executable"""

import PyInstaller.__main__
import os
import shutil

def build():
    """Build executable"""
    print("Building POS Desktop Application...")
    
    # Clean previous builds
    if os.path.exists('dist'):
        shutil.rmtree('dist')
    if os.path.exists('build'):
        shutil.rmtree('build')
    
    # PyInstaller arguments
    args = [
        'main.py',
        '--name=MarketPOS',
        '--windowed',
        '--onefile',
        '--clean',
        '--noconfirm',
        # Add data files
        '--add-data=data;data',
        '--add-data=resources;resources',
        # Hidden imports
        '--hidden-import=PyQt6',
        '--hidden-import=PyQt6.QtCore',
        '--hidden-import=PyQt6.QtGui',
        '--hidden-import=PyQt6.QtWidgets',
        '--hidden-import=sqlalchemy',
        '--hidden-import=werkzeug',
        # Exclude modules
        '--exclude-module=matplotlib',
        '--exclude-module=numpy',
        '--exclude-module=scipy',
    ]
    
    PyInstaller.__main__.run(args)
    
    print("\n✅ Build complete! Executable is in 'dist' folder.")

if __name__ == '__main__':
    build()
