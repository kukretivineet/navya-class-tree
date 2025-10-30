# Prompt: Create Production Classification Tree for NAV Class

## Objective
Create a production-ready branching decision tree for a specific NAV classification class that will serve as an automated patient routing schema. The tree must represent ALL atomic facts from MongoDB (excluding notes/descriptions) and identify the defining pattern for that class.

**⚠️ CRITICAL REQUIREMENTS:**
1. **ALWAYS use `<ultrathink>` mode when analyzing patterns** (Step 3, Steps 5-6)
2. **ALL files must be organized in `class_content/nav_XX/` folder**
3. **MUST achieve 100% field coverage** (verified by script)

---

**IMPORTANT: File Organization**
All files for each NAV class MUST be organized in a dedicated folder:
```
class_content/
  └── nav_XX/          # Replace XX with class number (e.g., nav_1, nav_9, nav_15, nav_23)
      ├── nav_XX_branching_tree.md
      ├── nav_XX_pattern_analysis.json
      ├── nav_XX_pattern_summary.md
      ├── nav_XX.json  (patient data)
      ├── nav_XX_tree_coverage_report.txt
      ├── scripts/
      │   ├── extract_nav_XX_patients.py
      │   ├── analyze_nav_XX_pattern.py
      │   └── verify_nav_XX_tree_coverage.py
      └── README.md
```

---

## Step 0: Create Class Folder Structure

**Before starting analysis, create the folder structure:**

```bash
# For NAV_1 (replace with your target class)
mkdir -p class_content/nav_1/scripts
```

**All subsequent files MUST be created inside `class_content/nav_XX/` directory.**

---

## Step 1: Identify the Target Class

**Input Required:**
- Target classification class (e.g., NAV_1, NAV_9, NAV_15, NAV_23, etc.)
- Path to `src/data/caseid_classes.json` file containing case_id to class mappings

**Task:**
1. Create class folder: `class_content/nav_XX/`
2. Extract all case IDs that belong to the target class from `src/data/caseid_classes.json`

---

## Step 2: Fetch Patient Data from MongoDB

**MongoDB Configuration:**
```
MONGODB_URI: mongodb://localhost:27017
DATABASE: navya_kb
COLLECTION: patient_atomic_facts
```

**Task:**
1. Fetch ALL atomic facts for the identified case IDs from MongoDB
2. **EXCLUDE** the following field types (these are NOT atomic facts):
   - Notes: `oncology_note`, `clinical_note`, `pathology_note`, `note`, `smoking_note`
   - Descriptions: `clinical_context`, `description`, `oncotype_dx_description`, `details`, `general_condition`, `abnormal_ipsilateral_mammogram`, `current_plan`, `dcis_description`
   - Any other free-text narrative fields

3. **INCLUDE** all structured atomic fact fields such as:
   - Demographics: `age`, `gender`, `menopausal_status`
   - Biomarkers: `er`, `pr`, `her2`, `ki67_percentage`
   - Clinical: `stage`, `grade`, `histology`, `laterality`
   - Pathology: `margins`, `lvi`, `lymph_nodes_positive`
   - Genetics: `brca1`, `brca2`, `oncotype_dx_score`
   - Treatment: `surgery_name`, `therapy_regimen`
   - All other structured data fields

---

## Step 3: Analyze Patient Pattern ⚠️ **MUST USE `<ultrathink>` MODE**

**⚠️ CRITICAL: Use `<ultrathink>` mode for pattern analysis to ensure no details are missed!**

This is a complex analytical task that requires deep thinking to identify:
- 100% common characteristics (entry criteria)
- Branching decision points
- Field frequency distributions
- Pathway calculations

**Without `<ultrathink>` mode, you may miss critical patterns!**

---

**Critical Analysis Task:**

For each atomic fact field across ALL patients in the class:

1. **Calculate frequency:**
   - What percentage of patients have this field?
   - What are the unique values for this field?
   - Is there a dominant value (e.g., 100% have ER+)?

