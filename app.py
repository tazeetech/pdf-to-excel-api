"""
PDF to Excel Converter - Flask Backend
Extracts tables from PDF and exports to Excel (.xlsx) using tabula-py and pandas.
"""

import os
import logging
import tempfile
import shutil
from flask import Flask, request, jsonify, send_file, render_template
from werkzeug.utils import secure_filename
import subprocess
from typing import List

import pandas as pd
import tabula
import uuid
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Configuration
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['OUTPUT_FOLDER'] = 'outputs'

# Allowed file extensions
ALLOWED_EXTENSIONS = {'pdf'}

# Create necessary directories
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['OUTPUT_FOLDER'], exist_ok=True)

def allowed_file(filename):
    """Check if the uploaded file has an allowed extension."""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def check_java():
    """Check if Java is available (required by tabula)."""
    try:
        result = subprocess.run(['java', '-version'], capture_output=True, text=True, timeout=10)
        # java prints version to stderr typically
        if result.returncode == 0 or result.stderr:
            logger.info(f"Java available: {result.stderr.strip() or result.stdout.strip()}")
            return True
        return False
    except Exception as e:
        logger.error(f"Java check failed: {str(e)}")
        return False

def convert_pdf_to_excel(input_path, output_dir):
    """
    Extract tables from PDF and export to Excel workbook.
    - Tries lattice mode first (for bordered tables)
    - Fallback to stream mode (for whitespace-separated tables)
    Returns (success, path_or_error)
    """
    try:
        logger.info(f"Starting extraction for: {input_path}")

        if not check_java():
            return False, "Java runtime not available (required by tabula)."

        base_name = os.path.splitext(os.path.basename(input_path))[0]
        excel_path = os.path.join(output_dir, f"{base_name}.xlsx")

        # Try lattice mode first
        try:
            logger.info("Attempting table extraction (lattice mode)...")
            dfs_lattice: List[pd.DataFrame] = tabula.read_pdf(
                input_path,
                pages='all',
                multiple_tables=True,
                lattice=True
            ) or []
        except Exception as e:
            logger.warning(f"Lattice extraction failed: {e}")
            dfs_lattice = []

        # Fallback to stream mode if lattice empty
        dfs_stream: List[pd.DataFrame] = []
        if not dfs_lattice:
            try:
                logger.info("Attempting table extraction (stream mode)...")
                dfs_stream = tabula.read_pdf(
                    input_path,
                    pages='all',
                    multiple_tables=True,
                    lattice=False,
                    stream=True
                ) or []
            except Exception as e:
                logger.warning(f"Stream extraction failed: {e}")
                dfs_stream = []

        tables: List[pd.DataFrame] = [df for df in (dfs_lattice + dfs_stream) if isinstance(df, pd.DataFrame) and not df.empty]

        if not tables:
            logger.error("No tables detected in PDF")
            return False, "No tables detected in the PDF. Try a PDF with clearly defined tables."

        # Normalize column names and data
        normalized_tables: List[pd.DataFrame] = []
        for idx, df in enumerate(tables, start=1):
            df = df.copy()
            # Ensure all columns are strings and handle None/empty values
            new_columns = []
            for i, col in enumerate(df.columns):
                if col is None or (isinstance(col, str) and not col.strip()):
                    new_columns.append(f"Column {i+1}")
                else:
                    new_columns.append(str(col))
            df.columns = new_columns
            normalized_tables.append(df)

        # Write to multi-sheet Excel
        with pd.ExcelWriter(excel_path, engine='openpyxl') as writer:
            for i, df in enumerate(normalized_tables, start=1):
                sheet_name = f"Table_{i}"
                # Limit sheet name length to 31 chars
                sheet_name = sheet_name[:31]
                df.to_excel(writer, sheet_name=sheet_name, index=False)

        if os.path.exists(excel_path) and os.path.getsize(excel_path) > 0:
            logger.info(f"Excel generated: {excel_path}")
            return True, excel_path

        return False, "Excel file not generated"

    except Exception as e:
        logger.error(f"Extraction error: {str(e)}")
        return False, f"Conversion error: {str(e)}"

