# Requirements Coverage Matrix

This document maps each requirement to current implementation status and the relevant components.

**Legend**
- ✅ Implemented
- 🟡 Partial / Placeholder
- 🔴 Not Implemented Yet

## Functional Requirements

| ID | Requirement | Status | Evidence / Notes |
|---|---|---|---|
| REQ-01 | Accept STL files as input | ✅ | `backend/main.py` `/api/convert` accepts `UploadFile` (STL). `frontend/src/components/FileUpload.js` enforces `.stl` and size. |
| REQ-02 | Validate STL integrity & mesh quality | 🟡 | Basic watertightness + normal consistency checks in `backend/main.py` `validate_stl`; extend with robust STL parsing. |
| REQ-03 | User-set conversion parameters | 🟡 | `validation_mode`, `accuracy`, `sensitivity`, `tolerance` added to `/api/convert` and UI controls in `frontend/src/App.js`. |
| REQ-04 | Segment mesh into geometric regions | 🟡 | Basic segmentation stub in `backend/main.py` `segment_mesh`; returns planar/cylindrical/free-form. |
| REQ-05 | Reconstruct parametric surfaces (NURBS/B-splines) | 🟡 | Placeholder reconstruction in `reconstruct_surfaces`; needs real fitting. |
| REQ-06 | Infer topology (edges/faces/shells) | 🟡 | Basic topology info in `infer_topology`; needs robust inference. |
| REQ-07 | Generate valid STEP (ISO 10303) | 🟡 | Basic STEP file writer in `backend/main.py` (`build_step_content`, `write_step_file`). |
| REQ-08 | Compute geometric accuracy metrics (Hausdorff, point-to-surface) | 🟡 | Metrics computed in `compute_geometry_metrics` and returned in `/api/convert`. |
| REQ-09 | Validate STEP syntax/structure | 🟡 | Basic token validation in `validate_step_content`; extend with full schema validation. |
| REQ-10 | Side-by-side visualization STL vs STEP | 🟡 | Placeholder 3D viewer in `/visualization` tab and `/api/report/{id}` endpoint returns topology/metrics. |
| REQ-11 | Interactive correction of misidentified features | ✅ | `frontend/src/components/MappingEditor.js` + `/api/feedback`. |
| REQ-12 | Detailed conversion report with quality scores | 🟡 | `/api/report/{conversion_id}` returns full metrics; add PDF export and detailed breakdown. |
| REQ-13 | Batch processing for multiple STL files | 🟡 | UI batch tab + `/api/batch-convert` endpoint processes multiple files sequentially. |
| REQ-14 | Log conversion steps/errors | 🟡 | Logging configured in `backend/main.py`; logs to `conversion.log` + stdout. |
| REQ-15 | API for integration | ✅ | FastAPI endpoints in `backend/main.py`. |

## Non-Functional Requirements

| ID | Requirement | Status | Evidence / Notes |
|---|---|---|---|
| REQ-16 | Conversion time < 10 minutes | 🟡 | Not measured; add timing metrics + fail-fast checks. |
| REQ-17 | Geometric accuracy ≤3% for primitives | 🔴 | Needs metrics + evaluation dataset. |
| REQ-18 | Web UI responsive | ✅ | CSS responsive layout in `frontend/src/App.css` and component styles. |
| REQ-19 | Handle STL up to 50 MB | ✅ | Frontend validates size; backend uses streaming upload. |
| REQ-20 | Data privacy, no permanent storage | 🟡 | TTL cleanup added in `backend/main.py` (`FILE_TTL_SECONDS`); consider stronger deletion policy. |
| REQ-21 | Tooltips/guidance for non-expert users | 🟡 | Basic UI text present; add tooltips and helper text. |
| REQ-22 | Extensible to add formats | 🟡 | Architecture modular; add format interface and plugin system. |

---

## Next Steps (Highest Priority)

1. Add cleanup policy for uploads/outputs to satisfy REQ-20.
2. Add conversion parameters in UI + API (REQ-03).
3. Implement STL integrity checks (REQ-02).
4. Add real STEP export + syntax validation (REQ-07, REQ-09).
5. Add geometry metrics (REQ-08) and report export (REQ-12).
6. Add batch processing endpoint (REQ-13).
