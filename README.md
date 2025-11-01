# PDF to Excel Converter API

A Flask-based API service for converting PDF files to Excel format using tabula-py. This tool extracts tables from PDFs and exports them to Excel format (.xlsx) with a web interface and RESTful API endpoints.

## Features

- Convert PDF files to Excel (.xlsx) format
- High-quality conversion preserving data structure
- RESTful API with health check endpoint
- Docker containerization for easy deployment
- Web interface for file upload and download
- Maximum file size support: 50MB
- Secure file handling with automatic cleanup

## Technology Stack

- **Backend**: Python 3.11, Flask 2.3.3
- **Converter**: tabula-py (Java-based PDF table extraction)
- **Web Server**: Gunicorn
- **Container**: Docker
- **Frontend**: Bootstrap 5, JavaScript

## Prerequisites

- Docker and Docker Compose installed
- Git (for cloning the repository)

## Quick Start

### Using Docker Compose (Recommended)

1. Clone or navigate to the project directory:
```bash
cd "pdf to excel api"
```

2. Build and run the container:
```bash
docker-compose up --build
```

3. Access the application:
- Web Interface: http://localhost:5000
- Health Check: http://localhost:5000/health
- API Info: http://localhost:5000/info

### Manual Docker Build

```bash
# Build the Docker image
docker build -t pdf-to-excel-api .

# Run the container
docker run -d -p 5000:5000 \
  -v $(pwd)/uploads:/app/uploads \
  -v $(pwd)/outputs:/app/outputs \
  pdf-to-excel-api
```

## API Endpoints

### POST /convert
Convert a PDF file to Excel format.

**Request:**
- Method: POST
- Content-Type: multipart/form-data
- Body: Form data with 'file' field containing PDF file

**Response:**
- Success: Excel file download (application/vnd.openxmlformats-officedocument.spreadsheetml.sheet)
- Error: JSON error message (400/500 status code)

**Example using curl:**
```bash
curl -X POST \
  -F "file=@example.pdf" \
  -o output.xlsx \
  http://localhost:5000/convert
```

### GET /health
Check service health and Java availability (required by tabula-py).

**Response:**
```json
{
  "status": "OK",
  "service": "PDF to Excel Converter",
  "java_available": true,
  "timestamp": "2024-01-01T00:00:00.000000"
}
```

### GET /info
Get service information and capabilities.

**Response:**
```json
{
  "service": "PDF to Excel Converter",
  "version": "1.0.0",
  "supported_formats": ["pdf"],
  "max_file_size_mb": 50,
  "java_available": true,
  "endpoints": {
    "convert": "POST /convert - Upload PDF file for conversion",
    "health": "GET /health - Health check",
    "info": "GET /info - Service information"
  }
}
```

### GET /
Web interface for uploading and converting PDF files.

## Directory Structure

```
pdf to excel api/
├── app.py                  # Flask application
├── requirements.txt        # Python dependencies
├── Dockerfile              # Docker configuration
├── docker-compose.yml      # Docker Compose configuration
├── README.md              # This file
├── templates/             # HTML templates
│   └── index.html         # Web interface
├── static/                # Static files
│   ├── css/
│   │   └── style.css      # Custom styles
│   └── js/
│       └── script.js      # Frontend JavaScript
├── uploads/               # Uploaded files (created automatically)
└── outputs/              # Converted files (created automatically)
```

## Configuration

### Environment Variables

- `PORT`: Server port (default: 5000)
- `FLASK_ENV`: Flask environment (production/development)

### Modify Configuration

You can customize the following in `app.py`:

- Maximum file size: `app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024`
- Upload folder: `app.config['UPLOAD_FOLDER'] = 'uploads'`
- Output folder: `app.config['OUTPUT_FOLDER'] = 'outputs'`

## Usage Examples

### Python Example

```python
import requests

# Convert PDF to Excel
with open('example.pdf', 'rb') as f:
    files = {'file': f}
    response = requests.post('http://localhost:5000/convert', files=files)
    
    if response.status_code == 200:
        with open('output.xlsx', 'wb') as output:
            output.write(response.content)
        print('Conversion successful!')
    else:
        print(f'Error: {response.json()}')
```

### JavaScript Example

```javascript
const formData = new FormData();
formData.append('file', pdfFile);

fetch('http://localhost:5000/convert', {
    method: 'POST',
    body: formData
})
.then(response => response.blob())
.then(blob => {
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'output.xlsx';
    a.click();
});
```

## Production Deployment

### Using Docker Compose

The `docker-compose.yml` includes:
- Volume mounts for persistent storage
- Health checks for automatic restart
- Resource limits (configure as needed)
- Restart policy

### Cloud Deployment

This service can be deployed to:
- **Render.com**: Connect GitHub repo and deploy
- **Heroku**: Use `heroku.yml` or container registry
- **AWS ECS**: Use Docker container
- **DigitalOcean App Platform**: Deploy via Docker

### Environment Variables for Production

```bash
FLASK_ENV=production
PYTHONUNBUFFERED=1
PORT=5000
```

## Troubleshooting

### Java not available error
Ensure Java Runtime Environment (JRE) is installed in the Docker container. The Dockerfile includes Java installation. tabula-py requires Java to extract tables from PDFs.

### File too large error
Check the file size limit in `app.py`. Default is 50MB.

### Conversion timeouts
Large or complex PDFs may take longer. Adjust timeout in `docker-compose.yml`.

### Permission errors
Check that uploads and outputs directories have proper permissions:
```bash
chmod -R 755 uploads outputs
```

## Testing

Test the API using curl or Postman:

```bash
# Check health
curl http://localhost:5000/health

# Get API info
curl http://localhost:5000/info

# Convert PDF to Excel
curl -X POST \
  -F "file=@test.pdf" \
  -o output.xlsx \
  http://localhost:5000/convert
```

## License

This project is part of the Toolverse suite of tools. All rights reserved.

## Support

For issues, questions, or contributions, please contact:
- Email: info@toolverse.com
- Website: https://www.toolverse.com


