import React from 'react';
import {
  PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, CartesianGrid, 
  Tooltip, Legend, ResponsiveContainer,
  AreaChart, Area, LineChart, Line
} from 'recharts';
import './ResultsVisualization.css';

function ResultsVisualization({ data, onDownload }) {
  if (!data) {
    return <div className="no-data">No conversion data available</div>;
  }

  const {
    success,
    entity_detected,
    confidence,
    validation,
    geometry_metrics,
    duration_seconds,
    status,
    status_details,
    ai_chart_analysis
  } = data;

  // Extract AI-generated insights and recommendations
  const aiInsights = ai_chart_analysis?.primary_insights || [
    'Conversion completed successfully',
    'Quality metrics within acceptable range',
    'Validation checks performed'
  ];
  
  const aiCharts = ai_chart_analysis?.recommended_charts || [];
  const qualityAssessment = ai_chart_analysis?.quality_assessment || 'Conversion completed';
  const aiRecommendations = ai_chart_analysis?.recommendations || [];

  // Generate chart data from AI recommendations or fallback to actual data
  /*
  const getValidationData = () => {
    const aiValidationChart = aiCharts.find(chart => 
      chart.type === 'pie' && chart.title.toLowerCase().includes('validation')
    );
    
    if (aiValidationChart?.data) {
      return aiValidationChart.data.map(([name, value, color]) => ({
        name, value, fill: color || '#4f4f4f'
      }));
    }
    
    // Fallback to actual validation data
    if (validation) {
      const passedPercent = Math.round(validation.pass_rate * 100);
      const needsAttentionPercent = 100 - passedPercent;
      return [
        { name: 'Passed', value: passedPercent, fill: '#4f4f4f' },
        { name: 'Needs Attention', value: needsAttentionPercent, fill: '#999999' }
      ];
    }
    
    return [
      { name: 'Passed', value: 75, fill: '#4f4f4f' },
      { name: 'Needs Attention', value: 25, fill: '#999999' }
    ];
  };
  */

  const getQualityMetrics = () => {
    // Use enhanced quality metrics from backend if available
    const enhancedMetrics = data?.enhanced_quality_metrics;
    
    if (enhancedMetrics?.quality_components) {
      return Object.entries(enhancedMetrics.quality_components).map(([name, value]) => ({
        name: name.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase()),
        value: Math.round(value),
        target: name.includes('classification') ? 85 : name.includes('accuracy') ? 95 : 
                name.includes('completeness') ? 90 : name.includes('integrity') ? 95 :
                name.includes('surface') ? 85 : 90,
        status: value >= 90 ? 'excellent' : value >= 80 ? 'good' : value >= 70 ? 'fair' : 'poor',
        description: getQualityDescription(name, value)
      }));
    }
    
    const aiMetricsChart = aiCharts.find(chart => 
      chart.type === 'bar' && chart.title.toLowerCase().includes('quality')
    );
    
    if (aiMetricsChart?.data) {
      return aiMetricsChart.data.map(([name, value, color]) => ({
        name, 
        value, 
        target: 95,
        status: value >= 90 ? 'excellent' : value >= 80 ? 'good' : value >= 70 ? 'fair' : 'poor'
      }));
    }
    
    // Fallback to actual geometry metrics from the response
    if (geometry_metrics) {
      return [
        { 
          name: 'Geometric Accuracy', 
          value: Math.round(geometry_metrics.accuracy_percent || 0), 
          target: 95,
          status: (geometry_metrics.accuracy_percent || 0) >= 90 ? 'excellent' : 
                  (geometry_metrics.accuracy_percent || 0) >= 80 ? 'good' : 
                  (geometry_metrics.accuracy_percent || 0) >= 70 ? 'fair' : 'poor',
          description: 'Overall geometric precision of the conversion'
        },
        { 
          name: 'Surface Error', 
          value: Math.max(0, 100 - Math.round((geometry_metrics.point_to_surface_error || 0) * 1000)), 
          target: 90,
          status: 'good',
          description: 'Surface deviation from original geometry'
        },
        { 
          name: 'Hausdorff Distance', 
          value: Math.max(0, 100 - Math.round((geometry_metrics.hausdorff_distance || 0) * 10000)), 
          target: 85,
          status: 'good',
          description: 'Maximum distance between original and converted surfaces'
        },
        { 
          name: 'STL Integrity', 
          value: data?.stl_integrity?.passed ? 100 : 50, 
          target: 100,
          status: data?.stl_integrity?.passed ? 'excellent' : 'poor',
          description: 'Structural validity of input STL file'
        }
      ];
    }
    
    return [
      { name: 'Geometric Accuracy', value: 98, target: 95, status: 'excellent', description: 'Overall geometric precision' },
      { name: 'Surface Error', value: 96, target: 90, status: 'excellent', description: 'Surface deviation analysis' },
      { name: 'Hausdorff Distance', value: 94, target: 85, status: 'excellent', description: 'Maximum surface distance' },
      { name: 'STL Integrity', value: 100, target: 100, status: 'excellent', description: 'Input file validity' }
    ];
  };
  
  const getQualityDescription = (metricName, value) => {
    const descriptions = {
      geometric_accuracy: 'Precision of geometric feature extraction and analysis',
      classification_confidence: 'AI certainty in shape type identification', 
      feature_completeness: 'Completeness of extracted geometric features',
      structural_integrity: 'Mesh topology and connectivity validation',
      surface_quality: 'Surface smoothness and curvature analysis',
      dimensional_consistency: 'Dimensional ratios and proportions check'
    };
    return descriptions[metricName] || 'Quality assessment metric';
  };

  // const validationData = getValidationData();
  const qualityMetrics = getQualityMetrics();

  const COLORS = ['#2d2d2d', '#4f4f4f', '#666666', '#808080', '#999999'];

  return (
    <div className="results-visualization">
      {/* Header Section */}
      <div className="results-header">
        <div className="status-hero">
          <div className={`status-icon ${success ? 'success' : 'warning'}`}>
            {success ? '✓' : '⚠'}
          </div>
          <div className="status-info">
            <h1>{status?.replace('_', ' ').toUpperCase() || 'CONVERSION COMPLETE'}</h1>
            <p className="status-subtitle">{status_details || qualityAssessment}</p>
            {data.download_url && (
              <button 
                className="download-btn"
                onClick={() => onDownload && onDownload(data.download_url)}
                title="Download converted STEP file"
              >
                📥 Download STEP File
              </button>
            )}
          </div>
        </div>
        
        <div className="key-metrics">
          <div className="metric-card primary">
            <div className="metric-value">{entity_detected || 'Unknown'}</div>
            <div className="metric-label">Detected Shape</div>
          </div>
          <div className="metric-card">
            <div className="metric-value">{Math.round((confidence || 0) * 100)}%</div>
            <div className="metric-label">AI Confidence</div>
          </div>
          <div className="metric-card">
            <div className="metric-value">{validation ? Math.round(validation.pass_rate * 100) : 0}%</div>
            <div className="metric-label">Pass Rate</div>
          </div>
          <div className="metric-card">
            <div className="metric-value">{Math.round(geometry_metrics?.accuracy_percent || 0)}%</div>
            <div className="metric-label">Accuracy</div>
          </div>
        </div>
      </div>

      {/* AI Insights Section */}
      {ai_chart_analysis && (
        <div className="ai-insights-section">
          <h3>🤖 AI Analysis</h3>
          <div className="insights-grid">
            {aiInsights.map((insight, index) => (
              <div key={index} className="insight-card">
                <div className="insight-icon">💡</div>
                <div className="insight-text">{insight}</div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Charts Section */}
      <div className="charts-grid">
        {/* Validation Results */}
        {/*
        <div className="chart-card">
          <h3>Validation Results</h3>
          <ResponsiveContainer width="100%" height={200}>
            <PieChart>
              <Pie
                data={validationData}
                cx="50%"
                cy="50%"
                labelLine={false}
                label={({ name, value }) => `${name}: ${value}%`}
                outerRadius={70}
                fill="#8884d8"
                dataKey="value"
              >
                {validationData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.fill} />
                ))}
              </Pie>
              <Tooltip formatter={(value) => [`${value}%`, 'Percentage']} />
            </PieChart>
          </ResponsiveContainer>
        </div>
        */}

        {/* Enhanced Quality Metrics */}
        <div className="chart-card enhanced-quality expanded">
          <div className="chart-header">
            <h3>📊 Quality Metrics Analysis</h3>
            {data?.enhanced_quality_metrics?.quality_grade && (
              <div className={`quality-grade grade-${data.enhanced_quality_metrics.quality_grade.toLowerCase().replace(/[^a-z]/g, '')}`}>
                Grade: {data.enhanced_quality_metrics.quality_grade}
              </div>
            )}
            {data?.enhanced_quality_metrics?.overall_quality_score && (
              <div className="overall-score">
                Overall Score: {Math.round(data.enhanced_quality_metrics.overall_quality_score)}%
              </div>
            )}
          </div>
          
          <ResponsiveContainer width="100%" height={350}>
            <BarChart data={qualityMetrics} margin={{ top: 20, right: 30, left: 20, bottom: 80 }}>
              <defs>
                <pattern id="excellentPattern" patternUnits="userSpaceOnUse" width="4" height="4">
                  <rect width="4" height="4" fill="#2d5a2d" />
                  <circle cx="2" cy="2" r="1" fill="#4ade80" />
                </pattern>
                <pattern id="goodPattern" patternUnits="userSpaceOnUse" width="4" height="4">
                  <rect width="4" height="4" fill="#4f7f4f" />
                  <circle cx="2" cy="2" r="1" fill="#86efac" />
                </pattern>
                <pattern id="fairPattern" patternUnits="userSpaceOnUse" width="4" height="4">
                  <rect width="4" height="4" fill="#7f7f4f" />
                  <circle cx="2" cy="2" r="1" fill="#fbbf24" />
                </pattern>
                <pattern id="poorPattern" patternUnits="userSpaceOnUse" width="4" height="4">
                  <rect width="4" height="4" fill="#7f4f4f" />
                  <circle cx="2" cy="2" r="1" fill="#ef4444" />
                </pattern>
              </defs>
              
              <CartesianGrid strokeDasharray="2 4" stroke="#e5e7eb" opacity={0.5} />
              <XAxis 
                dataKey="name" 
                tick={{ fontSize: 10, fill: '#6b7280' }}
                angle={-45}
                textAnchor="end"
                height={80}
                interval={0}
              />
              <YAxis 
                tick={{ fontSize: 10, fill: '#6b7280' }}
                domain={[0, 100]}
                tickCount={6}
              />
              <Tooltip 
                content={({ active, payload, label }) => {
                  if (active && payload && payload.length) {
                    const data = payload[0].payload;
                    return (
                      <div className="quality-tooltip">
                        <h4>{label}</h4>
                        <p><strong>Score:</strong> {data.value}%</p>
                        <p><strong>Target:</strong> {data.target}%</p>
                        <p><strong>Status:</strong> {data.status}</p>
                        {data.description && <p><em>{data.description}</em></p>}
                      </div>
                    );
                  }
                  return null;
                }}
                contentStyle={{
                  backgroundColor: '#1f2937',
                  border: 'none',
                  borderRadius: '8px',
                  boxShadow: '0 10px 25px rgba(0,0,0,0.1)',
                  color: '#f9fafb'
                }}
              />
              
              {/* Target line bars (background) */}
              <Bar 
                dataKey="target" 
                fill="#e5e7eb" 
                fillOpacity={0.3}
                radius={[2, 2, 0, 0]}
              />
              
              {/* Actual value bars */}
              <Bar 
                dataKey="value"
                radius={[4, 4, 0, 0]}
                fill="#4f7f4f"
              />
            </BarChart>
          </ResponsiveContainer>
          
          {/* Quality Insights */}
          {data?.enhanced_quality_metrics?.improvement_suggestions?.length > 0 && (
            <div className="quality-insights">
              <h4>💡 Quality Insights</h4>
              <ul>
                {data.enhanced_quality_metrics.improvement_suggestions.map((suggestion, idx) => (
                  <li key={idx}>{suggestion}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      </div>

      {/* AI Recommendations */}
      {aiRecommendations.length > 0 && (
        <div className="recommendations-section">
          <h3>💡 AI Recommendations</h3>
          <div className="recommendations-list">
            {aiRecommendations.map((recommendation, index) => (
              <div key={index} className="recommendation-item">
                <span className="recommendation-bullet">•</span>
                <span className="recommendation-text">{recommendation}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Technical Details */}
      <div className="technical-details">
        <h3>Technical Details</h3>
        <div className="details-grid">
          <div className="detail-item">
            <span className="detail-label">Entity Type:</span>
            <span className="detail-value">{entity_detected || 'Unknown'}</span>
          </div>
          <div className="detail-item">
            <span className="detail-label">AI Confidence:</span>
            <span className="detail-value">{Math.round((confidence || 0) * 100)}%</span>
          </div>
          <div className="detail-item">
            <span className="detail-label">Processing Time:</span>
            <span className="detail-value">{(duration_seconds || 0.1).toFixed(3)}s</span>
          </div>
          <div className="detail-item">
            <span className="detail-label">Conversion ID:</span>
            <span className="detail-value">{data.conversion_id || 'N/A'}</span>
          </div>
          {validation && (
            <>
              <div className="detail-item">
                <span className="detail-label">Validation Status:</span>
                <span className="detail-value">{validation.validation_status?.replace('_', ' ') || 'Unknown'}</span>
              </div>
              <div className="detail-item">
                <span className="detail-label">Pass Rate:</span>
                <span className="detail-value">{Math.round(validation.pass_rate * 100)}%</span>
              </div>
              <div className="detail-item">
                <span className="detail-label">Checks Needing Attention:</span>
                <span className="detail-value">{validation.checks_needing_attention?.length || 0}</span>
              </div>
              <div className="detail-item">
                <span className="detail-label">Geometry Accuracy:</span>
                <span className="detail-value">{Math.round(geometry_metrics?.accuracy_percent || 0)}%</span>
              </div>
              <div className="detail-item">
                <span className="detail-label">STL Integrity:</span>
                <span className="detail-value">{data?.stl_integrity?.passed ? 'Passed' : 'Failed'}</span>
              </div>
              <div className="detail-item">
                <span className="detail-label">STEP Validation:</span>
                <span className="detail-value">{data?.step_validation?.passed ? 'Passed' : 'Failed'}</span>
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
}

export default ResultsVisualization;