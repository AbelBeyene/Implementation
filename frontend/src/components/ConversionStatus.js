import React from 'react';
import './ConversionStatus.css';

function ConversionStatus({ data, onDownload }) {
  if (!data) {
    return <div>No conversion data available</div>;
  }

  const {
    success,
    entity_detected,
    confidence,
    correspondences,
    validation,
    segmentation,
    reconstructed_surfaces,
    topology,
    download_url
  } = data;

  return (
    <div className="conversion-status">
      <div className="status-header">
        <h2>Conversion Results</h2>
        <div className={`status-badge ${success ? 'success' : 'failed'}`}>
          {success ? '✓ Success' : '⚠ Needs Attention'}
        </div>
      </div>

      <div className="status-grid">
        <div className="status-card">
          <h3>Detected Entity</h3>
          <p className="entity-type">{entity_detected}</p>
          <p className="confidence">
            Confidence: <strong>{(confidence * 100).toFixed(1)}%</strong>
          </p>
        </div>

        {validation && (
          <div className="status-card">
            <h3>Validation</h3>
            <p>Pass Rate: <strong>{(validation.pass_rate * 100).toFixed(0)}%</strong></p>
            <p>Checks: <strong>{validation.total_checks}</strong></p>
            <p>Avg Confidence: <strong>{(validation.average_confidence * 100).toFixed(0)}%</strong></p>
          </div>
        )}
      </div>

      {correspondences && correspondences.length > 0 && (
        <div className="correspondences-section">
          <h3>Top Correspondences</h3>
          <div className="correspondences-list">
            {correspondences.slice(0, 3).map((corr, idx) => (
              <div key={idx} className="correspondence-item">
                <div className="corr-info">
                  <p><strong>{corr.correspondence}</strong></p>
                  <p className="rationale">{corr.rationale}</p>
                </div>
                <div className="corr-confidence">
                  <span className="confidence-badge">{(corr.confidence * 100).toFixed(0)}%</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {segmentation && segmentation.length > 0 && (
        <div className="correspondences-section">
          <h3>Mesh Segmentation</h3>
          <div className="correspondences-list">
            {segmentation.map((region) => (
              <div key={region.region_id} className="correspondence-item">
                <div className="corr-info">
                  <p><strong>Region {region.region_id}</strong></p>
                  <p className="rationale">Type: {region.type}</p>
                  <p className="rationale">Faces: {region.face_count}</p>
                </div>
                <div className="corr-confidence">
                  <span className="confidence-badge">
                    {(region.confidence * 100).toFixed(0)}%
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {reconstructed_surfaces && reconstructed_surfaces.length > 0 && (
        <div className="correspondences-section">
          <h3>Reconstructed Surfaces</h3>
          <div className="correspondences-list">
            {reconstructed_surfaces.map((surface, idx) => (
              <div key={`${surface.region_id}-${idx}`} className="correspondence-item">
                <div className="corr-info">
                  <p><strong>Region {surface.region_id}</strong></p>
                  <p className="rationale">Surface: {surface.surface_type}</p>
                </div>
                <div className="corr-confidence">
                  <span className="confidence-badge">✓</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {topology && (
        <div className="status-card" style={{ marginTop: '1.5rem' }}>
          <h3>Topology</h3>
          <p>Vertices: <strong>{topology.vertex_count}</strong></p>
          <p>Edges: <strong>{topology.edge_count}</strong></p>
          <p>Faces: <strong>{topology.face_count}</strong></p>
          <p>Shells: <strong>{topology.shell_count}</strong></p>
        </div>
      )}

      {validation?.failed_checks && validation.failed_checks.length > 0 && (
        <div className="failed-checks">
          <h3>⚠️ Failed Validation Checks</h3>
          {validation.failed_checks.map((check, idx) => (
            <div key={idx} className="check-item">
              <p><strong>{check.metric}</strong></p>
              <p>Value: {check.value.toFixed(4)} | Threshold: {check.threshold.toFixed(4)}</p>
            </div>
          ))}
        </div>
      )}

      {success && download_url && (
        <button
          className="download-button"
          onClick={() => onDownload(download_url)}
        >
          ⬇️ Download STEP File
        </button>
      )}
    </div>
  );
}

export default ConversionStatus;
