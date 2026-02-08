import React, { useState } from 'react';
import './MappingEditor.css';

function MappingEditor({ stlEntity, suggestions = [] }) {
  const [selectedMapping, setSelectedMapping] = useState(suggestions[0] || null);
  const [confidence, setConfidence] = useState(selectedMapping?.confidence || 0.5);

  const handleConfidenceChange = (e) => {
    setConfidence(parseFloat(e.target.value));
  };

  const handleSaveMapping = () => {
    if (!selectedMapping) return;

    const mappingData = {
      stl_entity: stlEntity,
      step_entity: selectedMapping.correspondence,
      confidence: confidence,
      user_verified: true
    };

    // Send feedback to backend
    fetch('/api/feedback', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        mapping_id: selectedMapping.id,
        correct_step_type: selectedMapping.correspondence,
        user_id: 'anonymous'
      })
    }).then(() => {
      alert('Mapping saved and system will learn from your correction!');
    }).catch(err => {
      console.error('Failed to save mapping:', err);
    });
  };

  return (
    <div className="mapping-editor">
      <h2>AI-Powered Mapping Editor</h2>

      <div className="editor-grid">
        {/* STL Entity Info */}
        <div className="editor-card">
          <h3>STL Entity</h3>
          <p><strong>Type:</strong> {stlEntity?.type || 'Unknown'}</p>
          {stlEntity?.features && Object.entries(stlEntity.features).slice(0, 5).map(([key, value]) => (
            <p key={key}>
              <strong>{key}:</strong> {typeof value === 'number' ? value.toFixed(3) : value}
            </p>
          ))}
        </div>

        {/* AI Suggestions */}
        <div className="editor-card">
          <h3>AI Suggestions</h3>
          {suggestions.length > 0 ? (
            <div className="suggestions-list">
              {suggestions.slice(0, 5).map((sugg, idx) => (
                <div
                  key={idx}
                  className={`suggestion-item ${selectedMapping === sugg ? 'selected' : ''}`}
                  onClick={() => {
                    setSelectedMapping(sugg);
                    setConfidence(sugg.confidence || 0.5);
                  }}
                >
                  <div className="sugg-left">
                    <p className="sugg-title">{sugg.correspondence || 'Unknown'}</p>
                    {sugg.rationale && <p className="sugg-rationale">{sugg.rationale}</p>}
                  </div>
                  <div className="sugg-right">
                    <span className="confidence-badge">
                      {((sugg.confidence || 0) * 100).toFixed(0)}%
                    </span>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p>No suggestions available</p>
          )}
        </div>
      </div>

      {/* Selected Mapping Details */}
      {selectedMapping && (
        <div className="selected-mapping">
          <h3>Selected Mapping</h3>
          <p><strong>STEP Entity:</strong> {selectedMapping.correspondence}</p>

          <div className="confidence-slider">
            <label>Confidence Score</label>
            <input
              type="range"
              min="0"
              max="1"
              step="0.01"
              value={confidence}
              onChange={handleConfidenceChange}
            />
            <p className="confidence-value">{(confidence * 100).toFixed(0)}%</p>
          </div>

          <button
            className="save-button"
            onClick={handleSaveMapping}
          >
            Save Mapping & Learn
          </button>
        </div>
      )}
    </div>
  );
}

export default MappingEditor;
