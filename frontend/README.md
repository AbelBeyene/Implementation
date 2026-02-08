# Frontend Documentation

## 📋 Overview

React-based web interface for the AI-driven STL to STEP converter. Provides user-friendly UI for file upload, conversion, mapping review, and validation analysis.

## 🏗️ Architecture

### Component Structure

```
App.js (Main Container)
├── FileUpload.js (Upload & File Selection)
├── ConversionStatus.js (Results Display)
├── MappingEditor.js (Mapping Review & Correction)
└── ValidationDashboard.js (Validation Results)
```

### Data Flow

1. User uploads STL file → FileUpload validates
2. Frontend sends to backend → `/api/convert`
3. Backend returns conversion data
4. Results displayed in ConversionStatus
5. User reviews/corrects in MappingEditor
6. Feedback sent to `/api/feedback`
7. System learns and improves

## 🚀 Getting Started

### Prerequisites

- Node.js 16+
- npm 7+

### Installation

```bash
# Navigate to frontend
cd frontend/

# Install dependencies
npm install

# Start development server
npm start
```

App will open at `http://localhost:3000`

### Build for Production

```bash
# Build optimized bundle
npm run build

# Output directory: frontend/build/
# Ready for deployment
```

## 📁 Project Structure

```
frontend/
├── public/
│   └── index.html           # Main HTML file
├── src/
│   ├── components/
│   │   ├── FileUpload.js    # Upload component
│   │   ├── FileUpload.css
│   │   ├── ConversionStatus.js
│   │   ├── ConversionStatus.css
│   │   ├── MappingEditor.js
│   │   ├── MappingEditor.css
│   │   ├── ValidationDashboard.js
│   │   └── ValidationDashboard.css
│   ├── App.js              # Main app component
│   ├── App.css
│   ├── index.js            # React entry point
│   └── index.css           # Global styles
├── package.json
└── README.md
```

## 🎨 Components

### FileUpload Component

**File**: `components/FileUpload.js`

**Purpose**: Handle file selection with drag-and-drop

**Features**:
- Drag-and-drop support
- File validation (extension, size)
- Visual feedback
- Error messages

**Props**:
```javascript
<FileUpload 
  onFileSelect={handleFileSelect}  // (File) => void
/>
```

**Usage**:
```javascript
const [file, setFile] = useState(null);

const handleFileSelect = (selectedFile) => {
  setFile(selectedFile);
};

<FileUpload onFileSelect={handleFileSelect} />
```

### ConversionStatus Component

**File**: `components/ConversionStatus.js`

**Purpose**: Display conversion results and statistics

**Features**:
- Success/failure indicator
- Entity detection with confidence
- Validation results summary
- Top correspondences list
- Download button
- Failed checks listing

**Props**:
```javascript
<ConversionStatus
  data={conversionData}  // Conversion result object
  onDownload={handleDownload}  // (url) => void
/>
```

**Data Structure**:
```javascript
{
  success: boolean,
  entity_detected: string,
  confidence: number,
  correspondences: Array,
  validation: {
    overall_passed: boolean,
    pass_rate: number,
    average_confidence: number,
    total_checks: number,
    failed_checks: Array
  },
  download_url: string
}
```

### MappingEditor Component

**File**: `components/MappingEditor.js`

**Purpose**: Review and correct AI-suggested mappings

**Features**:
- Display STL entity information
- Show AI suggestions with confidence scores
- Select preferred mapping
- Adjust confidence slider
- Save corrections for learning

**Props**:
```javascript
<MappingEditor
  stlEntity={entity}  // { type, features }
  suggestions={suggestions}  // Array of correspondence objects
/>
```

**Usage Example**:
```javascript
const [selectedMapping, setSelectedMapping] = useState(null);

const handleMapSelect = (mapping) => {
  setSelectedMapping(mapping);
};

<MappingEditor
  stlEntity={{
    type: 'CYLINDER',
    features: {...}
  }}
  suggestions={[
    {
      correspondence: 'CYLINDER->CYLINDRICAL_SURFACE',
      confidence: 0.85,
      rationale: 'High symmetry detected'
    },
    ...
  ]}
/>
```

### ValidationDashboard Component

**File**: `components/ValidationDashboard.js`

**Purpose**: Display validation results and metrics

**Features**:
- Overall validation status
- Pass rate visualization
- Failed checks listing
- Detailed check information
- Color-coded indicators

**Props**:
```javascript
<ValidationDashboard
  validationResults={validationData}  // Validation object
/>
```

**Data Structure**:
```javascript
{
  overall_passed: boolean,
  pass_rate: number,
  average_confidence: number,
  total_checks: number,
  failed_checks: Array  // { metric, value, threshold, details }
}
```

## 🎯 Main App Component

**File**: `App.js`

**Purpose**: Main application container and state management

**State**:
- `currentTab`: Active tab ('upload', 'results', 'mapping', 'validation')
- `file`: Selected STL file
- `conversionData`: Results from backend conversion
- `isConverting`: Loading state
- `error`: Error messages

