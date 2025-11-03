# NAV_3 Pattern Analysis Summary

## Classification Definition

**NAV_3: Triple-Negative Breast Cancer (TNBC) - Right-sided, Early Stage, BRCA-negative**

This classification represents a very specific subset of breast cancer patients with distinctive molecular and clinical characteristics.

---

## Entry Criteria (100% Common Characteristics)

All patients entering NAV_3 MUST satisfy these criteria:

### Molecular Profile:
- ✓ **ER Status**: Negative (100%)
- ✓ **HER2 Status**: Negative (100%)
- ✓ **BRCA1**: Negative (100%)
- ✓ **BRCA2**: Negative (100%)

### Clinical Characteristics:
- ✓ **Gender**: Female (100%)
- ✓ **Primary Site**: Breast (100%)
- ✓ **Laterality**: Right breast (100%)
- ✓ **Histology**: Invasive Ductal Carcinoma (IDC) (100%)
- ✓ **Lymphovascular Invasion (LVI)**: Absent (100%)
- ✓ **Primary Finding Type**: Primary tumor (100%)

---

## Class Significance

NAV_3 represents **sporadic (non-hereditary) triple-negative breast cancer** of the right breast. This is clinically significant because:

1. **Triple-negative status** (ER-/HER2-) means these cancers:
   - Don't respond to hormone therapy
   - Don't respond to HER2-targeted therapy
   - Require chemotherapy as primary systemic treatment
   - Have different prognosis than hormone receptor-positive cancers

2. **BRCA-negative status** distinguishes this from hereditary TNBC:
   - No identified germline BRCA mutations
   - Different genetic counseling implications
   - May not be candidates for PARP inhibitors (without BRCA mutation)

3. **Right-sided laterality** (100% consistent) is a unique classification feature

4. **No lymphovascular invasion** (100% consistent) suggests favorable tumor biology despite TNBC status

---

## Patient Statistics

- **Total Patients**: 5
- **Total Atomic Facts**: 916 facts
- **Unique Fields**: 346

### Patient Distribution:
- Case 55693: 273 facts
- Case 59803: 120 facts
- Case 59929: 125 facts
- Case 69589: 107 facts
- Case 73150: 291 facts

---

## Primary Branching Decision Points

### 1. PR Status (100% coverage)
- **Negative**: 6 occurrences (86%)
- **Positive**: 1 occurrence (14%)

Note: While mostly triple-negative (ER-/PR-/HER2-), one patient has PR+ status, making them technically "ER-/PR+/HER2-" which is rare but clinically distinct.

### 2. Grade (100% coverage)
- **Grade II**: 3 patients (43%)
- **Grade III**: 4 patients (57%)

### 3. Stage (100% coverage)
- **Stage IA**: 6 occurrences (most common)
- **Stage IB**: 4 occurrences
- **Stage IIA**: 3 occurrences

All early-stage disease.

### 4. T-stage (100% coverage)
- **T1b**: 2 patients
- **T1c**: 2 patients
- **T1**: 1 patient
- **ypT2**: 1 patient (post-neoadjuvant)

### 5. DCIS Present (100% coverage)
- **Absent**: 5 occurrences (71%)
- **Present**: 2 occurrences (29%)

### 6. Age Distribution (100% coverage)
- Range: 46-71 years
- Values: 46, 50 (×2), 55 (×2), 63, 71

### 7. Tumor Location (100% coverage)
- **Upper outer quadrant**: 3 patients
- **Lower outer quadrant**: 2 patients
- **Upper inner quadrant**: 2 patients

### 8. Tumor Size (100% coverage)
- Range: 1.0-1.7 cm
- Mean: ~1.3 cm (small tumors, consistent with early stage)

---

## Pathway Complexity

### Base Pathway Calculation:
Primary branching fields (>60% coverage):
1. Age: 5 distinct values
2. Primary diagnosis: 2 values
3. Grade: 2 values
4. Stage: 3 values
5. T-stage: 4 values