2. **Identify 100% common characteristics:**
   These define the **ENTRY CRITERIA** for the class.

   Example from NAV_23:
   ```
   100% of patients have:
   - Gender: Female
   - Menopausal Status: Postmenopausal
   - Histology: IDC (Invasive Ductal Carcinoma)
   - ER Status: Positive
   - PR Status: Positive
   - HER2 Status: Negative
   ```

3. **Identify branching points (decision nodes):**
   Fields with multiple values that split patients into distinct pathways.

   Example from NAV_23:
   ```
   Branching fields:
   - Laterality: Left (n=3), Right (n=3), Bilateral (n=1)
   - Grade: II (n=4), III (n=3)
   - Stage: IA (n=4), IIA (n=2), IIIC (n=1)
   - DCIS Present: True (n=5), False (n=2)
   - Oncotype Risk: Low (n=2), Intermediate (n=2), High (n=3)
   ```

4. **Create pattern summary:**
   ```
   Class Definition: [What makes this class unique]
   Entry Criteria: [100% common fields - these are pre-filters]
   Primary Branches: [Main decision points that split pathways]
   Total Possible Pathways: [Calculate combinations]
   ```

---

## Step 4: Design Tree Structure

**Hierarchical Organization:**

```
Level 1: Entry Criteria (Pre-filter)
  ↓
Level 2: Demographics (age, gender if not in entry criteria)
  ↓
Level 3: History (family, social, medical, reproductive)
  ↓
Level 4: Clinical Presentation (complaints, ECOG, BIRADS)
  ↓
Level 5: PRIMARY BRANCHING STARTS HERE
  ├─ Laterality (if applicable)
  ├─ Grade
  ├─ Stage
  ├─ DCIS Present
  ↓
Level 6: Biomarkers (INDIVIDUAL FIELDS)
  ├─ er (ER Status)
  ├─ er_ihc (ER IHC %)
  ├─ pr (PR Status)
  ├─ pr_ihc (PR IHC %)
  ├─ her2 (HER2 Status)
  ├─ her2_ihc (HER2 IHC)
  └─ her2_fish (HER2 FISH)
  ↓
Level 7: Additional Biomarkers
  ├─ ki67_percentage
  ├─ modified_bloom_richardson_score (MRBS)
  ↓
Level 8: TNM Staging
  ├─ clinical_tnm / pathological_tnm
  ├─ t, n, m components
  ↓
Level 9: Pathology Details
  ├─ margins
  ├─ lvi (lymphovascular invasion)
  ├─ tumor size, focality, etc.
  ↓
Level 10: Lymph Nodes
  ├─ lymph_nodes_positive
  ├─ lymph_nodes_resected
  ↓
Level 11: Genetic Testing
  ├─ brca1, brca2, tp53, chek2, palb2, other_genes
  ├─ oncotype_dx_score, oncotype_dx_risk
  ↓
Level 12: Laboratory
  ├─ cbc, lft, rft, hemoglobin, ef_percentage
  ↓
Level 13: Treatment
  ├─ surgery_name, surgery_date
  ├─ therapy_regimen
  └─ treatment dates
```

**CRITICAL RULES:**

1. **Every atomic fact must appear as an individual field** - NO combined labels
   - ❌ WRONG: `[Biomarkers: ER+/PR+/HER2-]`
   - ✅ CORRECT: Individual nodes for `er`, `pr`, `her2` with their nested values

2. **True branching** - Each decision point creates separate downstream paths
   - Each pathway must be FULLY expanded with all fields
   - No truncation or shortcuts

3. **Clinical workflow order** - Follow natural diagnostic/treatment progression

4. **Nested field values** - Show what data each field contains
   - Example: `er` field contains `{status: 'positive', ihc: '3+', percentage: 95}`
   - Tree should show: `ER Status` → `ER IHC %`

---

## Step 5: Create Mermaid Graph

**File Structure:**

