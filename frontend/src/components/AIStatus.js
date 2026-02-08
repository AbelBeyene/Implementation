import React, { useState, useEffect } from 'react';
import './AIStatus.css';

const AIStatus = () => {
  const [status, setStatus] = useState('checking'); // 'checking', 'online', 'offline'
  const [model, setModel] = useState('');
  const [clickCount, setClickCount] = useState(0);
  const [showChatModal, setShowChatModal] = useState(false);
  const [chatMessage, setChatMessage] = useState('');
  const [chatResponse, setChatResponse] = useState('');
  const [isSending, setIsSending] = useState(false);

  const checkAIStatus = async () => {
    try {
      const response = await fetch('/api/ai-status');
      if (response.ok) {
        const data = await response.json();
        setStatus(data.status === 'online' ? 'online' : 'offline');
        setModel(data.model || 'AI Gateway');
      } else {
        setStatus('offline');
      }
    } catch (error) {
      setStatus('offline');
    }
  };

  useEffect(() => {
    checkAIStatus();
    const interval = setInterval(checkAIStatus, 30000); // Check every 30 seconds
    return () => clearInterval(interval);
  }, []);

  const handleClick = () => {
    const newCount = clickCount + 1;
    setClickCount(newCount);
    
    if (newCount >= 3) {
      setShowChatModal(true);
      setClickCount(0); // Reset counter
    }
    
    // Reset counter after 2 seconds if not clicked 3 times
    setTimeout(() => {
      setClickCount(0);
    }, 2000);
  };

  const handleSendMessage = async () => {
    if (!chatMessage.trim()) return;
    
    setIsSending(true);
    setChatResponse('');
    
    try {
      const response = await fetch('/api/ai-chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ message: chatMessage }),
      });
      
      if (response.ok) {
        const data = await response.json();
        setChatResponse(`✓ AI Response: ${data.response}`);
      } else {
        const error = await response.json();
        setChatResponse(`✗ Error: ${error.detail || 'AI is offline'}`);
      }
    } catch (error) {
      setChatResponse(`✗ Connection Error: ${error.message}`);
    } finally {
      setIsSending(false);
    }
  };

  const handleCloseModal = () => {
    setShowChatModal(false);
    setChatMessage('');
    setChatResponse('');
  };

  return (
    <>
      <div className={`ai-status ${status}`} onClick={handleClick} style={{ cursor: 'pointer' }}>
        <span className="status-dot"></span>
        <span className="status-text">
          {status === 'checking' && 'Checking AI...'}
          {status === 'online' && `AI Online${model ? ` (${model})` : ''}`}
          {status === 'offline' && 'AI Offline'}
        </span>
      </div>

      {showChatModal && (
        <div className="chat-modal-overlay" onClick={handleCloseModal}>
          <div className="chat-modal" onClick={(e) => e.stopPropagation()}>
            <div className="chat-modal-header">
              <h3>Test AI Connection</h3>
              <button className="close-btn" onClick={handleCloseModal}>×</button>
            </div>
            <div className="chat-modal-body">
              <p className="chat-info">Send a message to test if the AI is responding:</p>
              <textarea
                className="chat-input"
                value={chatMessage}
                onChange={(e) => setChatMessage(e.target.value)}
                placeholder="Type your message here..."
                rows={4}
              />
              <button 
                className="send-btn" 
                onClick={handleSendMessage}
                disabled={isSending || !chatMessage.trim()}
              >
                {isSending ? 'Sending...' : 'Send Message'}
              </button>
              {chatResponse && (
                <div className={`chat-response ${chatResponse.startsWith('✓') ? 'success' : 'error'}`}>
                  {chatResponse}
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </>
  );
};

export default AIStatus;