**Estimated base pathways**: 5 × 2 × 2 × 3 × 4 = **240 pathways**

With additional branches (PR status, DCIS, location, etc.), the total pathway combinations expand significantly.

---

## Fields by Category

### Demographics (2 fields):
- age (100%)
- gender (100%)

### Diagnosis (5 fields):
- grade (100%)
- histology (100%)
- laterality (100%)
- primary_diagnosis (100%)
- substage (20%)

### Biomarkers (11 fields):
- ER status, IHC, percentage (60-100%)
- PR status, IHC, percentage (40-100%)
- HER2 status, IHC, FISH (60-100%)
- Ki67 percentage (40%)
- CK7 status (20%)

### TNM Staging (22 fields):
- Clinical and pathological TNM components
- T, N, M staging (100%)
- Stage (100%)

### Tumor Characteristics (42 fields):
- Size, location, focality
- Additional tumors
- DCIS presence
- Margins status
- LVI status

### Genetic Testing (17 fields):
- BRCA1/2 (100%)
- Other genes: CHEK2 (60%), ATR, TP53, PALB2, etc.

### Treatment History (63 fields):
- Chemotherapy regimens (100% have treatment data)
- Surgery details
- Radiation therapy
- Treatment dates and responses

### Imaging Findings (75 fields):
- Mammogram, ultrasound, MRI findings
- BIRADS scores
- Tumor dimensions and characteristics

### Family History (20 fields):
- Cancer history (80%)
- Multiple family members with cancer details

### Laboratory (12 fields):
- CBC, LFT (80%)
- Hemoglobin, creatinine
- Cardiac function (EF percentage)

### Clinical Presentation (3 fields):
- Chief complaints (100%)
- ECOG status (40%)

### Reproductive History (8 fields):
- Menopausal status (40%)
- Parity, gravida (40%)
- HRT use, contraceptive use

### Social History (5 fields):
- Smoking (80%)
- Alcohol (80%)
- Drug use (60%)

### Medical History (26 fields):
- Past medical conditions
- Past surgical procedures

---

## Special Considerations

### Dual Classification Note:
- **Patient 55693** appears in both NAV_3 and NAV_31
- This patient likely has **synchronous DCIS with invasive component**
- NAV_3 classification covers the invasive (TNBC) component
- NAV_31 classification covers the DCIS component

### Clinical Implications:
1. **Treatment approach**: Chemotherapy-based (no hormone or HER2 therapy)
2. **Prognosis**: Generally more aggressive but chemosensitive
3. **Genetic counseling**: Considered despite BRCA-negative status (TNBC still has hereditary risk)
4. **Surveillance**: More intensive due to TNBC biology
5. **Clinical trials**: May be candidates for immunotherapy trials (TNBC often PD-L1+)

---

## Tree Design Strategy

The branching tree must accommodate:

1. **Level 1**: Entry criteria (pre-filter all TNBC right-sided cases)
2. **Level 2**: Demographics (age, already female)
3. **Level 3**: Family history details
4. **Level 4**: Clinical presentation
5. **Level 5**: PRIMARY BRANCHING
   - PR status (negative vs positive)
   - Grade (II vs III)
   - Stage (IA vs IB vs IIA)
6. **Level 6**: DCIS presence
7. **Level 7**: Biomarker details (individual fields)
8. **Level 8**: TNM staging components
9. **Level 9**: Pathology details
10. **Level 10**: Lymph nodes (all N0 or pN0)
11. **Level 11**: Genetic testing results
12. **Level 12**: Laboratory values
13. **Level 13**: Treatment details

Each pathway must expand to include ALL 346 unique fields. No truncation allowed.

---

## Coverage Target

**Target**: 100% coverage of all 346 atomic fact fields

The verification script must confirm every field from MongoDB is represented in the branching tree as an individual node.