```markdown
# NAV_XX Breast Cancer - Production Classification Schema

## Overview
This is a **production-ready classification schema** for automated patient routing into NAV_XX.

### NAV_XX Entry Criteria (Pre-Filter)
All patients entering this tree MUST satisfy:
- ✓ [Criterion 1 from 100% common pattern]
- ✓ [Criterion 2 from 100% common pattern]
- ✓ [Criterion 3 from 100% common pattern]
- ✓ [Criterion 4 from 100% common pattern]

Patients not meeting ALL criteria should be routed to other NAV classifications.

### Legend:
- 🔷 **Diamond** = Decision point (branches split here)
- 🟦 **Rectangle** = Data field or group
- Each decision value creates its own downstream path

---

```mermaid
graph TB
    START([NAV_XX: Entry Criteria Summary])

    %% Entry criteria fields
    START --> FIELD1[Field 1]
    START --> FIELD2[Field 2]

    %% Demographics
    START --> AGE[Age]

    %% History sections
    START --> FAM_HIST[Family History]
    FAM_HIST --> CANCER_HIST[Cancer History]

    %% PRIMARY BRANCHING
    START --> DECISION1{Primary Decision Point}

    %% Branch 1
    DECISION1 -->|Value1| BRANCH1[Branch 1]
    BRANCH1 --> DECISION2{Secondary Decision}

    %% Continue for ALL pathways...
    %% Each pathway must include ALL fields from MongoDB

    %% Styling
    classDef decision fill:#FFCDD2,stroke:#C62828,stroke-width:2px
    classDef field fill:#C8E6C9,stroke:#2E7D32,stroke-width:1px
    classDef endpoint fill:#FFF9C4,stroke:#F57F17,stroke-width:2px

    class DECISION1,DECISION2 decision
    class END1,END2 endpoint
\```

---

## Pathway Naming Convention:

Use consistent, descriptive node IDs that encode the pathway:

```
Format: [LATERALITY]_[GRADE]_[STAGE]_[DCIS]_[FIELD]

Examples:
- L_G2_IA_T  = Left, Grade 2, Stage IA, DCIS True
- R_G3_IIA   = Right, Grade 3, Stage IIA
- B_G2_IA    = Bilateral, Grade 2, Stage IA

For fields within pathways:
- ER_L_G2_IA_T     = ER Status for Left G2 IA DCIS+
- ER_IHC_L_G2_IA_T = ER IHC % for Left G2 IA DCIS+
- PR_L_G2_IA_T     = PR Status for Left G2 IA DCIS+
```

---

## Step 6: Create Verification Script

**Script Purpose:**
Verify that ALL atomic facts from MongoDB are represented in the tree.

**Script Structure:**

```python
#!/usr/bin/env python3
"""
Verify NAV_XX Tree Coverage
"""

import pymongo
import json
from collections import defaultdict

# MongoDB connection
MONGODB_URI = 'mongodb://localhost:27017'
MONGO_DATABASE = 'navya_kb'
MONGO_COLLECTION = 'patient_atomic_facts'

# Fields to EXCLUDE (notes/descriptions)
EXCLUDE_FIELDS = {
    'oncology_note', 'clinical_note', 'pathology_note', 'note', 'smoking_note',
    'clinical_context', 'description', 'oncotype_dx_description', 'details',
    'general_condition', 'abnormal_ipsilateral_mammogram', 'current_plan',
    'dcis_description'
}

# Fields currently in the branching tree
FIELDS_IN_TREE = {
    'age', 'gender', 'menopausal_status',
    'er', 'pr', 'her2', 'ki67_percentage',
    'stage', 'grade', 'histology', 'laterality',
    # ... ADD ALL FIELDS FROM YOUR TREE HERE ...
}

def get_navXX_case_ids():
    """Extract NAV_XX case IDs from caseid_classes.json"""
    with open('src/data/caseid_classes.json', 'r') as f:
        data = json.load(f)

    navXX_cases = []
    for entry in data:
        classes = entry.get('class', [])
        if 'NAV_XX' in classes:  # Replace XX with your class number
            navXX_cases.append(str(entry['case_id']))

    return navXX_cases

