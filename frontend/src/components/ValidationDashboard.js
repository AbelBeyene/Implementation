import React from 'react';
import './ValidationDashboard.css';

function ValidationDashboard({ validationResults }) {
  if (!validationResults) {
    return <div className="no-data">No validation results available</div>;
  }

  const {
    overall_passed,
    validation_status,
    pass_rate,
    average_confidence,
    total_checks,
    checks_needing_attention,
    failed_checks
  } = validationResults;

  // Use checks_needing_attention as primary source, fallback to failed_checks
  const issueChecks = checks_needing_attention || failed_checks || [];
  const passedChecks = total_checks - issueChecks.length;

  const getStatusColor = (passed) => {
    return passed ? '#4caf50' : '#ff9800';
  };

  return (
    <div className="validation-dashboard">
      <h2>Validation Dashboard</h2>

      <div className="metrics-grid">
        {/* Overall Status */}
        <div className="metric-card">
          <h3>Overall Status</h3>
          <div
            className="status-indicator"
            style={{ backgroundColor: getStatusColor(overall_passed) }}
          >
            {overall_passed ? '✓ PASSED' : '⚠ NEEDS ATTENTION'}
          </div>
          <p className="status-description">{validation_status?.replace('_', ' ').toUpperCase() || 'UNKNOWN'}</p>
        </div>

        {/* Pass Rate */}
        <div className="metric-card">
          <h3>Pass Rate</h3>
          <div className="progress-bar">
            <div
              className="progress-fill"
              style={{ width: `${pass_rate * 100}%` }}
            />
          </div>
          <p className="metric-value">{(pass_rate * 100).toFixed(0)}%</p>
        </div>

        {/* Checks */}
        <div className="metric-card">
          <h3>Validation Checks</h3>
          <p className="metric-value">{passedChecks}/{total_checks}</p>
          <p className="metric-description">Passed/Total</p>
        </div>

        {/* Confidence */}
        <div className="metric-card">
          <h3>Avg Confidence</h3>
          <p className="metric-value">{(average_confidence * 100).toFixed(0)}%</p>
        </div>
      </div>

      {/* Failed Checks */}
      {issueChecks && issueChecks.length > 0 && (
        <div className="failed-section">
          <h3>⚠️ Checks Needing Attention ({issueChecks.length})</h3>
          <div className="checks-list">
            {issueChecks.map((check, idx) => (
              <div key={idx} className="check-detail">
                <div className="check-header">
                  <span className="check-name">{check.metric}</span>
                  <span className="check-status">⚠ Needs Attention</span>
                </div>
                <div className="check-values">
                  <p>Value: <strong>{Number.isFinite(check.value) ? check.value.toFixed(4) : 'N/A'}</strong></p>
                  <p>Threshold: <strong>{Number.isFinite(check.threshold) ? check.threshold.toFixed(4) : 'N/A'}</strong></p>
                </div>
                {check.details && (
                  <div className="check-details">
                    {Object.entries(check.details).map(([key, value]) => (
                      <p key={key}>
                        <strong>{key.replace('_', ' ')}:</strong> {String(value)}
                      </p>
                    ))}
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Passed Checks Summary */}
      {passedChecks > 0 && (
        <div className="passed-summary">
          <p>✓ <strong>{passedChecks} checks passed successfully</strong></p>
          {issueChecks.length > 0 && (
            <p>⚠️ <strong>{issueChecks.length} checks need attention</strong></p>
          )}
        </div>
      )}
    </div>
  );
}

export default ValidationDashboard;
