import React, { useState, useEffect, useRef } from 'react';
import './TerminalLog.css';

const TerminalLog = ({ addLog, isConverting }) => {
  const [logs, setLogs] = useState([]);
  const [conversionStep, setConversionStep] = useState(0);
  const logsEndRef = useRef(null);

  // Conversion animation steps
  const conversionSteps = [
    '🔄 Initializing STL to STEP conversion...',
    '📐 Analyzing mesh geometry and topology...',
    '🤖 Running AI-powered entity detection...',
    '🔍 Extracting geometric features and properties...',
    '📊 Computing quality metrics and validation...',
    '🧠 Generating surface reconstructions...',
    '⚙️ Building STEP file structure...',
    '🔗 Mapping STL entities to STEP schemas...',
    '✨ Finalizing conversion and validation...'
  ];

  // Add new log entry
  const addLogEntry = (message) => {
    const timestamp = new Date().toLocaleTimeString();
    const logEntry = `[${timestamp}] ${message}`;
    setLogs(prev => [...prev, logEntry]);
    if (addLog) addLog(logEntry);
  };

  // Expose addLogEntry via a ref or context for parent component
  useEffect(() => {
    window.addTerminalLog = addLogEntry;
  }, []);

  useEffect(() => {
    // Only fetch logs once on mount, don't continuously poll
    const fetchLogs = async () => {
      try {
        const response = await fetch('/api/logs');
        if (response.ok) {
          const data = await response.json();
          setLogs(data.logs || []);
        }
      } catch (error) {
        console.error('Error fetching logs:', error);
      }
    };
    fetchLogs();
  }, []);

  useEffect(() => {
    // Auto-scroll to bottom
    logsEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [logs]);

  // Animate conversion steps
  useEffect(() => {
    let interval;
    if (isConverting) {
      // Clear logs when starting new conversion
      setLogs([]);
      setConversionStep(0);
      
      // Add initial conversion start message
      const timestamp = new Date().toLocaleTimeString();
      const initialLog = `[${timestamp}] 🚀 STL to STEP conversion started...`;
      setLogs([initialLog]);
      
      interval = setInterval(() => {
        setConversionStep(prev => {
          const nextStep = (prev + 1) % conversionSteps.length;
          // Add the step as a log entry
          const timestamp = new Date().toLocaleTimeString();
          const logEntry = `[${timestamp}] ${conversionSteps[nextStep]}`;
          setLogs(prevLogs => [...prevLogs, logEntry]);
          return nextStep;
        });
      }, 1500); // Change step every 1.5 seconds
    } else {
      setConversionStep(0);
    }
    return () => {
      if (interval) clearInterval(interval);
    };
  }, [isConverting]);

  return (
    <div className="terminal-log">
      <div className="terminal-header">
        <span className="terminal-title">Backend Activity Log</span>
        <span className="terminal-status">LIVE</span>
      </div>
      <div className="terminal-content">
        {logs.length === 0 && !isConverting ? (
          <div className="log-line">Waiting for activity...</div>
        ) : (
          logs.map((log, index) => (
            <div key={index} className="log-line">{log}</div>
          ))
        )}
        {isConverting && (
          <div className="conversion-progress">
            <div className="progress-indicator">
              <span className="spinner">⚡</span>
              <span className="progress-text">Processing conversion...</span>
            </div>
          </div>
        )}
        <div ref={logsEndRef} />
      </div>
    </div>
  );
};

export default TerminalLog;