def fetch_navXX_facts(case_ids):
    """Fetch all atomic facts for NAV_XX patients from MongoDB"""
    client = pymongo.MongoClient(MONGODB_URI)
    db = client[MONGO_DATABASE]
    collection = db[MONGO_COLLECTION]

    facts = list(collection.find({
        'case_id': {'$in': case_ids},
        'field_name': {'$nin': list(EXCLUDE_FIELDS)}
    }))

    return facts

def analyze_coverage(facts):
    """Analyze which facts are covered in the tree"""
    field_data = defaultdict(lambda: {
        'category': None,
        'count': 0,
        'sample_values': set(),
        'case_ids': set()
    })

    for fact in facts:
        field_name = fact.get('field_name')
        category = fact.get('category')
        value = fact.get('value')
        case_id = fact.get('case_id')

        if field_name:
            field_data[field_name]['category'] = category
            field_data[field_name]['count'] += 1
            field_data[field_name]['case_ids'].add(case_id)

            if len(field_data[field_name]['sample_values']) < 5:
                val_str = str(value)[:100]
                field_data[field_name]['sample_values'].add(val_str)

    all_fields = set(field_data.keys())
    covered_fields = all_fields & FIELDS_IN_TREE
    missing_fields = all_fields - FIELDS_IN_TREE

    return field_data, covered_fields, missing_fields

def main():
    print("Verifying NAV_XX Branching Tree Coverage")

    # Get case IDs
    case_ids = get_navXX_case_ids()
    print(f"Found {len(case_ids)} NAV_XX patients")

    # Fetch facts
    facts = fetch_navXX_facts(case_ids)
    print(f"Fetched {len(facts)} facts")

    # Analyze
    field_data, covered_fields, missing_fields = analyze_coverage(facts)

    print(f"Coverage: {len(covered_fields)}/{len(field_data)} = {len(covered_fields)/len(field_data)*100:.1f}%")

    if missing_fields:
        print(f"❌ Missing {len(missing_fields)} fields:")
        for field in sorted(missing_fields):
            print(f"  - {field}")
    else:
        print("🎉 100% COVERAGE!")

if __name__ == '__main__':
    main()
```

---

## Step 7: Verification Checklist

Before finalizing the tree, verify:

- [ ] All case IDs for the class have been identified
- [ ] All atomic facts fetched from MongoDB (notes/descriptions excluded)
- [ ] Pattern analysis completed with 100% common characteristics identified
- [ ] Entry criteria clearly defined in tree documentation
- [ ] All branching decision points identified and implemented
- [ ] Every atomic fact field appears as individual node (not combined)
- [ ] All pathways fully expanded (no truncation)
- [ ] Verification script shows 100% coverage
- [ ] Tree follows clinical workflow order
- [ ] Mermaid syntax is valid (test in mermaid.live)
- [ ] Node naming convention is consistent
- [ ] Styling applied (decisions, fields, endpoints)

---

## Step 8: Generate Coverage Report

**Run verification and generate detailed report:**

```bash
python scripts/verify_navXX_tree_coverage.py
```

**Expected output:**
```
✅ Covered: XXX fields
❌ Missing: 0 fields
🎉 100% COVERAGE! All atomic facts are in the tree!
```

**Review report file:**
- Check all fields are marked as covered
- Verify sample values match MongoDB data
- Confirm no fields are missing

---

## Example: NAV_23 Results

**Pattern Identified:**
```
Class: NAV_23 (Most common breast cancer subtype: ER+/PR+/HER2- IDC)

Entry Criteria (100% common):
- Gender: Female
- Menopausal Status: Postmenopausal
- Histology: Invasive Ductal Carcinoma (IDC)
- ER Status: Positive
- PR Status: Positive
- HER2 Status: Negative

Primary Branches:
- Laterality: 3 options (Left, Right, Bilateral)
- Grade: 2 options (II, III)
- Stage: 3 options (IA, IIA, IIIC)
- DCIS: 2 options (Present, Absent)
- Oncotype: 3 options (Low, Intermediate, High)

Total Pathways: 3 × 2 × 3 × 2 = 36 base pathways
With Oncotype variations: 108 total pathways

