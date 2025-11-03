# NAV_31 Pattern Analysis Summary

## Classification Definition

**NAV_31: Predominantly DCIS (Stage 0) Breast Cancer with Completed Treatment**

This classification represents primarily non-invasive breast cancer (ductal carcinoma in situ) with mixed biomarker profiles, predominantly hormone receptor positive.

---

## Entry Criteria (100% Common Characteristics)

All patients entering NAV_31 MUST satisfy these minimal criteria:

### Universal Characteristics:
- ✓ **Gender**: Female (100%)
- ✓ **Primary Site**: Breast (100%)
- ✓ **Primary Finding Type**: Primary tumor (100%)
- ✓ **Treatment Status**: Completed (100%)

**Note**: Unlike NAV_3 which has very specific molecular criteria, NAV_31 has minimal entry requirements, making it a broader classification defined more by stage and treatment status than molecular profile.

---

## Class Significance

NAV_31 represents **predominantly DCIS (Stage 0) breast cancer** with completed treatment. This is clinically significant because:

1. **DCIS prevalence**: 70% of cases are Stage 0 (DCIS only)
   - Non-invasive disease
   - Excellent prognosis with appropriate treatment
   - No lymph node involvement
   - Treatment typically involves surgery ± radiation ± hormone therapy

2. **Mixed histology**: Includes both DCIS (8 occurrences) and IDC (2 occurrences)
   - Some patients may have microinvasive or synchronous invasive disease
   - Requires individual pathological assessment

3. **Predominantly hormone receptor positive**:
   - ER positive: 8/10 occurrences (80%)
   - PR positive: 6/10 occurrences (60%)
   - Candidates for endocrine therapy

4. **Treatment completed status**: All patients have finished primary treatment
   - May represent follow-up or surveillance cohort
   - Post-treatment monitoring phase

5. **Mixed laterality**: Unlike NAV_3, includes left (predominant), right, and bilateral cases

---

## Patient Statistics

- **Total Patients**: 7
- **Total Atomic Facts**: 938 facts
- **Unique Fields**: 223

### Patient Distribution:
- Case 55693: 273 facts (shared with NAV_3 - dual DCIS+invasive)
- Case 56830: 186 facts
- Case 58273: 150 facts
- Case 65697: 60 facts
- Case 69083: 107 facts
- Case 69571: 83 facts
- Case 76223: 79 facts

---

## Primary Branching Decision Points

### 1. Histology (100% coverage) - PRIMARY BRANCH
- **DCIS**: 8 occurrences (70%)
- **IDC**: 2 occurrences (30%)

This is the most critical branching point.

### 2. Stage (100% coverage)
- **Stage 0 (DCIS)**: 14 occurrences (70%)
- **Stage IA**: 4 occurrences (20%)
- **Stage I**: 2 occurrences (10%)

Predominantly non-invasive disease.

### 3. Laterality (100% coverage)
- **Left**: 6 patients (60%)
- **Right**: 2 patients (20%)
- **Bilateral**: 2 patients (20%)

Unlike NAV_3, laterality varies significantly.

### 4. Grade (100% coverage)
- **Grade II**: 6 patients (60%)
- **Grade III**: 2 patients (20%)
- **Grade II-III**: 1 patient (10%)
- **Grade I-II**: 1 patient (10%)

Mostly moderate grade.

### 5. ER Status (100% coverage)
- **Positive**: 8 occurrences (80%)
- **Negative**: 2 occurrences (20%)

Predominantly ER+.

### 6. PR Status (100% coverage)
- **Positive**: 6 occurrences (60%)
- **Negative**: 4 occurrences (40%)

Mostly PR+, but more heterogeneous than ER.

### 7. HER2 Status (43% coverage only)
- **Not tested in all patients** (typical for DCIS where HER2 testing is less routine)
- When tested, results vary

### 8. T-stage (100% coverage)
- **Tis (carcinoma in situ)**: 7 patients (70%)
- **T1b**: 2 patients (20%)
- **T1**: 1 patient (10%)

### 9. Age Distribution (100% coverage)
- Range: 37-65 years
- Values: 37, 50 (×2), 51, 54 (×2), 55 (×2), 62, 65
- Slightly younger cohort than typical

### 10. Presenting Symptom (100% coverage)
- **Screen detected**: 5 patients (50%)
- **Breast lump**: 3 patients (30%)
- **Breast pain**: 2 patients (20%)

Many found through screening mammography.

---

## Pathway Complexity

### Base Pathway Calculation:
Primary branching fields (>60% coverage):
1. Age: 7 distinct values
2. Primary diagnosis: 3 values
3. Laterality: 3 values
4. Histology: 2 values
5. Grade: 4 values

**Estimated base pathways**: 7 × 3 × 3 × 2 × 4 = **504 pathways**

With additional branches (ER status, PR status, stage, etc.), the total pathway combinations expand significantly.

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
- substage (14%)

### Biomarkers (11 fields):
- ER status, percentage (86-100%)
- PR status, percentage (86-100%)
- HER2 status (43% - not always tested for DCIS)
- Ki67 percentage (14%)
- BRCA tumor testing (14%)

