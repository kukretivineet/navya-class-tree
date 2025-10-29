# Classification Logic Summary

## Overview
Total Patients: 130
Total Classes: 19 (NAV_1, NAV_3, NAV_5, NAV_7, NAV_9, NAV_11, NAV_13, NAV_15, NAV_17, NAV_19, NAV_21, NAV_23, NAV_25, NAV_27, NAV_29, NAV_31, NAV_33, NAV_35, NAV_37)

---

## Classification Groups and Logic

### GROUP 1: Triple Negative Breast Cancer (TNBC)
**Classes: NAV_1, NAV_3**

#### NAV_1 (6 patients)
- **Distinguishing Features:**
  - HER2 NEU Receptors: Negative (83.3%)
  - Breast Cancer Laterality: Left (83.3%)
  - Gender: Female (83.3%)

#### NAV_3 (3 patients)
- **Distinguishing Features:**
  - ER Status: Negative (100%)
  - PR Status: Negative (implied)
  - HER2 NEU Receptors: Negative (100%)
  - Current Diagnosis: Early Breast Cancer (100%)
  - Breast Cancer Laterality: Right (100%)
  - Lymphovascular Invasion: Negative (100%)

**Classification Logic:**
- Triple-negative breast cancer (ER-, PR-, HER2-)
- NAV_1: Left-sided TNBC
- NAV_3: Right-sided Early TNBC with no lymphovascular invasion

---

### GROUP 2: ER+/PR+/HER2- (Hormone Receptor Positive, HER2 Negative)
**Classes: NAV_19, NAV_23, NAV_25**

#### NAV_19 (4 patients)
- **Distinguishing Features:**
  - ER Status: Positive (100%)
  - PR Status: Positive (75%)
  - HER2 NEU Receptors: Negative (75%)
  - Prior Surgery #1: None (100%)

#### NAV_23 (7 patients)
- **Distinguishing Features:**
  - ER Status: Positive (100%)
  - PR Status: Positive (100%)
  - HER2 NEU Receptors: Negative (100%)
  - Menopausal Status: Postmenopausal (71.4%)
  - Cancer Grade: II (85.7%)
  - Breast Cancer Laterality: Right (71.4%)
  - Lymphovascular Invasion: Negative (85.7%)

#### NAV_25 (2 patients)
- **Distinguishing Features:**
  - ER Status: Positive (100%)
  - PR Status: Positive (100%)
  - HER2 NEU Receptors: Negative (100%)
  - Menopausal Status: Premenopausal (100%)
  - Breast Cancer Laterality: Left (100%)
  - Cancer Grade: II (100%)
  - Current Diagnosis: Early Breast Cancer (100%)
  - Lymphovascular Invasion: Negative (100%)

**Classification Logic:**
- Hormone receptor positive, HER2 negative breast cancer
- NAV_23: Postmenopausal, Right-sided, Grade II
- NAV_25: Premenopausal, Left-sided, Grade II, Early stage
- NAV_19: General ER+/PR+/HER2- without specific menopausal/laterality pattern

---

### GROUP 3: HER2 Positive
**Classes: NAV_21, NAV_29**

#### NAV_21 (7 patients)
- **Distinguishing Features:**
  - HER2 NEU Receptors: Positive (85.7%)
  - HER2 NEU IHC: 3+ (85.7%)
  - ER Status: Positive (85.7%)
  - PR Status: Positive (71.4%)
  - Current Diagnosis: Early Breast Cancer (71.4%)
  - Lymphovascular Invasion: Negative (85.7%)

#### NAV_29 (1 patient)
- **Distinguishing Features:**
  - HER2 NEU Receptors: Positive (100%)
  - HER2 NEU IHC: 3+ (100%)
  - ER Status: Negative (100%)
  - PR Status: Negative (100%)
  - Menopausal Status: Post-Menopausal (100%)
  - Cancer Grade: II (100%)
  - Current Diagnosis: Early Breast Cancer (100%)
  - Age: 72 Years Old