Coverage: 106/106 fields = 100%
```

**Files Created in `class_content/nav_23/`:**
- `nav_23_branching_tree.md` - Main tree schema (413 lines)
- `nav_23.json` - Patient data (7 patients, 344 facts)
- `nav_23_pattern_summary.md` - Pattern analysis
- `nav_23_tree_coverage_report.txt` - Detailed coverage report (100%)
- `scripts/extract_nav_23_patients.py` - Data extraction script
- `scripts/analyze_nav_23_pattern.py` - Pattern analysis script
- `scripts/verify_nav_23_tree_coverage.py` - Verification script
- `README.md` - Documentation

## Example: NAV_15 Results

**Pattern Identified:**
```
Class: NAV_15 (Heterogeneous biomarker breast cancer)

Entry Criteria (100% common):
- Gender: Female
- Primary Site: Breast
- MIXED biomarker profiles (NOT uniform like NAV_23)

Molecular Subtypes:
- Luminal A (ER+/PR+/HER2-): 55.6%
- Triple Negative (ER-/PR-/HER2-): 22.2%
- HER2-enriched (ER-/PR-/HER2+): 11.1%
- ER+/PR-/HER2-: 11.1%

Primary Branches (biomarker-driven):
- Histology: 2 options (IDC, Adenoid Cystic)
- Laterality: 2 options (Left, Right)
- ER Status: 2 options (Positive, Negative)
- PR Status: 2 options (Positive, Negative)
- HER2 Status: 2 options (Positive, Negative)
- Grade: 3 options (I, II, III)
- Stage: 3 options (IA, IIA, IIB)
- DCIS: 2 options (Present, Absent)

Total Pathways: 2 × 2 × 2 × 2 × 2 × 3 × 3 × 2 = 576 theoretical pathways

