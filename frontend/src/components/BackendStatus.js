import React, { useState, useEffect } from 'react';
import './BackendStatus.css';

const BackendStatus = () => {
  const [status, setStatus] = useState('checking'); // 'checking', 'online', 'offline'

  const checkStatus = async () => {
    try {
      const response = await fetch('/api/health');
      if (response.ok) {
        setStatus('online');
      } else {
        setStatus('offline');
      }
    } catch (error) {
      setStatus('offline');
    }
  };

  useEffect(() => {
    checkStatus();
    const interval = setInterval(checkStatus, 30000); // Check every 30 seconds
    return () => clearInterval(interval);
  }, []);

  return (
    <div className={`backend-status ${status}`}>
      <span className="status-dot"></span>
      <span className="status-text">
        {status === 'checking' && 'Checking Backend...'}
        {status === 'online' && 'Backend Online'}
        {status === 'offline' && 'Backend Offline'}
      </span>
    </div>
  );
};

export default BackendStatus;
