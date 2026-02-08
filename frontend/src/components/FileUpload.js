import React, { useState, useCallback } from 'react';
import './FileUpload.css';

function FileUpload({ onFileSelect }) {
  const [isDragging, setIsDragging] = useState(false);
  const [error, setError] = useState(null);

  const validateFile = (file) => {
    if (!file.name.endsWith('.stl')) {
      setError('Please select an STL file');
      return false;
    }
    if (file.size > 50 * 1024 * 1024) {
      setError('File size must be less than 50MB');
      return false;
    }
    return true;
  };

  const handleDrop = useCallback((e) => {
    e.preventDefault();
    setIsDragging(false);

    const files = e.dataTransfer.files;
    if (files.length > 0) {
      const file = files[0];
      if (validateFile(file)) {
        setError(null);
        onFileSelect(file);
      }
    }
  }, [onFileSelect]);

  const handleDragEnter = () => {
    setIsDragging(true);
  };

  const handleDragLeave = (e) => {
    if (e.target === e.currentTarget) {
      setIsDragging(false);
    }
  };

  const handleFileInputChange = (e) => {
    const file = e.target.files?.[0];
    if (file && validateFile(file)) {
      setError(null);
      onFileSelect(file);
    }
  };

  return (
    <div className="file-upload">
      <div
        className={`drop-zone ${isDragging ? 'dragging' : ''}`}
        onDrop={handleDrop}
        onDragEnter={handleDragEnter}
        onDragLeave={handleDragLeave}
        onDragOver={(e) => e.preventDefault()}
      >
        <div className="upload-icon">📁</div>
        <h2>{isDragging ? 'Drop the STL file here' : 'Drag & drop an STL file here'}</h2>
        <p>or</p>
        <label className="file-input-label">
          Browse Files
          <input
            type="file"
            accept=".stl"
            onChange={handleFileInputChange}
            className="hidden-input"
          />
        </label>
        <p className="file-size-info">Maximum size: 50MB</p>
      </div>
      {error && <div className="error">{error}</div>}
    </div>
  );
}

export default FileUpload;