Coverage: 400/400 fields = 100%
```

**Files Created in `class_content/nav_15/`:**
- `nav_15_branching_tree.md` - Main tree schema (697 lines)
- `nav_15.json` - Patient data (9 patients, 1134 facts)
- `nav_15_pattern_summary.md` - Pattern analysis
- `nav_15_tree_coverage_report.txt` - Detailed coverage report (100%)
- `scripts/extract_nav_15_patients.py` - Data extraction script
- `scripts/analyze_nav_15_pattern.py` - Pattern analysis script
- `scripts/verify_nav_15_tree_coverage.py` - Verification script (400 fields)

---

## Common Pitfalls to Avoid

1. **❌ Combining fields into single labels**
   - Don't create: `[Biomarkers: ER+/PR+/HER2-]`
   - Instead: Separate nodes for `er`, `pr`, `her2`

2. **❌ Truncating pathways**
   - Don't write: "Continue similar pattern for other grades..."
   - Instead: Expand ALL pathways completely

3. **❌ Including notes/descriptions**
   - Exclude all free-text fields
   - Only include structured atomic facts

4. **❌ Missing nested field values**
   - MongoDB field `er` contains `{status, ihc, percentage}`
   - Show all sub-components as separate nodes

5. **❌ Verification script only checking field list**
   - Don't just maintain FIELDS_IN_TREE list
   - Actually verify fields exist as nodes in tree

6. **❌ Ignoring clinical workflow**
   - Don't order fields randomly
   - Follow diagnostic → pathology → genetics → treatment flow

---

## Deliverables

For each NAV class, create the following files inside `class_content/nav_XX/`:

1. **`class_content/nav_XX/nav_XX_branching_tree.md`**
   - Complete Mermaid graph
   - Entry criteria documentation
   - Legend and instructions
   - MongoDB field coverage documentation

2. **`class_content/nav_XX/scripts/verify_nav_XX_tree_coverage.py`**
   - Verification script
   - Coverage analysis
   - Report generation
   - FIELDS_IN_TREE with all atomic facts

3. **`class_content/nav_XX/nav_XX_tree_coverage_report.txt`**
   - Coverage summary (must show 100%)
   - Field-by-field breakdown
   - Missing fields list (should be empty)

4. **`class_content/nav_XX/nav_XX_pattern_summary.md`**
   - Detailed pattern analysis
   - Patient characteristics
   - Statistical breakdown
   - 100% common characteristics
   - Branching decision points

5. **`class_content/nav_XX/nav_XX.json`**
   - All patient data from MongoDB
   - Organized by case_id
   - Excludes notes/descriptions

6. **`class_content/nav_XX/scripts/extract_nav_XX_patients.py`**
   - Script to fetch patient data from MongoDB
   - Saves to nav_XX.json

7. **`class_content/nav_XX/scripts/analyze_nav_XX_pattern.py`**
   - Pattern analysis script
   - Identifies 100% common fields
   - Identifies branching points

8. **`class_content/nav_XX/README.md`**
   - Overview of NAV_XX classification
   - File descriptions
   - How to run scripts
   - Quick reference

---

## Usage Instructions

**To create a tree for a new class (e.g., NAV_1):**

### Step-by-Step Process:

1. **Create folder structure:**
   ```bash
   mkdir -p class_content/nav_1/scripts
   ```

2. **Extract case IDs for NAV_1:**
   ```bash
   grep -r "NAV_1" src/data/caseid_classes.json
   ```

3. **Create extraction script:**
   ```bash
   # Copy template and modify
   cp class_content/nav_23/scripts/extract_nav_23_patients.py class_content/nav_1/scripts/extract_nav_1_patients.py
   # Edit script: Change NAV_23 → NAV_1
   # Update output path: classification_patients/nav_23.json → class_content/nav_1/nav_1.json
   ```

4. **Run extraction:**
   ```bash
   cd class_content/nav_1
   python scripts/extract_nav_1_patients.py
   ```

5. **Create pattern analysis script:**
   ```bash
   cp ../nav_23/scripts/analyze_nav_23_pattern.py scripts/analyze_nav_1_pattern.py
   # Edit script: Update file paths and class name
   ```

6. **Analyze pattern (⚠️ MUST use `<ultrathink>` mode):**
   ```bash
   python scripts/analyze_nav_1_pattern.py
   ```

   **IMPORTANT:** When analyzing the output and identifying patterns, use `<ultrathink>` mode to:
   - Identify ALL 100% common characteristics
   - Find ALL branching decision points
   - Calculate total possible pathways
   - Understand what makes this NAV class unique

   Example:
   ```
   <ultrathink>
   Let me analyze the NAV_1 pattern carefully...
   [Deep analysis of biomarkers, stages, grades, etc.]
   </ultrathink>
   ```

7. **Create branching tree:**
   - Read `nav_1_pattern_summary.md` to understand defining characteristics
   - Create `nav_1_branching_tree.md` following NAV_23 structure
   - Include ALL atomic fact fields as individual nodes
   - Ensure biomarker fields are separate: er.status, er.ihc, er.percentage, etc.

8. **Create verification script:**
   ```bash
   cp ../nav_23/scripts/verify_nav_23_tree_coverage.py scripts/verify_nav_1_tree_coverage.py
   # Edit script:
   # - Change function names: get_nav23_case_ids() → get_nav1_case_ids()
   # - Update file paths to class_content/nav_1/
   # - Update FIELDS_IN_TREE with all unique fields from nav_1.json
   ```

9. **Run verification:**
   ```bash
   python scripts/verify_nav_1_tree_coverage.py
   ```

10. **Review coverage report:**
    ```bash
    cat nav_1_tree_coverage_report.txt
    # Must show: 🎉 100% COVERAGE!
    ```

### Complete Command Sequence (NAV_1 Example):

```bash
# Create folder
mkdir -p class_content/nav_1/scripts

# Navigate to class folder
cd class_content/nav_1

# Create extraction script (from template)
cat > scripts/extract_nav_1_patients.py << 'EOF'
#!/usr/bin/env python3
import pymongo
import json

MONGODB_URI = 'mongodb://localhost:27017'
EXCLUDE_FIELDS = {
    'oncology_note', 'clinical_note', 'pathology_note', 'note', 'smoking_note',
    'clinical_context', 'description', 'oncotype_dx_description', 'details',
    'general_condition', 'abnormal_ipsilateral_mammogram', 'current_plan',
    'dcis_description'
}

