// PDF to Excel Converter - Frontend JavaScript

let selectedFile = null;
let convertedFileUrl = null;

document.addEventListener('DOMContentLoaded', function() {
    console.log('PDF to Excel Converter initialized');
    
    // Setup file input
    const fileInput = document.getElementById('fileInput');
    const uploadArea = document.getElementById('uploadArea');
    
    if (fileInput) {
        fileInput.addEventListener('change', handleFileSelect);
        
        // Drag and drop handlers
        uploadArea.addEventListener('dragover', handleDragOver);
        uploadArea.addEventListener('dragleave', handleDragLeave);
        uploadArea.addEventListener('drop', handleDrop);
    }
    
    // Setup convert button
    const convertBtn = document.getElementById('convertBtn');
    if (convertBtn) {
        convertBtn.addEventListener('click', convertFile);
    }
});

function handleFileSelect(event) {
    const file = event.target.files[0];
    processFile(file);
}

function handleDragOver(event) {
    event.preventDefault();
    event.stopPropagation();
    document.getElementById('uploadArea').classList.add('dragover');
}

function handleDragLeave(event) {
    event.preventDefault();
    event.stopPropagation();
    document.getElementById('uploadArea').classList.remove('dragover');
}

function handleDrop(event) {
    event.preventDefault();
    event.stopPropagation();
    document.getElementById('uploadArea').classList.remove('dragover');
    
    const file = event.dataTransfer.files[0];
    if (file && file.type === 'application/pdf') {
        document.getElementById('fileInput').files = event.dataTransfer.files;
        processFile(file);
    } else {
        showError('Please select a valid PDF file.');
    }
}

function processFile(file) {
    console.log('File selected:', file);
    
    if (!file) return;
    
    if (file.type !== 'application/pdf') {
        showError('Please select a valid PDF file.');
        return;
    }
    
    if (file.size > 50 * 1024 * 1024) {
        showError('File size exceeds 50MB limit.');
        return;
    }
    
    selectedFile = file;
    showFileInfo(file);
    document.getElementById('convertBtn').disabled = false;
    hideMessages();
}

function showFileInfo(file) {
    document.getElementById('fileName').textContent = file.name;
    document.getElementById('fileSize').textContent = formatFileSize(file.size);
    document.getElementById('fileInfo').classList.remove('d-none');
}

function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

function convertFile() {
    if (!selectedFile) {
        showError('Please select a PDF file first.');
        return;
    }
    
    console.log('Starting conversion...');
    
    // Show progress
    showProgress();
    
    // Create form data
    const formData = new FormData();
    formData.append('file', selectedFile);
    
    // Send request to server
    fetch('/convert', {
        method: 'POST',
        body: formData
    })
    .then(response => {
        console.log('Response status:', response.status);
        
        if (response.ok) {
            // Get the blob URL for download
            return response.blob();
        } else {
            return response.json().then(data => {
                throw new Error(data.error || 'Conversion failed');
            });
        }
    })
    .then(blob => {
        console.log('Conversion successful');
        
        // Create download link
        const url = window.URL.createObjectURL(blob);
        convertedFileUrl = url;
        
        // Set download link
        const downloadBtn = document.getElementById('downloadBtn');
        const fileName = selectedFile.name.replace(/\.pdf$/i, '.xlsx');
        downloadBtn.href = url;
        downloadBtn.download = fileName;
        
        // Show success message
        showSuccess();
        
        // Clean up old blob URLs
        if (window.oldBlobUrl) {
            window.URL.revokeObjectURL(window.oldBlobUrl);
        }
        window.oldBlobUrl = url;
    })
    .catch(error => {
        console.error('Conversion error:', error);
        showError(error.message || 'An error occurred during conversion.');
    });
}

function showProgress() {
    document.getElementById('convertBtn').disabled = true;
    document.getElementById('progressSection').classList.remove('d-none');
    document.getElementById('successMessage').classList.add('d-none');
    document.getElementById('errorMessage').classList.add('d-none');
}

function showSuccess() {
    document.getElementById('progressSection').classList.add('d-none');
    document.getElementById('successMessage').classList.remove('d-none');
    document.getElementById('errorMessage').classList.add('d-none');
    document.getElementById('convertBtn').disabled = false;
}

function showError(message) {
    document.getElementById('progressSection').classList.add('d-none');
    document.getElementById('successMessage').classList.add('d-none');
    document.getElementById('errorMessage').classList.remove('d-none');
    document.getElementById('errorText').textContent = message;
    document.getElementById('convertBtn').disabled = false;
}

function hideMessages() {
    document.getElementById('progressSection').classList.add('d-none');
    document.getElementById('successMessage').classList.add('d-none');
    document.getElementById('errorMessage').classList.add('d-none');
}

// Reset converter function
window.clearFile = function() {
    selectedFile = null;
    convertedFileUrl = null;
    document.getElementById('fileInput').value = '';
    document.getElementById('fileInfo').classList.add('d-none');
    document.getElementById('convertBtn').disabled = true;
    hideMessages();
};


