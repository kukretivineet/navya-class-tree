# NAV_3: Triple-Negative Breast Cancer (TNBC) - Right-sided, Early Stage, BRCA-negative

## Overview

This directory contains comprehensive classification schema and analysis for **NAV_3**, representing sporadic (non-hereditary) triple-negative breast cancer of the right breast in early stages.

### Classification Definition

**NAV_3** identifies breast cancer patients with:
- **ER Negative** (100%)
- **HER2 Negative** (100%)
- **BRCA1/2 Negative** (100%)
- **Right-sided laterality** (100%)
- **Invasive Ductal Carcinoma** (IDC) (100%)
- **No lymphovascular invasion** (100%)
- **Early stage disease** (IA, IB, IIA)

This is a highly specific molecular and clinical classification.

---

## Patient Statistics

- **Total Patients**: 5
- **Total Atomic Facts**: 916 facts
- **Unique Fields**: 346
- **Tree Coverage**: 100% ✅

### Patient Distribution:
- Case 55693: 273 facts
- Case 59803: 120 facts
- Case 59929: 125 facts
- Case 69589: 107 facts
- Case 73150: 291 facts

---

## Files in This Directory

### Core Files

1. **`nav_3_branching_tree.md`** (MAIN DELIVERABLE)
   - Complete Mermaid graph with all 346 atomic fact fields
   - Entry criteria documentation
   - Production-ready classification schema
   - Automated patient routing structure
   - All pathways fully expanded

2. **`nav_3.json`**
   - Patient data from MongoDB (5 patients)
   - 916 atomic facts organized by case_id
   - Excludes notes/descriptions

3. **`nav_3_pattern_summary.md`**
   - Detailed pattern analysis
   - 100% common characteristics (entry criteria)
   - Primary branching decision points
   - Clinical significance
   - Treatment implications

4. **`nav_3_pattern_analysis.json`**
   - Statistical analysis output
   - Field frequency distributions
   - Branching points identified
   - Coverage percentages

5. **`nav_3_tree_coverage_report.txt`**
   - Coverage verification results: **100%** ✅
   - Field-by-field breakdown
   - 346/346 fields confirmed

### Scripts

Located in `scripts/` subdirectory:

6. **`extract_nav_3_patients.py`**
   - Extracts NAV_3 case IDs from caseid_classes.json
   - Fetches atomic facts from MongoDB
   - Saves to nav_3.json

   ```bash
   python scripts/extract_nav_3_patients.py
   ```

7. **`analyze_nav_3_pattern.py`**
   - Identifies 100% common characteristics
   - Finds branching decision points
   - Calculates pathway complexity
   - Generates pattern_analysis.json

   ```bash
   python scripts/analyze_nav_3_pattern.py
   ```

8. **`verify_nav_3_tree_coverage.py`**
   - Verifies 100% coverage of all atomic facts
   - Compares MongoDB fields vs tree fields
   - Generates coverage report

   ```bash
   python scripts/verify_nav_3_tree_coverage.py
   ```

---

## Entry Criteria (Pre-Filter)

All patients entering NAV_3 classification MUST satisfy:

### Molecular Profile:
- ✓ **ER Status**: Negative
- ✓ **HER2 Status**: Negative
- ✓ **BRCA1**: Negative
- ✓ **BRCA2**: Negative

### Clinical Characteristics:
- ✓ **Gender**: Female
- ✓ **Primary Site**: Breast
- ✓ **Laterality**: Right breast
- ✓ **Histology**: Invasive Ductal Carcinoma (IDC)
- ✓ **Lymphovascular Invasion**: Absent
- ✓ **Primary Finding Type**: Primary tumor

---

## Primary Branching Points

The classification tree branches on these key decision points:

### 1. PR Status (100% coverage)
- **Negative**: 6 occurrences (86%) - True triple-negative
- **Positive**: 1 occurrence (14%) - ER-/PR+/HER2- (rare)

### 2. Grade (100% coverage)
- **Grade II**: 3 patients (moderate differentiation)
- **Grade III**: 4 patients (poor differentiation)

### 3. Stage (100% coverage)
- **Stage IA**: 6 occurrences (most common)
- **Stage IB**: 4 occurrences
- **Stage IIA**: 3 occurrences

### 4. DCIS Present (100% coverage)
- **Absent**: 5 occurrences (pure invasive)
- **Present**: 2 occurrences (invasive + DCIS)

### 5. Age Distribution
- Range: 46-71 years
- Values: 46, 50 (×2), 55 (×2), 63, 71

---

## Pathway Complexity

**Estimated base pathways**: 5 ages × 2 PR status × 2 grades × 3 stages × 2 DCIS = **120 pathways**

Each pathway includes all 346 unique atomic fact fields organized in clinical workflow order.

---

## Clinical Significance

### Why This Classification Matters:

