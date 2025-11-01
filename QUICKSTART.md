# Quick Start Guide - PDF to Excel Converter API

## 🚀 Get Started in 3 Steps

### 1. Build and Run with Docker Compose

```bash
# Navigate to the project directory
cd "pdf to excel api"

# Start the service
docker-compose up --build
```

### 2. Access the Web Interface

Open your browser and go to:
- **Web Interface**: http://localhost:5000
- **Health Check**: http://localhost:5000/health
- **API Documentation**: http://localhost:5000/info

### 3. Convert PDF to Excel

#### Option A: Use the Web Interface
1. Click "Choose File" and select your PDF file
2. Click "Convert to Excel"
3. Download the converted Excel file

#### Option B: Use the API (curl)
```bash
curl -X POST \
  -F "file=@yourfile.pdf" \
  -o output.xlsx \
  http://localhost:5000/convert
```

## 📁 Project Structure

```
pdf to excel api/
├── app.py                  # Flask backend application
├── Dockerfile              # Docker configuration
├── docker-compose.yml      # Docker Compose setup
├── requirements.txt        # Python dependencies
├── README.md              # Full documentation
├── QUICKSTART.md          # This file
├── .gitignore             # Git ignore rules
├── templates/
│   └── index.html         # Web interface
├── static/
│   ├── css/
│   │   └── style.css      # Custom styles
│   └── js/
│       └── script.js     # Frontend logic
├── uploads/               # Upload directory
└── outputs/               # Output directory
```

## 🛠️ Key Features

- ✅ Convert PDF files to Excel (.xlsx)
- ✅ RESTful API with health checks
- ✅ Web interface for easy use
- ✅ Docker containerization
- ✅ Auto cleanup of temporary files
- ✅ Maximum 50MB file size support
- ✅ Java-based table extraction (tabula-py)

## 📝 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Web interface |
| POST | `/convert` | Convert PDF to Excel |
| GET | `/health` | Health check |
| GET | `/info` | API information |

## 🧪 Test the API

### Health Check
```bash
curl http://localhost:5000/health
```

### Convert PDF
```bash
curl -X POST \
  -F "file=@example.pdf" \
  -o result.xlsx \
  http://localhost:5000/convert
```

### Get API Info
```bash
curl http://localhost:5000/info
```

## 💡 Usage Tips

1. **File Size**: Maximum 50MB per file
2. **Supported Format**: PDF files only
3. **Output Format**: Excel (.xlsx)
4. **Processing Time**: Depends on PDF complexity (typically 10-30 seconds)

## 🔧 Troubleshooting

### Service won't start
- Make sure Docker is running
- Check if port 5000 is available
- View logs: `docker-compose logs -f`

### Conversion fails
- Check Java is installed in container (required by tabula-py)
- Verify PDF file is not corrupted
- Check file size is under 50MB
- Ensure PDF contains extractable tables

### View logs
```bash
docker-compose logs -f pdf-to-excel
```

## 🐳 Docker Commands

```bash
# Start service
docker-compose up -d

# Stop service
docker-compose down

# View logs
docker-compose logs -f

# Rebuild after changes
docker-compose up --build

# Clean restart
docker-compose down && docker-compose up --build
```

## 📚 More Information

For detailed documentation, see `README.md`

## 🎉 You're All Set!

Your PDF to Excel converter is ready to use!


