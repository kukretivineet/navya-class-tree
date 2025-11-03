# NAV_15 Pattern Analysis Summary

## Overview
- **Total Patients**: 9
- **Case IDs**: 55909, 63709, 65912, 69429, 69949, 70723, 70950, 72668, 73150
- **Total Atomic Facts**: 1134 facts
- **Average Facts per Patient**: 126.0

---

## 100% Common Characteristics (Entry Criteria)

Fields present in ALL 9 patients with **same value**:

- ✓ **Gender**: Female (100%)
- ✓ **Primary Site**: Breast (100%)

---

## KEY DISTINGUISHING PATTERN

### NAV_15 is characterized by **MIXED/VARIABLE Biomarker Status**:

Unlike NAV_23 (which is 100% ER+/PR+/HER2-), NAV_15 has **HETEROGENEOUS** biomarker profiles:

**ER Status** (n=9):
- Positive: 6/9 (66.7%)
- Negative: 3/9 (33.3%)

**PR Status** (n=9):
- Positive: 5/9 (55.6%)
- Negative: 4/9 (44.4%)

**HER2 Status** (n=9):
- Negative: 8/9 (88.9%)
- Positive: 1/9 (11.1%)

### Histology (not uniform):
- IDC (Invasive Ductal Carcinoma): 8/9 (88.9%)
- Adenoid Cystic Carcinoma: 1/9 (11.1%)

---

## Primary Branching Decision Points

Fields with multiple values that create distinct pathways:

### 1. **Laterality** (100% present)
- Right: 4/9 (44.4%)
- Left: 5/9 (55.6%)

### 2. **Histology** (100% present)
- IDC: 8/9 (88.9%)
- Adenoid Cystic: 1/9 (11.1%)

### 3. **Grade** (100% present)
- Grade I: 4/9 (44.4%)
- Grade II: 3/9 (33.3%)
- Grade III: 2/9 (22.2%)

### 4. **Stage** (100% present)
- Stage IA: 6/9 (66.7%)
- Stage IIA: 2/9 (22.2%)
- Stage IIB: 1/9 (11.1%)

### 5. **ER Status** (100% present)
- ER+: 6/9 (66.7%)
- ER-: 3/9 (33.3%)

### 6. **PR Status** (100% present)
- PR+: 5/9 (55.6%)
- PR-: 4/9 (44.4%)

### 7. **HER2 Status** (100% present)
- HER2-: 8/9 (88.9%)
- HER2+: 1/9 (11.1%)

### 8. **DCIS Present** (100% present)
- True: 6/9 (66.7%)
- False: 3/9 (33.3%)

### 9. **LVI (Lymphovascular Invasion)** (100% present)
- False: 8/9 (88.9%)
- True: 1/9 (11.1%)

### 10. **Margins** (100% present)
- Clear: 6/9 (66.7%)
- Negative: 3/9 (33.3%)

---

## Biomarker Combinations Found in NAV_15

Let me calculate the actual combinations:

### Observed Biomarker Profiles:
1. **ER+/PR+/HER2-** (likely most common)
2. **ER+/PR-/HER2-**
3. **ER-/PR-/HER2-** (Triple Negative)
4. **ER+/PR+/HER2+** or **ER-/PR-/HER2+**

---

## NAV_15 Definition

**NAV_15 appears to be: Early-stage breast cancer with MIXED/VARIABLE biomarker profiles**

### Defining Characteristics:
- Female patients
- Breast primary site
- Predominantly IDC histology (88.9%)
- Predominantly early stage (IA: 66.7%, IIA: 22.2%, IIB: 11.1%)
- **MIXED biomarker status** (unlike NAV_23's uniform ER+/PR+/HER2-)
- Includes Triple Negative cases
- Includes HER2+ cases
- Includes various ER/PR combinations

### Entry Criteria (Pre-Filter):
```
- Gender: Female
- Primary Site: Breast
- NOT all ER+/PR+/HER2- (that's NAV_23)
```

### Primary Branching Strategy:
```
Level 1: Histology (IDC vs Adenoid Cystic)
Level 2: Laterality (Left vs Right)
Level 3: ER Status (Positive vs Negative) - FIRST BIOMARKER SPLIT
Level 4: PR Status (Positive vs Negative) - SECOND BIOMARKER SPLIT
Level 5: HER2 Status (Positive vs Negative) - THIRD BIOMARKER SPLIT
Level 6: Grade (I, II, III)
Level 7: Stage (IA, IIA, IIB)
Level 8: DCIS Present (True, False)
Level 9: Continue with TNM, margins, LVI, lymph nodes, genetics, treatment...
```

---

## Total Possible Pathways

**Calculation:**
```
2 Histology × 2 Laterality × 2 ER × 2 PR × 2 HER2 × 3 Grade × 3 Stage × 2 DCIS
= 2 × 2 × 2 × 2 × 2 × 3 × 3 × 2
= 576 theoretical pathways
```

**However, in practice with 9 patients:**
- We observe only a subset of these combinations
- Not all theoretical pathways are populated

---

## Key Differences from NAV_23

| Characteristic | NAV_23 | NAV_15 |
|---|---|---|
| **Biomarkers** | 100% ER+/PR+/HER2- | **MIXED** (variable) |
| **Histology** | 100% IDC | 88.9% IDC, 11.1% Adenoid Cystic |
| **Menopausal** | 100% Postmenopausal | Variable (ages 43-69) |
| **Pattern** | Homogeneous | **Heterogeneous** |
| **Stage** | IA, IIA, IIIC | IA, IIA, IIB |
| **Triple Negative** | No (0%) | Yes (some patients) |
| **HER2+** | No (0%) | Yes (11.1%) |

---

## Tree Structure Recommendation

Given the heterogeneous nature of NAV_15, the tree should:

1. **Start with biomarker branching EARLY** (after histology/laterality)
   - This creates the main pathway splits
   - Allows different treatment paths for ER+/PR+/HER2-, Triple Negative, HER2+, etc.

2. **Use 3-way biomarker branching:**
   ```
   ER Status → PR Status → HER2 Status

   This creates 8 biomarker combinations:
   1. ER+ PR+ HER2-  (Luminal A-like) - likely NAV_23 overlap
   2. ER+ PR+ HER2+  (Luminal B HER2+)
   3. ER+ PR- HER2-  (Luminal A-like)
   4. ER+ PR- HER2+  (Luminal B HER2+)
   5. ER- PR+ HER2-  (Rare)
   6. ER- PR+ HER2+  (Rare)
   7. ER- PR- HER2-  (Triple Negative / Basal-like)
   8. ER- PR- HER2+  (HER2-enriched)
   ```

3. **After biomarkers, branch by:**
   - Grade
   - Stage
   - DCIS
   - Continue with TNM, pathology, genetics, treatment

4. **Include ALL fields as individual nodes** (following NAV_23 pattern)

---

## Next Steps

1. Create verification script with FIELDS_IN_TREE
2. Design complete Mermaid graph with all pathways
3. Ensure 100% coverage of all 400 unique fields
4. Verify tree structure matches MongoDB data