**Classification Logic:**
- HER2 positive breast cancer
- NAV_21: HER2+ with ER+/PR+ (Triple Positive)
- NAV_29: HER2+ with ER-/PR- (HER2 enriched subtype)

---

### GROUP 4: Metastatic Breast Cancer
**Classes: NAV_11, NAV_17**

#### NAV_11 (24 patients)
- **Distinguishing Features:**
  - Current Diagnosis: Metastatic Breast Cancer (95.8%)
  - Gender: Female (91.7%)
  - HER2 NEU Receptors: Negative (75%)

#### NAV_17 (1 patient)
- **Distinguishing Features:**
  - Current Diagnosis: ?Metastatic Breast Cancer (100%)
  - Clinical TNM Stage: Stage IV (100%)
  - HER2 NEU Receptors: Positive (100%)
  - ER Status: Negative in initial report, Positive in slide review
  - Prior presentation history (recurrence)

**Classification Logic:**
- Metastatic/Advanced stage breast cancer
- NAV_11: General metastatic breast cancer, mostly HER2-
- NAV_17: Recurrent/metastatic with HER2+ features

---

### GROUP 5: Early Breast Cancer (General)
**Classes: NAV_15, NAV_27**

#### NAV_15 (8 patients)
- **Distinguishing Features:**
  - Current Diagnosis: Early Breast Cancer (100%)
  - HER2 NEU Receptors: Negative (87.5%)
  - Lymphovascular Invasion: Negative (75%)
  - Prior Surgery #1: None (87.5%)

#### NAV_27 (2 patients)
- **Distinguishing Features:**
  - Current Diagnosis: Early Breast Cancer (100%)
  - HER2 NEU IHC: 1+ (100%)
  - HER2 NEU Receptors: Negative (100%)
  - Lymphovascular Invasion: Positive (100%)
  - Prior Surgery #1: None (100%)

**Classification Logic:**
- Early-stage breast cancer
- NAV_15: HER2- with no lymphovascular invasion
- NAV_27: HER2- with lymphovascular invasion present

---

### GROUP 6: Locally Advanced Breast Cancer
**Classes: NAV_7, NAV_33**

#### NAV_7 (1 patient)
- **Distinguishing Features:**
  - Current Diagnosis: Locally Advanced Breast Cancer (100%)
  - Clinical TNM Stage: Stage IIB (100%)
  - ER Status: Positive
  - PR Status: Negative
  - HER2 Status: Negative
  - Cancer Grade: III (100%)
  - Received neoadjuvant chemotherapy

#### NAV_33 (1 patient)
- **Distinguishing Features:**
  - Current Diagnosis: Locally Advanced Breast Cancer (100%)
  - Clinical TNM Stage: Stage IIIB (T4d N1 M0) - Inflammatory (100%)
  - ER Status: Positive (90% IHC) (100%)
  - PR Status: Negative (1% IHC) (100%)
  - HER2 Status: Negative (100%)
  - Cancer Grade: III (100%)
  - Menopausal Status: Premenopausal (100%)
  - Age: 42 Years Old

**Classification Logic:**
- Locally advanced breast cancer
- NAV_7: Stage IIB, Grade III, Postmenopausal
- NAV_33: Stage IIIB Inflammatory breast cancer, Grade III, Premenopausal, younger age

---

### GROUP 7: Postmenopausal Early Breast Cancer
**Classes: NAV_13**

#### NAV_13 (3 patients)
- **Distinguishing Features:**
  - Menopausal Status: Postmenopausal (100%)
  - Breast Cancer Laterality: Right (100%)
  - HER2 NEU Receptors: Negative (100%)
  - Prior Surgery #1: None (100%)
  - Prior Hormone Therapy #1: None (100%)
  - Prior Radiation Therapy #1: None (100%)

**Classification Logic:**
- Treatment-naive postmenopausal patients
- Right-sided breast cancer
- HER2 negative
- No prior treatments

---

### GROUP 8: Rare/Unique Cases
**Classes: NAV_35, NAV_9, NAV_37**