**Tabs**:
1. **Upload & Convert**: File selection and conversion
2. **Results**: Conversion results summary
3. **Mapping Editor**: Review and correct mappings
4. **Validation**: Detailed validation metrics

**Key Methods**:
```javascript
handleFileSelect(file)    // Update selected file
handleConvert()           // Call /api/convert endpoint
handleDownload(url)       // Download converted file
handleTabChange(tab)      // Switch tab
```

## 🔌 API Integration

### Backend Connection

Frontend connects to backend via proxy (defined in `package.json`):
```json
{
  "proxy": "http://localhost:8000"
}
```

### API Calls

#### Convert STL
```javascript
const formData = new FormData();
formData.append('file', file);

const response = await fetch('/api/convert', {
  method: 'POST',
  body: formData
});

const data = await response.json();
```

#### Suggest Correspondences
```javascript
const response = await fetch('/api/suggest-correspondence', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    stl_entity: { type, features },
    step_schemas: schemas
  })
});
```

#### Submit Feedback
```javascript
const response = await fetch('/api/feedback', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    mapping_id: mappingId,
    correct_step_type: correctType,
    user_id: 'user123'
  })
});
```

## 🎨 Styling

### Global Styles

**File**: `index.css`

Base styles for all components:
- Font family: System fonts
- Colors: Gradient purples
- Reset margins/padding

### Component Styles

Each component has corresponding `.css` file:
- **FileUpload.css**: Upload zone styling
- **ConversionStatus.css**: Results display
- **MappingEditor.css**: Editor interface
- **ValidationDashboard.css**: Metrics display
- **App.css**: Main layout

### Color Scheme

```
Primary: #667eea (Purple)
Secondary: #764ba2 (Dark Purple)
Success: #4caf50 (Green)
Error: #f44336 (Red)
Warning: #ff9800 (Orange)
Background: #f5f5f5 (Light Gray)
```

### Responsive Design

- **Mobile**: Single column layout
- **Tablet**: 2-column grid
- **Desktop**: Full responsive grid

## 🚀 Running the App

### Development

```bash
npm start
```

- Runs on `http://localhost:3000`
- Hot reloads on file changes
- Proxy to `http://localhost:8000`

### Production Build

```bash
npm run build
```

Creates optimized build in `frontend/build/`:
- Minified JavaScript/CSS
- Code splitting
- Ready for deployment

### Testing

```bash
npm test
```

Launches test runner (if tests configured).

## 🌐 Deployment

### Standalone (React App)

1. Build the app:
   ```bash
   npm run build
   ```

2. Serve with Node:
   ```bash
   npm install -g serve
   serve -s build -l 3000
   ```

3. Or serve with nginx:
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;
       
       location / {
           root /path/to/build;
           try_files $uri /index.html;
       }
   }
   ```

### With Backend (Single Server)

1. Build React:
   ```bash
   npm run build
   ```

2. Copy to backend:
   ```bash
   cp -r build/* ../backend/static/
   ```

3. Backend serves static files:
   ```python
   from fastapi.staticfiles import StaticFiles
   app.mount('/', StaticFiles(directory='static', html=True))
   ```

## 🐛 Debugging

### Check Backend Connection

```javascript
fetch('http://localhost:8000/')
  .then(res => res.json())
  .then(data => console.log(data))
  .catch(err => console.error('Backend unreachable:', err))
```

### Browser DevTools

- **Console**: Check for errors
- **Network**: Monitor API calls
- **Application**: Check local storage/cookies
- **Performance**: Monitor load times

### Common Issues

| Issue | Solution |
|-------|----------|
| Backend unreachable | Check proxy in package.json, ensure backend running on 8000 |
| CORS errors | Check CORS middleware in FastAPI |
| Slow loading | Check network tab, optimize images/assets |
| State not updating | Verify React state hooks usage |

## 📊 Performance Optimization

### Bundle Size
```bash
npm run build --stats
```

Analyze and optimize:
- Code splitting by route
- Lazy loading components
- Remove unused dependencies

### Runtime Performance
- Use React.memo for components
- Implement virtual lists for large data
- Debounce API calls
- Cache API responses

## 🔒 Security

- No sensitive data stored locally
- Input validation on file upload
- HTTPS recommended in production
- CORS configured for backend

## 📚 Dependencies

See `package.json` for full list:
- **react**: UI framework
- **react-dom**: DOM rendering
- **axios**: HTTP requests (optional, using fetch instead)

## 🎓 Learning Resources

- [React Documentation](https://react.dev)
- [React Hooks](https://react.dev/reference/react)
- [Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API)
- [CSS Grid](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_Grid_Layout)

## 🚀 Future Enhancements

- [ ] 3D mesh visualization with Three.js
- [ ] Real-time processing updates
- [ ] Batch file conversion
- [ ] Advanced filtering in results
- [ ] Mapping history/undo
- [ ] Dark mode support
- [ ] Mobile app version
- [ ] WebSocket for live updates

---

**Last Updated**: February 7, 2026