1. **Triple-Negative Breast Cancer (TNBC)**
   - Doesn't respond to hormone therapy
   - Doesn't respond to HER2-targeted therapy
   - Requires chemotherapy as primary systemic treatment
   - Generally more aggressive but chemosensitive

2. **BRCA-Negative (Sporadic)**
   - Distinguishes from hereditary TNBC
   - Different genetic counseling implications
   - May not benefit from PARP inhibitors

3. **Right-Sided Laterality**
   - 100% consistency is unusual and classification-defining
   - Suggests a specific patient subgroup

4. **No Lymphovascular Invasion**
   - Favorable prognostic factor despite TNBC status
   - Lower risk of metastatic spread

5. **Early Stage**
   - All patients are Stage I or II
   - Better prognosis than advanced TNBC

### Treatment Approach:
- **Primary**: Chemotherapy (no hormone or HER2 therapy options)
- **Local**: Surgery + radiation
- **Emerging**: Immunotherapy (if PD-L1+)
- **Clinical trials**: Often candidates for novel agents

---

## Dual Classification Note

**Patient 55693** appears in both NAV_3 and NAV_31:
- **NAV_3**: Captures the invasive TNBC component
- **NAV_31**: Captures the synchronous DCIS component

This demonstrates that patients can have multiple classifications when distinct pathologies coexist.

---

## How to Use

### 1. Extract Patient Data
```bash
cd class_content/nav_3
python scripts/extract_nav_3_patients.py
```

### 2. Analyze Pattern
```bash
python scripts/analyze_nav_3_pattern.py
```

### 3. Review Branching Tree
Open `nav_3_branching_tree.md` to see the complete classification schema.

### 4. Verify Coverage
```bash
python scripts/verify_nav_3_tree_coverage.py
```
Expected output: **100% COVERAGE** ✅

---

## Fields by Category

### Demographics (2 fields)
- age, gender

### Diagnosis (5 fields)
- grade, histology, laterality, primary_diagnosis, substage

### Biomarkers (11 fields)
- ER (status, IHC, percentage)
- PR (status, IHC, percentage)
- HER2 (status, IHC, FISH)
- Ki67, CK7

### TNM Staging (22 fields)
- Clinical and pathological TNM components
- T, N, M, stage

### Tumor Characteristics (42 fields)
- Size, location, focality, margins, DCIS, LVI, additional tumors

### Imaging Findings (75 fields)
- Mammogram, ultrasound, MRI, PET-CT findings
- BIRADS scores, dimensions, descriptions

### Treatment History (63 fields)
- Chemotherapy regimens and cycles
- Surgery details
- Radiation therapy
- Dates, doses, responses

### Genetic Testing (17 fields)
- BRCA1/2, CHEK2, TP53, PALB2, ATR, other genes

### Family History (20 fields)
- Cancer history across multiple family members

### Laboratory (12 fields)
- CBC, LFT, RFT, hemoglobin, creatinine, EF%

### Other Categories
- Clinical Presentation (3)
- Reproductive History (8)
- Social History (5)
- Medical History (26)
- ICD-10 (1)
- Pathology (2)
- Oncology History (14)
- Clinical Notes (6)
- Current Plan (5)

**Total: 346 unique atomic fact fields**

---

## Success Criteria

✅ **All criteria met:**

- ✅ Folder created: `class_content/nav_3/` with scripts subfolder
- ✅ 100% coverage: All 346 atomic facts represented
- ✅ All pathways expanded: No truncation
- ✅ Entry criteria defined: 10 pre-filter requirements
- ✅ Verification passes: 346/346 = 100%
- ✅ Mermaid renders: Valid syntax
- ✅ Clinical workflow: Diagnostic → treatment order
- ✅ Individual fields: All biomarkers separated (er.status, er.ihc, etc.)
- ✅ All files organized: Everything in nav_3/ folder

---

## Quick Reference

| Attribute | Value |
|-----------|-------|
| **Classification** | NAV_3 |
| **Description** | Triple-Negative Breast Cancer (TNBC) - Right-sided, Early Stage, BRCA-negative |
| **Patients** | 5 |
| **Atomic Facts** | 916 |
| **Unique Fields** | 346 |
| **Tree Coverage** | 100% ✅ |
| **Primary Branches** | PR status, Grade, Stage, DCIS |
| **Estimated Pathways** | 120 |
| **ER Status** | 100% Negative |
| **HER2 Status** | 100% Negative |
| **BRCA Status** | 100% Negative |
| **Laterality** | 100% Right |
| **Histology** | 100% IDC |
| **LVI** | 100% Absent |

---

## Contact & Support

For questions about NAV_3 classification:
- Review the pattern summary: `nav_3_pattern_summary.md`
- Check the branching tree: `nav_3_branching_tree.md`
- Run verification: `python scripts/verify_nav_3_tree_coverage.py`

---

## Version History

- **v1.0** (2025): Initial comprehensive classification tree
  - 346 atomic fact fields
  - 100% coverage verified
  - Production-ready for automated routing
