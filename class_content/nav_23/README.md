# NAV_23 Classification Tree

## Overview
NAV_23 is a breast cancer patient classification for **early-stage, hormone receptor-positive, HER2-negative breast cancer patients**.

**Defining Characteristics:**
- **100% ER+/PR+/HER2-** biomarker profile (uniform across all patients)
- Early clinical stages (primarily Stage IA, IB, IIA)
- Low to intermediate grade tumors
- Female patients with breast primary site

## Patient Count
- **9 patients** in NAV_23 classification

## Files in this Directory

### Documentation
- **NAV_23_PROPER_TREE_DOCUMENTATION.md** - Complete tree documentation with all nodes and decision points
- **NAV_23_FLOWCHART.md** - Visual flowchart representation
- **nav_23_tree_full_mermaid.md** - Full Mermaid diagram visualization
- **nav_23_tree_summary.md** - Condensed tree summary
- **nav_23_decision_points.md** - Key branching decision points
- **nav_23_tree_coverage_report.txt** - Field coverage verification report

### Data
- **nav_23.json** - All atomic facts for NAV_23 patients (1,038 facts from MongoDB)
- **nav_23_proper_hierarchical_tree.json** - Machine-readable tree structure

### Scripts
- **scripts/extract_nav23_patients.py** - Extract NAV_23 patient data from MongoDB
- **scripts/build_nav23_proper_tree.py** - Build the hierarchical classification tree
- **scripts/verify_nav23_tree_coverage.py** - Verify 100% field coverage
- **scripts/verify_nav23_tree_coverage_detailed.py** - Ultra-detailed coverage verification
- **scripts/generate_mermaid_nav23.py** - Generate Mermaid visualizations

## Tree Coverage
✅ **100% Coverage**: All 106 unique atomic fact fields from MongoDB are represented in the classification tree.

## Key Branching Points
1. **Clinical Stage** → Determines treatment complexity
2. **Tumor Grade** → Influences aggressiveness assessment
3. **Oncotype DX Score** → Guides chemotherapy decisions (if available)
4. **Lymph Node Status** → Affects staging and prognosis
5. **Tumor Size** → Influences surgical and treatment approach

## Entry Criteria (100% Common Fields)
- `gender`: Female
- `primary_site`: Breast
- `er.status`: Positive
- `pr.status`: Positive
- `her2.status`: Negative

## Usage

### Extract Patient Data
```bash
cd scripts
python extract_nav23_patients.py
```

### Verify Tree Coverage
```bash
cd scripts
python verify_nav23_tree_coverage.py
```

### Generate Visualizations
```bash
cd scripts
python generate_mermaid_nav23.py
```

## Related Classes
- **NAV_15**: Mixed biomarker profiles (contrast with NAV_23's uniform ER+/PR+/HER2-)
- Other NAV classes: See parent `class_content/` directory

## Notes
- All scripts expect to be run from the `scripts/` directory
- MongoDB connection required for data extraction scripts
- Tree structure follows clinical workflow: Demographics → Diagnosis → Staging → Treatment → Follow-up