def get_nav1_case_ids():
    with open('../../src/data/caseid_classes.json', 'r') as f:
        data = json.load(f)
    return [str(e['case_id']) for e in data if 'NAV_1' in e.get('class', [])]

# ... (rest of script)
EOF

# Run extraction
python scripts/extract_nav_1_patients.py

# Analyze pattern
python scripts/analyze_nav_1_pattern.py

# Create tree (manual step - follow NAV_23 template)

# Verify coverage
python scripts/verify_nav_1_tree_coverage.py

# Return to project root
cd ../..
```

### File Path Reference:

All NAV_1 files should be at:
- Tree: `class_content/nav_1/nav_1_branching_tree.md`
- Data: `class_content/nav_1/nav_1.json`
- Scripts: `class_content/nav_1/scripts/*.py`
- Reports: `class_content/nav_1/nav_1_*.txt`

---

## Success Criteria

✅ Tree is considered complete when:
- ✅ **Folder created**: `class_content/nav_XX/` with scripts subfolder
- ✅ **100% coverage**: All atomic facts from MongoDB are represented
- ✅ **All pathways expanded**: No truncation or shortcuts
- ✅ **Entry criteria defined**: Clearly documented in tree
- ✅ **Verification passes**: Script confirms 100% coverage
- ✅ **Mermaid renders**: Graph displays without errors
- ✅ **Clinical workflow**: Follows diagnostic → treatment order
- ✅ **Individual fields**: All biomarker fields separated (er.status, er.ihc, etc.)
- ✅ **All files organized**: Everything in class_content/nav_XX/ folder

---

## Quick Reference: Folder Structure

```
class_problem/
├── class_content/
│   ├── nav_1/
│   │   ├── nav_1_branching_tree.md           ← Main tree
│   │   ├── nav_1.json                        ← Patient data
│   │   ├── nav_1_pattern_summary.md          ← Pattern analysis
│   │   ├── nav_1_tree_coverage_report.txt    ← Coverage report
│   │   ├── scripts/
│   │   │   ├── extract_nav_1_patients.py     ← Fetch from MongoDB
│   │   │   ├── analyze_nav_1_pattern.py      ← Pattern analysis
│   │   │   └── verify_nav_1_tree_coverage.py ← Verify 100%
│   │   └── README.md                         ← Documentation
│   ├── nav_9/
│   │   └── (same structure)
│   ├── nav_15/
│   │   ├── nav_15_branching_tree.md
│   │   ├── nav_15.json
│   │   ├── nav_15_pattern_summary.md
│   │   ├── nav_15_tree_coverage_report.txt
│   │   └── scripts/
│   │       ├── extract_nav_15_patients.py
│   │       ├── analyze_nav_15_pattern.py
│   │       └── verify_nav_15_tree_coverage.py
│   └── nav_23/
│       └── (same structure)
├── src/
│   └── data/
│       └── caseid_classes.json               ← Source mappings
├── PROMPT_CREATE_CLASSIFICATION_TREE.md      ← This file
└── README.md
```

---

## Quick Start Checklist

When starting a new NAV class (e.g., NAV_1):

1. ☐ Create folder: `mkdir -p class_content/nav_1/scripts`
2. ☐ Extract case IDs from caseid_classes.json
3. ☐ Create extraction script → Run → Get nav_1.json
4. ☐ Create analysis script → Run → Get pattern summary
5. ☐ **⚠️ USE `<ultrathink>` MODE** → Identify 100% common characteristics (entry criteria)
6. ☐ **⚠️ USE `<ultrathink>` MODE** → Identify branching decision points
7. ☐ Create branching tree .md file with ALL 400+ fields
8. ☐ Create verification script with FIELDS_IN_TREE
9. ☐ Run verification → Must show 100% coverage
10. ☐ Create README.md with class overview

**CRITICAL REMINDERS:**
- ⚠️ **ALWAYS use `<ultrathink>` mode when analyzing patterns (Steps 5-6)**
- 📁 **All files MUST be in `class_content/nav_XX/` folder**
- ✅ **Must achieve 100% field coverage**