@app.route('/', methods=['GET'])
def home():
    """Home page with PDF to Excel converter interface."""
    return render_template('index.html')

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint."""
    java_available = check_java()
    return jsonify({
        'status': 'OK' if java_available else 'WARNING',
        'service': 'PDF to Excel Converter',
        'java_available': java_available,
        'timestamp': datetime.utcnow().isoformat()
    })

@app.route('/convert', methods=['POST'])
def convert_file():
    """
    Convert uploaded PDF file to Excel.
    
    Expected form data:
    - file: PDF file
    
    Returns:
    - Success: Excel file download
    - Error: JSON error response
    """
    try:
        # Check if Java/tabula prerequisites are available
        if not check_java():
            return jsonify({
                'error': 'Java runtime is not available. Please check the server configuration.'
            }), 500
        
        # Check if file was uploaded
        if 'file' not in request.files:
            logger.warning("No file uploaded")
            return jsonify({'error': 'No file uploaded'}), 400
        
        file = request.files['file']
        
        # Check if file was selected
        if file.filename == '':
            logger.warning("No file selected")
            return jsonify({'error': 'No file selected'}), 400
        
        # Check file extension
        if not allowed_file(file.filename):
            logger.warning(f"Invalid file type: {file.filename}")
            return jsonify({
                'error': 'Invalid file type. Only .pdf files are allowed.'
            }), 400
        
        logger.info(f"File upload received: {file.filename}")
        
        # Secure the filename and create unique filename
        filename = secure_filename(file.filename)
        unique_id = str(uuid.uuid4())[:8]
        filename = f"{unique_id}_{filename}"
        
        # Save uploaded file
        upload_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(upload_path)
        
        logger.info(f"File saved to: {upload_path}")
        
        # Create temporary directory for output
        temp_output_dir = tempfile.mkdtemp()
        
        try:
            # Convert PDF to Excel
            success, result = convert_pdf_to_excel(upload_path, temp_output_dir)
            
            if success:
                excel_path = result
                output_filename = os.path.basename(excel_path)
                
                logger.info(f"Conversion completed successfully: {output_filename}")
                
                # Send the Excel file as download
                return send_file(
                    excel_path,
                    as_attachment=True,
                    download_name=output_filename,
                    mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
                )
            else:
                logger.error(f"Conversion failed: {result}")
                return jsonify({'error': result}), 500
                
        finally:
            # Cleanup uploaded file
            try:
                if os.path.exists(upload_path):
                    os.remove(upload_path)
                    logger.info(f"Cleaned up uploaded file: {upload_path}")
            except Exception as e:
                logger.error(f"Error cleaning up uploaded file: {str(e)}")
            
            # Cleanup temporary output directory
            try:
                if os.path.exists(temp_output_dir):
                    shutil.rmtree(temp_output_dir)
                    logger.info(f"Cleaned up temporary directory: {temp_output_dir}")
            except Exception as e:
                logger.error(f"Error cleaning up temporary directory: {str(e)}")
    
    except Exception as e:
        logger.error(f"Unexpected error in convert_file: {str(e)}")
        return jsonify({
            'error': 'An unexpected error occurred. Please try again.'
        }), 500

@app.route('/info', methods=['GET'])
def info():
    """Get service information and capabilities."""
    return jsonify({
        'service': 'PDF to Excel Converter',
        'version': '1.0.0',
        'supported_formats': list(ALLOWED_EXTENSIONS),
        'max_file_size_mb': app.config['MAX_CONTENT_LENGTH'] // (1024 * 1024),
        'java_available': check_java(),
        'endpoints': {
            'convert': 'POST /convert - Upload PDF file for conversion',
            'health': 'GET /health - Health check',
            'info': 'GET /info - Service information'
        }
    })

@app.errorhandler(413)
def too_large(e):
    """Handle file too large error."""
    logger.warning("File too large uploaded")
    return jsonify({
        'error': 'File too large. Maximum size is 50MB.'
    }), 413

@app.errorhandler(404)
def not_found(e):
    """Handle 404 errors."""
    return jsonify({
        'error': 'Endpoint not found'
    }), 404

@app.errorhandler(500)
def internal_error(e):
    """Handle internal server errors."""
    logger.error(f"Internal server error: {str(e)}")
    return jsonify({
        'error': 'Internal server error. Please try again.'
    }), 500

if __name__ == '__main__':
    logger.info("Starting PDF to Excel Converter service")
    
    # Check Java availability on startup
    if check_java():
        logger.info("Java is available and ready")
    else:
        logger.warning("Java is not available - service will not work properly")
    
    # Get port from environment variable (for Render.com)
    port = int(os.environ.get('PORT', 5000))
    
    app.run(
        host='0.0.0.0',
        port=port,
        debug=False  # Set to False for production
    )