### TNM Staging (6 fields):
- T, N, M (100%)
- Stage (100%)
- Pathological TNM (100%)
- Clinical TNM (14%)

### Tumor Characteristics (28 fields):
- Size, location, focality
- Calcifications
- Additional tumors
- Margins status
- DCIS grade and nuclear features

### Genetic Testing (32 fields):
- BRCA1/2 (71%)
- CHEK2 (57%)
- Other genes extensively tested (86% have panel results)
- Oncotype DX (14% - occasionally done for DCIS)

### Treatment History (27 fields):
- Surgery details (100% - lumpectomy or mastectomy)
- Hormone therapy details
- Treatment dates and status (100%)
- Minimal chemotherapy (DCIS rarely requires chemo)

### Imaging Findings (43 fields):
- Mammogram findings (100% - primary detection modality)
- Ultrasound, MRI findings
- BIRADS scores (71%)
- Calcification patterns

### Family History (21 fields):
- Cancer history (86%)
- Multiple family members with detailed cancer information

### Laboratory (6 fields):
- CBC (43%)
- Chemistry panels (14%)
- Limited lab work (DCIS doesn't require extensive labs)

### Clinical Presentation (4 fields):
- Chief complaints (100%)
- ECOG status (71%)

### Reproductive History (8 fields):
- Menopausal status (71%)
- Parity, gravida (71%)
- HRT use (57%)
- Oral contraceptive use (29%)

### Social History (5 fields):
- Smoking (100%)
- Alcohol (86%)
- Drug use (57%)

### Medical History (15 fields):
- Past medical conditions (43%)
- Past surgical procedures (43%)

---

## Special Considerations

### Dual Classification Note:
- **Patient 55693** appears in both NAV_3 and NAV_31
- This patient has **synchronous DCIS with invasive TNBC component**
- NAV_31 classification captures the DCIS aspect
- NAV_3 classification captures the invasive (TNBC) aspect
- Demonstrates that classifications can overlap when multiple distinct pathologies coexist

### DCIS-Specific Considerations:
1. **Excellent prognosis**: DCIS has >95% cure rate with appropriate treatment
2. **Overtreatment concerns**: Some low-grade DCIS may not progress
3. **Treatment variations**:
   - Lumpectomy + radiation (breast conservation)
   - Mastectomy (for extensive disease or patient preference)
   - Hormone therapy (for ER+ DCIS)
4. **Surveillance**: Regular mammographic follow-up
5. **HER2 testing**: Often not performed for pure DCIS (not standard of care)

### Clinical Implications:
1. **Treatment approach**: Surgery-based, ± radiation, ± hormone therapy
2. **Prognosis**: Excellent for pure DCIS
3. **Genetic counseling**: Still recommended based on age and family history
4. **Chemotherapy**: Rarely indicated (only for invasive component if present)
5. **Follow-up**: Long-term surveillance for recurrence or new primary cancer

---

## NAV_3 vs NAV_31 Comparison

| Feature | NAV_3 | NAV_31 |
|---------|-------|--------|
| **Primary characteristic** | Invasive TNBC | Predominantly DCIS |
| **Stage** | IA/IB/IIA (invasive) | Stage 0 (DCIS, 70%) |
| **ER status** | 100% negative | 80% positive |
| **HER2 status** | 100% negative | Rarely tested |
| **Laterality** | 100% right | 60% left, mixed |
| **BRCA status** | 100% negative | 71% tested, mixed results |
| **LVI** | 100% absent | N/A for DCIS |
| **Treatment focus** | Chemotherapy | Surgery ± radiation ± hormone |
| **Prognosis** | Good (early stage) | Excellent (DCIS) |
| **Entry criteria** | Highly specific (10 criteria) | Minimal (4 criteria) |
| **Patients** | 5 | 7 |
| **Unique fields** | 346 | 223 |

---

## Tree Design Strategy

The branching tree must accommodate:

1. **Level 1**: Entry criteria (minimal pre-filter)
2. **Level 2**: Demographics (age, already female)
3. **Level 3**: Family history details
4. **Level 4**: Clinical presentation and screening findings
5. **Level 5**: PRIMARY BRANCHING
   - Histology (DCIS vs IDC)
   - Stage (0 vs IA vs I)
   - Laterality (left vs right vs bilateral)
6. **Level 6**: Biomarkers (ER, PR, HER2 if tested)
7. **Level 7**: Grade details
8. **Level 8**: TNM staging components
9. **Level 9**: Pathology details (margins, calcifications)
10. **Level 10**: Lymph nodes (all N0 or Nx for DCIS)
11. **Level 11**: Genetic testing results
12. **Level 12**: Laboratory values (limited for DCIS)
13. **Level 13**: Treatment details (surgery type, radiation, hormone therapy)

Each pathway must expand to include ALL 223 unique fields. No truncation allowed.

---

## Coverage Target

**Target**: 100% coverage of all 223 atomic fact fields

The verification script must confirm every field from MongoDB is represented in the branching tree as an individual node.
