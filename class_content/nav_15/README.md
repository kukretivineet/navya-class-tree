# NAV_15 Classification Tree

## Overview
NAV_15 is a breast cancer patient classification for **heterogeneous biomarker profiles** - unlike NAV_23's uniform ER+/PR+/HER2- pattern.

**Defining Characteristics:**
- **Mixed biomarker profiles** (ER/PR/HER2 combinations vary across patients)
- Multiple molecular subtypes represented
- Diverse treatment pathways based on biomarker status
- Female patients with breast primary site

## Patient Count
- **9 patients** in NAV_15 classification

## Molecular Subtypes Distribution
- **Luminal A** (55.6%): ER+/PR+/HER2- with low Ki67
- **Triple Negative** (22.2%): ER-/PR-/HER2-
- **HER2-enriched** (11.1%): ER-/PR-/HER2+
- **ER+/PR-/HER2-** (11.1%): Hormone receptor mixed

## Files in this Directory

### Documentation
- **nav_15_branching_tree.md** - Complete production-ready branching tree with 100% field coverage
- **nav_15_pattern_summary.md** - Pattern analysis summary
- **nav_15_tree_coverage_report.txt** - Field coverage verification report (400/400 fields = 100%)

### Data
- **nav_15.json** - All atomic facts for NAV_15 patients (1,134 facts from MongoDB)
- **nav_15_pattern_analysis.json** - Pattern analysis results

### Scripts
- **scripts/extract_nav15_patients.py** - Extract NAV_15 patient data from MongoDB
- **scripts/analyze_nav15_pattern.py** - Analyze patient patterns (100% common fields, branching points)
- **scripts/verify_nav15_tree_coverage.py** - Verify 100% field coverage (400 fields)

## Tree Coverage
✅ **100% Coverage**: All 400 unique atomic fact fields from MongoDB are represented in the classification tree.

### MongoDB Field Coverage Details
All biomarker fields are explicitly represented as individual nodes:
- `er.status`, `er.ihc`, `er.percentage` → ER Status, ER IHC Percentage nodes
- `pr.status`, `pr.ihc`, `pr.percentage` → PR Status, PR IHC Percentage nodes
- `her2.status`, `her2.ihc`, `her2.fish` → HER2 Status, HER2 IHC, HER2 FISH nodes

## Key Branching Points
1. **ER Status** → Primary biomarker split (Positive/Negative)
2. **PR Status** → Secondary hormone receptor classification
3. **HER2 Status** → HER2-targeted therapy eligibility
4. **Ki67 Percentage** → Proliferation rate (Luminal A vs Luminal B distinction)
5. **Clinical Stage** → Treatment intensity stratification
6. **Tumor Grade** → Aggressiveness assessment
7. **Lymph Node Status** → Prognostic indicator

## Entry Criteria (100% Common Fields)
- `gender`: Female
- `primary_site`: Breast
- **Biomarkers**: Mixed (varies by patient - this is what defines NAV_15!)

## NAV_15 vs NAV_23 Comparison

| Characteristic | NAV_15 | NAV_23 |
|----------------|--------|--------|
| **Biomarker Profile** | Heterogeneous (mixed) | Homogeneous (all ER+/PR+/HER2-) |
| **Molecular Subtypes** | 4 different subtypes | 1 subtype (Luminal A) |
| **Treatment Pathways** | Diverse (based on biomarkers) | Uniform (hormone therapy focused) |
| **Unique Fields** | 400 fields | 106 fields |
| **Tree Complexity** | Higher (biomarker-driven branches) | Lower (stage/grade-driven branches) |

## Usage

### Extract Patient Data
```bash
cd scripts
python extract_nav15_patients.py
```

### Analyze Pattern
```bash
cd scripts
python analyze_nav15_pattern.py
```

### Verify Tree Coverage
```bash
cd scripts
python verify_nav15_tree_coverage.py
```

## Related Classes
- **NAV_23**: Uniform ER+/PR+/HER2- biomarker profile (contrast with NAV_15's heterogeneity)
- Other NAV classes: See parent `class_content/` directory

## Notes
- All scripts expect to be run from the `scripts/` directory
- MongoDB connection required for data extraction scripts
- Tree structure follows clinical workflow with biomarker-driven primary branching
- NAV_15's heterogeneity makes it ideal for testing comprehensive classification logic