#### NAV_35 (1 patient)
- **Distinguishing Features:**
  - Diagnosis: Malignant Phyllodes Tumor (not carcinoma)
  - Cancer Grade: I (100%)
  - Pathological Tumor Size: 15.0 cm (100%)
  - Age: 52 Years Old

**Classification Logic:**
- Non-carcinoma breast malignancy
- Malignant phyllodes tumor
- Different histological type from other classes

---

### GROUP 9: General/Mixed Population
**Classes: NAV_5 (40 patients), NAV_31 (7 patients)**

#### NAV_5 (40 patients - Largest class)
- **Distinguishing Features:**
  - Gender: Female (97.5%)
  - No other highly consistent features (>70%)

#### NAV_31 (7 patients)
- **Distinguishing Features:**
  - Gender: Female (85.7%)
  - Prior Surgery #1: None (85.7%)
  - No other highly consistent features

**Classification Logic:**
- Catch-all or default classes
- Heterogeneous patient populations
- May contain patients who don't fit specific criteria of other classes
- NAV_5 is the largest class, suggesting it may be a "general" category

---

## Key Classification Dimensions

Based on the analysis, the classification system appears to use the following key dimensions:

1. **Receptor Status** (Primary Driver)
   - ER (Estrogen Receptor): Positive/Negative
   - PR (Progesterone Receptor): Positive/Negative
   - HER2 NEU Receptors: Positive/Negative

2. **Disease Stage** (Important)
   - Early Breast Cancer
   - Locally Advanced Breast Cancer
   - Metastatic Breast Cancer

3. **Menopausal Status** (Significant)
   - Premenopausal
   - Postmenopausal

4. **Laterality** (Secondary)
   - Left
   - Right

5. **Cancer Grade** (Secondary)
   - Grade I
   - Grade II
   - Grade III

6. **Lymphovascular Invasion** (Secondary)
   - Positive
   - Negative

7. **Treatment History** (Secondary)
   - Prior Surgery
   - Prior Chemotherapy
   - Prior Hormone Therapy
   - Prior Radiation

8. **Histological Type** (Special Cases)
   - Invasive Ductal Carcinoma
   - Invasive Lobular Carcinoma
   - Phyllodes Tumor
   - etc.

---

## Summary of Classification Rules

### By Receptor Profile:
- **ER-/PR-/HER2- (Triple Negative)**: NAV_1, NAV_3
- **ER+/PR+/HER2- (Luminal A/B)**: NAV_19, NAV_23, NAV_25
- **HER2+ (any ER/PR)**: NAV_21, NAV_29, NAV_17

### By Stage:
- **Metastatic**: NAV_11, NAV_17
- **Locally Advanced**: NAV_7, NAV_33
- **Early Stage**: NAV_3, NAV_15, NAV_19, NAV_21, NAV_23, NAV_25, NAV_27, NAV_29

### By Menopausal Status (when combined with other features):
- **Premenopausal + specific features**: NAV_25, NAV_33
- **Postmenopausal + specific features**: NAV_13, NAV_23

### Special Cases:
- **Phyllodes Tumor**: NAV_35
- **General/Heterogeneous**: NAV_5, NAV_31

---

## Observations

1. The odd-numbered class naming (NAV_1, NAV_3, NAV_5, etc.) suggests there may have been even-numbered classes that were removed or merged, or the system reserves even numbers for future use.

2. Some classes have very few patients (1-3 patients), which might indicate:
   - Rare subtypes
   - Very specific combinations of features
   - Outliers or edge cases

3. NAV_5 (40 patients) is the largest class and appears to be a general/default category with no strong distinguishing features, suggesting it may capture patients who don't fit other specific patterns.

4. The classification system appears hierarchical:
   - First level: Receptor status (ER, PR, HER2)
   - Second level: Disease stage
   - Third level: Menopausal status, laterality, grade
   - Fourth level: Treatment history and other clinical features

5. Classes are NOT mutually exclusive based solely on a single feature but rather on combinations of multiple clinical characteristics.
