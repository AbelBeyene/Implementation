import React, { useState, useEffect, useRef } from 'react';
import './App.css';
import FileUpload from './components/FileUpload';
import ConversionStatus from './components/ConversionStatus';
import MappingEditor from './components/MappingEditor';
import ValidationDashboard from './components/ValidationDashboard';
import STLViewer from './components/STLViewer';
import BackendStatus from './components/BackendStatus';
import AIStatus from './components/AIStatus';
import TerminalLog from './components/TerminalLog';
import ResultsVisualization from './components/ResultsVisualization';


function App() {
  const [currentTab, setCurrentTab] = useState('upload');
  const [file, setFile] = useState(null);
  const [conversionData, setConversionData] = useState(null);
  const [isConverting, setIsConverting] = useState(false);
  const [conversionCompleted, setConversionCompleted] = useState(false);
  const [error, setError] = useState(null);
  const [validationMode, setValidationMode] = useState('standard');
  const [accuracy, setAccuracy] = useState(0.8);
  const [sensitivity, setSensitivity] = useState(0.5);
  const [tolerance, setTolerance] = useState(0.01);
  const [previewUrl, setPreviewUrl] = useState(null);
  const currentUrlRef = useRef(null);

  // Cleanup preview URL on unmount only
  useEffect(() => {
    return () => {
      if (currentUrlRef.current) {
        URL.revokeObjectURL(currentUrlRef.current);
      }
    };
  }, []); // Empty dependency array - only run on unmount

  const handleFileSelect = (selectedFile) => {
    setFile(selectedFile);
    setError(null);
    
    // Clean up previous URL
    if (currentUrlRef.current) {
      URL.revokeObjectURL(currentUrlRef.current);
      currentUrlRef.current = null;
    }
    
    // Create preview URL for STL viewer
    if (selectedFile) {
      const url = URL.createObjectURL(selectedFile);
      setPreviewUrl(url);
      currentUrlRef.current = url;
    } else {
      setPreviewUrl(null);
    }
  };

  const handleConvert = async () => {
    if (!file) {
      setError('Please select a file first');
      return;
    }

    setIsConverting(true);
    setConversionCompleted(false);
    setError(null);
    
    // Switch to logs tab to show processing
    setCurrentTab('logs');
    
    // Log conversion start
    if (window.addTerminalLog) {
      window.addTerminalLog(`🚀 Starting conversion of ${file.name}...`);
    }

    const formData = new FormData();
    formData.append('file', file);
    formData.append('validation_mode', validationMode);
    formData.append('accuracy', String(accuracy));
    formData.append('sensitivity', String(sensitivity));
    formData.append('tolerance', String(tolerance));

    try {
      if (window.addTerminalLog) {
        window.addTerminalLog(`📤 Uploading file to backend...`);
      }
      
      const response = await fetch('/api/convert', {
        method: 'POST',
        body: formData
      });

      // Log the response status
      if (window.addTerminalLog) {
        window.addTerminalLog(`📡 POST /api/convert - Status: ${response.status} ${response.statusText}`);
      }

      if (!response.ok) {
        let errorMsg = 'Conversion needs attention';
        try {
          const errorData = await response.json();
          if (errorData.detail) {
            if (typeof errorData.detail === 'string') {
              errorMsg = errorData.detail;
            } else if (typeof errorData.detail === 'object') {
              errorMsg = JSON.stringify(errorData.detail);
            }
          } else if (errorData.message) {
            errorMsg = errorData.message;
          } else {
            errorMsg = JSON.stringify(errorData);
          }
        } catch (e) {
          errorMsg = await response.text();
        }
        
        if (window.addTerminalLog) {
          window.addTerminalLog(`❌ Conversion failed: ${errorMsg}`);
        }
        throw new Error(errorMsg);
      }

      const data = await response.json();
      
      // Log detailed conversion results
      if (window.addTerminalLog) {
        window.addTerminalLog(`🤖 AI detected: ${data.entity_detected} (${(data.confidence * 100).toFixed(1)}% confidence)`);
        window.addTerminalLog(`📊 Validation: ${data.validation?.pass_rate ? (data.validation.pass_rate * 100).toFixed(0) : 0}% checks passed`);
        window.addTerminalLog(`💾 Output file: ${data.download_url}`);
        window.addTerminalLog(`⏱️ Processing time: ${data.duration_seconds?.toFixed(2) || 0}s`);
        window.addTerminalLog(`✅ Conversion completed successfully!`);
        window.addTerminalLog(`🎯 Click the Results tab to view detailed analysis.`);
      }
      
      setConversionData(data);
      setConversionCompleted(true);
      
      // Don't auto-switch to results, let user click Results tab
    } catch (err) {
      let errorMsg = 'Conversion needs attention';
      if (err instanceof Error) {
        errorMsg = err.message;
      } else if (typeof err === 'string') {
        errorMsg = err;
      } else if (err && typeof err === 'object') {
        errorMsg = JSON.stringify(err);
      }
      setError(errorMsg);
      if (window.addTerminalLog) {
        window.addTerminalLog(`✗ Error: ${errorMsg}`);
      }
    } finally {
      setIsConverting(false);
    }
  };

  const handleDownload = (url) => {
    // Create a temporary link element to trigger download
    const link = document.createElement('a');
    link.href = url;
    link.download = url.split('/').pop(); // Extract filename from URL
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  const handleDownloadReport = async () => {
    if (!conversionData) return;
    try {
      const response = await fetch(`/api/report/${conversionData.conversion_id}`);
      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `report_${conversionData.conversion_id}.json`;
      a.click();
    } catch (err) {
      setError('Unable to download report');
    }
  };

  return (
    <div className="App">
      <div className="App-container">
        {/* Side Navigation */}
        <nav className="sidebar">
          <div className="sidebar-header">
            <h2>STL to STEP</h2>
          </div>
          
          <div className="nav-section">
            <h3 className="nav-section-title">Conversion Workspace</h3>
            <button
              className={`nav-item ${currentTab === 'upload' ? 'active' : ''}`}
              onClick={() => setCurrentTab('upload')}
              title="Upload and convert files"
            >
              📤 <span>Conversion</span>
            </button>
            <button
              className={`nav-item ${currentTab === 'logs' ? 'active' : ''}`}
              onClick={() => setCurrentTab('logs')}
              title="View conversion logs"
            >
              📋 <span>Logs{isConverting ? ' 🔄' : conversionCompleted ? ' ✓' : ''}</span>
            </button>
          </div>

          <div className="nav-section">
            <h3 className="nav-section-title">Analysis</h3>
            <button
              className={`nav-item ${currentTab === 'results' ? 'active' : ''}`}
              onClick={() => setCurrentTab('results')}
              disabled={!conversionCompleted}
              title={conversionCompleted ? "View conversion results" : "Complete conversion first"}
            >
              📊 <span>Results{conversionCompleted ? ' ✓' : ''}</span>
            </button>
            <button
              className={`nav-item ${currentTab === 'visualization' ? 'active' : ''}`}
              onClick={() => setCurrentTab('visualization')}
              disabled={!conversionCompleted}
              title={conversionCompleted ? "Visualize model" : "Complete conversion first"}
            >
              🎨 <span>Visualization{conversionCompleted ? ' ✓' : ''}</span>
            </button>
            <button
              className={`nav-item ${currentTab === 'validation' ? 'active' : ''}`}
              onClick={() => setCurrentTab('validation')}
              disabled={!conversionCompleted}
              title={conversionCompleted ? "View validation results" : "Complete conversion first"}
            >
              ✓ <span>Validation{conversionCompleted ? ' ✓' : ''}</span>
            </button>
          </div>

          <div className="nav-section">
            <h3 className="nav-section-title">Correction</h3>
            <button
              className={`nav-item ${currentTab === 'mapping' ? 'active' : ''}`}
              onClick={() => setCurrentTab('mapping')}
              disabled={!conversionCompleted}
              title={conversionCompleted ? "Edit model mappings" : "Complete conversion first"}
            >
              🔧 <span>Mapping Editor</span>
            </button>
          </div>



          <div className="sidebar-footer">
            <BackendStatus />
            <AIStatus />
          </div>
        </nav>

        {/* Main Content */}
        <div className="main-wrapper">
          <header className="">
            <div className="">
              {/* <h1>🤖 AI-Driven STL to STEP Converter</h1> */}
              {/* <p>Intelligent geometric conversion powered by machine learning</p> */}
            </div>
          </header>

          <main className="App-main">
        {currentTab === 'upload' && (
          <div className="upload-section">
            <FileUpload onFileSelect={handleFileSelect} />
            
            {file && (
              <div className="file-info">
                <p><strong>Selected file:</strong> {file.name}</p>
                <p><strong>Size:</strong> {(file.size / 1024).toFixed(2)} KB</p>
              </div>
            )}

            {error && (
              <div className="error-message">
                ⚠️ {error}
              </div>
            )}

            <button
              className="convert-button"
              onClick={handleConvert}
              disabled={!file || isConverting}
            >
              {isConverting ? 'Converting...' : 'Convert to STEP'}
            </button>
          </div>
        )}

        {currentTab === 'logs' && (
          <div className="logs-section">
            <h2>Conversion Logs</h2>
            <div className="logs-container">
              <TerminalLog isConverting={isConverting} />
              {isConverting && (
                <div className="conversion-status">
                  <div className="loading-spinner"></div>
                  <p>Processing your file... Please wait while the AI analyzes and converts your STL file.</p>
                </div>
              )}
              {conversionCompleted && (
                <div className="conversion-complete">
                  <h3>✅ Conversion Completed!</h3>
                  <p>Your STL file has been successfully converted to STEP format.</p>
                  <p>Click the <strong>Results</strong> tab to view detailed analysis and download your file.</p>
                </div>
              )}
            </div>
          </div>
        )}

        {currentTab === 'results' && conversionData && (
          <div className="results-section">
            <ResultsVisualization data={conversionData} onDownload={handleDownload} />
          </div>
        )}

        {currentTab === 'mapping' && conversionData && (
          <div className="mapping-section">
            <MappingEditor
              stlEntity={{
                type: conversionData.entity_detected,
                features: conversionData.correspondences?.[0]?.features || {}
              }}
              suggestions={conversionData.correspondences || []}
            />
          </div>
        )}

        {currentTab === 'validation' && conversionData && (
          <div className="validation-section">
            <ValidationDashboard
              validationResults={conversionData.validation}
            />
          </div>
        )}

        {currentTab === 'visualization' && conversionData && (
          <div className="visualization-section">
            <div className="viewer-container">
              <h2>Model Visualization</h2>
              <div className="viewer-wrapper">
                {previewUrl ? (
                  <STLViewer url={previewUrl} />
                ) : (
                  <div className="no-preview">
                    <p>No 3D model preview available. Please upload and select a file first.</p>
                  </div>
                )}
                <div className="model-info">
                  <h3>Geometric Properties</h3>
                  <p><strong>Topology:</strong> {conversionData.topology?.vertex_count || 0} vertices, {conversionData.topology?.edge_count || 0} edges, {conversionData.topology?.face_count || 0} faces</p>
                  <p><strong>Segmentation:</strong> {conversionData.segmentation?.length || 0} regions detected</p>
                  <p><strong>Entity Type:</strong> {conversionData.entity_detected || 'Unknown'}</p>
                  <p><strong>AI Confidence:</strong> {Math.round((conversionData.confidence || 0) * 100)}%</p>
                  {conversionData.geometry_metrics && (
                    <>
                      <p><strong>Accuracy:</strong> {Math.round(conversionData.geometry_metrics.accuracy_percent || 0)}%</p>
                      <p><strong>Hausdorff Distance:</strong> {(conversionData.geometry_metrics.hausdorff_distance || 0).toFixed(6)}</p>
                    </>
                  )}
                </div>
              </div>
              <button className="viewer-button" onClick={handleDownloadReport}>
                📊 Download Detailed Report
              </button>
            </div>
          </div>
        )}
          </main>

          <footer className="App-footer">
            <p>Group 16 - Data-Driven Engineering</p>
            <p>Winter Semester 2025/26</p>
          </footer>
        </div>
      </div>
    </div>
  );
}

export default App;
