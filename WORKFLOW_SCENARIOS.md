# NAV_666 Workflow: Two Scenarios Explained

## Overview

There are **two distinct workflows** depending on whether you've seen the class before:

1. **Verification Mode** (Class exists): Use existing NAV_666 tree to verify/validate the patient
2. **Generation Mode** (Class is new): Create the NAV_666 tree for the first time

---

## Scenario 1: Patient with EXISTING NAV_666 Tree

### Use Case
> "We already have a sub-tree for NAV_666. A new patient arrives with class label NAV_666. We want to verify/validate this patient against the existing tree."

### Workflow

```
┌─────────────────────────────────────────────────────────────┐
│                    VERIFICATION WORKFLOW                     │
│                  (Tree Already Exists)                       │
└─────────────────────────────────────────────────────────────┘

INPUT:
  - New Patient Data (JSON with medical_data)
  - Class Label: NAV_666
  - Existing Tree: output/breast_cancer/trees/NAV_666.json

    │
    ▼
┌─────────────────────────────────────────────────────────────┐
│ STEP 1: Load Existing Tree                                  │
│  • Read: output/breast_cancer/trees/NAV_666.json           │
│  • Parse tree structure (checks, expected values)           │
└─────────────────────────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────────────────────────┐
│ STEP 2: Flatten Patient Data                                │
│  • Extract key-value pairs from patient JSON                │
│  • Example: "ER Status": "Negative"                         │
└─────────────────────────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────────────────────────┐
│ STEP 3: Parse Through Tree (Sequential Checks)              │
│  • Check 1: ER Status = Negative? → Patient has "Negative"  │
│  •   → ✓ PASS, proceed to Check 2                          │
│  • Check 2: HER2 Status = Negative? → Patient has "Positive"│
│  •   → ✗ FAIL, stop here                                   │
└─────────────────────────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────────────────────────┐
│ STEP 4: Generate Verification Report                        │
│  • Result: FAILED at Check 2                                │
│  • Expected: HER2 Status = Negative                         │
│  • Actual: HER2 Status = Positive                           │
│  • Action: Flag potential misclassification                 │
└─────────────────────────────────────────────────────────────┘
    │
    ▼
OUTPUT:
  - Verification Report (JSON/Markdown)
  - Status: PASS or FAIL
  - Failed Check Details (if any)
```

### Example: Verification in Action

#### Existing Tree (NAV_666.json)
```json
{
  "class_name": "NAV_666",
  "tree": {
    "checks": [
      {
        "step": 1,
        "field": "Estrogen Receptors ER - Status",
        "expected_value": "Negative",
        "operator": "equals"
      },
      {
        "step": 2,
        "field": "HER 2 NEU Receptors - Status",
        "expected_value": "Negative",
        "operator": "equals"
      },
      {
        "step": 3,
        "field": "Breast Cancer Laterality",
        "expected_value": "Left",
        "operator": "equals"
      },
      {
        "step": 4,
        "field": "Current Diagnosis",
        "expected_value": "Locally Advanced Breast Cancer",
        "operator": "equals"
      }
    ]
  }
}
```

#### New Patient Data
```json
{
  "case_id": "99999",
  "class": "NAV_666",
  "medical_data": {
    "Oncology History": {
      "Estrogen Receptors ER - Status": "Negative",
      "HER 2 NEU Receptors - Status": "Negative",
      "Breast Cancer Laterality": "Left",
      "Current Diagnosis": "Locally Advanced Breast Cancer"
    }
  }
}
```

#### Verification Process
```python
# Pseudocode
def verify_patient(patient_data, tree):
    results = []

    for check in tree["checks"]:
        field = check["field"]
        expected = check["expected_value"]
        actual = patient_data.get(field)

        if actual == expected:
            results.append({
                "step": check["step"],
                "field": field,
                "status": "PASS",
                "expected": expected,
                "actual": actual
            })
        else:
            results.append({
                "step": check["step"],
                "field": field,
                "status": "FAIL",
                "expected": expected,
                "actual": actual
            })
            break  # Stop at first failure

    return {
        "overall_status": "PASS" if all(r["status"] == "PASS" for r in results) else "FAIL",
        "checks": results
    }
```

#### Verification Output
```json
{
  "case_id": "99999",
  "class_label": "NAV_666",
  "overall_status": "PASS",
  "checks": [
    {
      "step": 1,
      "field": "Estrogen Receptors ER - Status",
      "status": "PASS",
      "expected": "Negative",
      "actual": "Negative"
    },
    {
      "step": 2,
      "field": "HER 2 NEU Receptors - Status",
      "status": "PASS",
      "expected": "Negative",
      "actual": "Negative"
    },
    {
      "step": 3,
      "field": "Breast Cancer Laterality",
      "status": "PASS",
      "expected": "Left",
      "actual": "Left"
    },
    {
      "step": 4,
      "field": "Current Diagnosis",
      "status": "PASS",
      "expected": "Locally Advanced Breast Cancer",
      "actual": "Locally Advanced Breast Cancer"
    }
  ],
  "message": "Patient verified as NAV_666 ✓"
}
```

### Code Structure (Verification Mode)

```python
# src/verifier.py

class TreeVerifier:
    def __init__(self, tree_path):
        self.tree = self.load_tree(tree_path)

    def load_tree(self, path):
        with open(path, 'r') as f:
            return json.load(f)

    def verify_patient(self, patient_data):
        """
        Parse through the tree checks sequentially.
        Stop at first failure.
        """
        patient_facts = self.flatten_patient_data(patient_data)
        results = []

        for check in self.tree["tree"]["checks"]:
            field = check["field"]
            expected_value = check["expected_value"]
            actual_value = patient_facts.get(field)

            passed = (actual_value == expected_value)

            results.append({
                "step": check["step"],
                "field": field,
                "status": "PASS" if passed else "FAIL",
                "expected": expected_value,
                "actual": actual_value
            })

            if not passed:
                break  # Stop at first failure

        overall_status = "PASS" if all(r["status"] == "PASS" for r in results) else "FAIL"

        return {
            "overall_status": overall_status,
            "checks": results
        }

    def flatten_patient_data(self, patient_data):
        """Extract key-value pairs from nested JSON"""
        facts = {}
        for section, fields in patient_data.get("medical_data", {}).items():
            if isinstance(fields, dict):
                facts.update(fields)
        return facts
```

### When to Use Verification Mode?

- **Production System**: New patients arrive, you want to validate their class assignment
- **Quality Assurance**: Check if patients labeled NAV_666 actually match the NAV_666 profile
- **Anomaly Detection**: Find patients that don't fit their assigned class (potential misclassification)
- **Automated Validation**: Run nightly jobs to verify all patient-class assignments

---

## Scenario 2: FIRST TIME Seeing NAV_666 (Generate Tree)

### Use Case
> "NAV_666 is a new class we've never seen before. We have 5 patients labeled NAV_666. We need to CREATE the verification tree for the first time."

### Workflow

```
┌─────────────────────────────────────────────────────────────┐
│                    GENERATION WORKFLOW                       │
│                  (First Time Seeing Class)                   │
└─────────────────────────────────────────────────────────────┘

INPUT:
  - Patient Data: 5 patients with class label NAV_666
  - No existing tree for NAV_666

    │
    ▼
┌─────────────────────────────────────────────────────────────┐
│ PHASE 1: Data Extraction & Preprocessing                    │
│  • Parse all 5 patients' JSON data                          │
│  • Flatten nested key-value pairs                           │
│  • Normalize values ("Negative" vs "negative")              │
└─────────────────────────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────────────────────────┐
│ PHASE 2: Pattern Discovery (LLM-Assisted)                   │
│  • N=5 → Use Tier 2 Strategy (Limited Patients)            │
│  • Find Consensus Facts (100% agreement across 5 patients)  │
│  • Find Majority Facts (≥80% agreement)                     │
│  • Ask LLM to rank facts by clinical importance             │
└─────────────────────────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────────────────────────┐
│ PHASE 3: Tree Construction                                   │
│  • Select top 6 discriminating facts                        │
│  • Build sequential checks (if-else structure)              │
│  • Simplify: Remove redundant checks                        │
└─────────────────────────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────────────────────────┐
│ PHASE 4: Validation & Output                                 │
│  • Test tree on all 5 patients (should all pass)           │
│  • LLM reviews tree for clinical soundness                  │
│  • Export: JSON + Markdown + Mermaid diagram                │
└─────────────────────────────────────────────────────────────┘
    │
    ▼
OUTPUT:
  - NAV_666.json (tree file)
  - NAV_666.md (documentation)
  - NAV_666_tree.mmd (Mermaid diagram)

  SAVED TO: output/breast_cancer/trees/NAV_666.*
```

### Example: Generation in Action

#### Input: 5 Patients with Class NAV_666

**Patient 1:**
```json
{
  "case_id": "52212",
  "class": "NAV_666",
  "medical_data": {
    "Oncology History": {
      "Estrogen Receptors ER - Status": "Negative",
      "HER 2 NEU Receptors - Status": "Negative",
      "Breast Cancer Laterality": "Left",
      "Current Diagnosis": "Locally Advanced Breast Cancer",
      "Cancer Grade": "II",
      "Clinical TNM Stage": "Stage IIIB - T4 N1 M0"
    }
  }
}
```

**Patients 2-5:** Similar data (with variations)

#### Phase 1: Flatten Data

```python
# All facts extracted from 5 patients
all_facts = [
    {
        "ER_Status": "Negative",
        "HER2_Status": "Negative",
        "Laterality": "Left",
        "Current_Diagnosis": "Locally Advanced Breast Cancer",
        "Grade": "II",
        "TNM_Stage": "Stage IIIB - T4 N1 M0"
    },
    {
        "ER_Status": "Negative",
        "HER2_Status": "Negative",
        "Laterality": "Left",
        "Current_Diagnosis": "Locally Advanced Breast Cancer",
        "Grade": "III",  # Different
        "TNM_Stage": "Stage IIIB - T4 N1 M0"
    },
    # ... (3 more patients)
]
```

#### Phase 2: Pattern Discovery

```python
# Consensus Facts (100% agreement)
consensus_facts = {
    "ER_Status": "Negative",           # 5/5 patients
    "HER2_Status": "Negative",         # 5/5 patients
    "Laterality": "Left",              # 5/5 patients
    "Current_Diagnosis": "Locally Advanced Breast Cancer"  # 5/5 patients
}

# Majority Facts (≥80%)
majority_facts = {
    "TNM_Stage": "Stage IIIB - T4 N1 M0"  # 4/5 patients (80%)
}

# Variable Facts (<80%)
variable_facts = {
    "Grade": ["II", "III", "II", "III", "I"]  # No consensus
}
```

**LLM Prompt:**
```
You are an expert oncologist. Analyze these facts for NAV_666 (5 patients):

Consensus Facts (100%):
1. ER_Status: Negative (5/5)
2. HER2_Status: Negative (5/5)
3. Laterality: Left (5/5)
4. Current_Diagnosis: Locally Advanced Breast Cancer (5/5)

Majority Facts (80%):
5. TNM_Stage: Stage IIIB - T4 N1 M0 (4/5)

Variable Facts (<80%):
6. Grade: II (2/5), III (2/5), I (1/5)

Task:
1. Rank the consensus facts by importance for verifying NAV_666
2. Should we include the majority fact (TNM_Stage)?
3. Ignore variable facts (Grade)?
4. Return top 6 facts in order

Consider:
- Clinical relevance (is this unique to NAV_666?)
- Diagnostic value (does it discriminate this class?)
- Reliability (is it consistently measurable?)
```

**LLM Response:**
```json
{
  "ranked_facts": [
    {
      "rank": 1,
      "field": "Current_Diagnosis",
      "value": "Locally Advanced Breast Cancer",
      "importance": 0.98,
      "justification": "Stage IIIB is the primary discriminator, defines 'locally advanced'"
    },
    {
      "rank": 2,
      "field": "ER_Status",
      "value": "Negative",
      "importance": 0.95,
      "justification": "ER negativity is critical for triple-negative subtype"
    },
    {
      "rank": 3,
      "field": "HER2_Status",
      "value": "Negative",
      "importance": 0.93,
      "justification": "HER2 negativity completes triple-negative profile"
    },
    {
      "rank": 4,
      "field": "Laterality",
      "value": "Left",
      "importance": 0.70,
      "justification": "Left-sided presentation, though may be incidental"
    },
    {
      "rank": 5,
      "field": "TNM_Stage",
      "value": "Stage IIIB - T4 N1 M0",
      "importance": 0.65,
      "justification": "Specific stage detail, 80% consensus suggests importance"
    }
  ],
  "clinical_notes": "NAV_666 appears to be triple-negative (ER-/HER2-), left-sided, locally advanced (Stage IIIB) breast cancer. Grade is variable and should not be used for verification."
}
```

#### Phase 3: Tree Construction

```python
# Build tree from ranked facts
tree = {
    "class_name": "NAV_666",
    "cancer_type": "breast_cancer",
    "patient_count": 5,
    "tree": {
        "checks": [
            {
                "step": 1,
                "field": "Current Diagnosis",
                "expected_value": "Locally Advanced Breast Cancer",
                "frequency": "100%",
                "importance_score": 0.98
            },
            {
                "step": 2,
                "field": "Estrogen Receptors ER - Status",
                "expected_value": "Negative",
                "frequency": "100%",
                "importance_score": 0.95
            },
            {
                "step": 3,
                "field": "HER 2 NEU Receptors - Status",
                "expected_value": "Negative",
                "frequency": "100%",
                "importance_score": 0.93
            },
            {
                "step": 4,
                "field": "Breast Cancer Laterality",
                "expected_value": "Left",
                "frequency": "100%",
                "importance_score": 0.70
            },
            {
                "step": 5,
                "field": "Clinical TNM Stage",
                "expected_value": "Stage IIIB - T4 N1 M0",
                "frequency": "80%",
                "importance_score": 0.65
            }
        ]
    },
    "metadata": {
        "generation_date": "2025-10-27",
        "validation_accuracy": "100%",
        "tree_depth": 5,
        "tier": "Tier 2 (N=2-5)",
        "llm_model": "claude-sonnet-3.5"
    }
}
```

#### Phase 4: Validation

```python
# Test tree on all 5 patients
for patient in all_5_patients:
    result = verify_patient(patient, tree)
    assert result["overall_status"] == "PASS", f"Patient {patient['case_id']} failed!"

# All 5 patients passed ✓
```

**LLM Tree Review Prompt:**
```
Review this verification tree for NAV_666:

Tree:
1. Current Diagnosis = "Locally Advanced Breast Cancer" (100%)
2. ER Status = "Negative" (100%)
3. HER2 Status = "Negative" (100%)
4. Laterality = "Left" (100%)
5. TNM Stage = "Stage IIIB - T4 N1 M0" (80%)

Questions:
1. Are these checks clinically sound?
2. Is the order logical (most important first)?
3. Are any checks redundant?
4. What's the false positive risk?

Suggest improvements.
```

**LLM Review Response:**
```
REVIEW:
1. Clinically Sound: YES
   - Triple-negative + locally advanced is a valid subtype
   - All checks are measurable and reliable

2. Logical Order: YES
   - Stage/diagnosis first (defines "locally advanced")
   - Receptor status second (defines "triple-negative")
   - Laterality is secondary (less discriminating)

3. Redundancy: NONE
   - "Current Diagnosis" and "TNM Stage" are complementary (not redundant)
   - "Current Diagnosis" is high-level, "TNM Stage" is specific detail

4. False Positive Risk: LOW
   - 5 checks provide good specificity
   - TNM Stage at 80% may cause 1/5 patients to fail (acceptable)

IMPROVEMENTS:
- Consider making Step 5 (TNM Stage) optional since it's only 80%
- Add note: "Grade is variable (not used for verification)"

APPROVAL: ✓ Tree is clinically sound and ready for production
```

#### Output Files

**File 1: NAV_666.json**
```json
{
  "class_name": "NAV_666",
  "cancer_type": "breast_cancer",
  "patient_count": 5,
  "tree": {
    "checks": [
      {
        "step": 1,
        "field": "Current Diagnosis",
        "expected_value": "Locally Advanced Breast Cancer",
        "frequency": "100%",
        "importance_score": 0.98
      },
      ...
    ]
  },
  "metadata": {
    "generation_date": "2025-10-27",
    "validation_accuracy": "100%",
    "tree_depth": 5,
    "tier": "Tier 2 (N=2-5)"
  }
}
```

**File 2: NAV_666.md**
```markdown
# NAV_666 Verification Tree

**Cancer Type**: Breast Cancer
**Patient Count**: 5
**Tree Depth**: 5 checks
**Generation Date**: 2025-10-27

## Verification Steps

1. **Current Diagnosis** = Locally Advanced Breast Cancer ✓
   - Frequency: 100% (5/5 patients)
   - Importance: 0.98 (Primary discriminator)

2. **Estrogen Receptors ER - Status** = Negative ✓
   - Frequency: 100% (5/5 patients)
   - Importance: 0.95 (Triple-negative subtype)

3. **HER 2 NEU Receptors - Status** = Negative ✓
   - Frequency: 100% (5/5 patients)
   - Importance: 0.93 (Triple-negative subtype)

4. **Breast Cancer Laterality** = Left ✓
   - Frequency: 100% (5/5 patients)
   - Importance: 0.70 (Left-sided presentation)

5. **Clinical TNM Stage** = Stage IIIB - T4 N1 M0 ✓
   - Frequency: 80% (4/5 patients)
   - Importance: 0.65 (Specific stage detail)

## Clinical Notes
- NAV_666 represents triple-negative (ER-/HER2-), left-sided, locally advanced (Stage IIIB) breast cancer
- Grade is variable and NOT used for verification
- High confidence in verification (100% accuracy on 5 patients)

## Validation Results
- Tested on: 5 patients
- Accuracy: 100% (all patients passed)
- LLM Review: ✓ Approved (clinically sound)
```

**File 3: NAV_666_tree.mmd (Mermaid)**
```mermaid
flowchart TD
    Start[Patient Tagged as NAV_666]
    Start --> Check1{Current Diagnosis?}
    Check1 -->|Locally Advanced| Pass1[✓ Step 1: 100%]
    Check1 -->|Other| Fail1[✗ Does not match NAV_666]

    Pass1 --> Check2{ER Status?}
    Check2 -->|Negative| Pass2[✓ Step 2: 100%]
    Check2 -->|Other| Fail2[✗ Does not match NAV_666]

    Pass2 --> Check3{HER2 Status?}
    Check3 -->|Negative| Pass3[✓ Step 3: 100%]
    Check3 -->|Other| Fail3[✗ Does not match NAV_666]

    Pass3 --> Check4{Laterality?}
    Check4 -->|Left| Pass4[✓ Step 4: 100%]
    Check4 -->|Other| Fail4[✗ Does not match NAV_666]

    Pass4 --> Check5{TNM Stage?}
    Check5 -->|Stage IIIB| Pass5[✓ Step 5: 80%]
    Check5 -->|Other| Warn[⚠ Possible NAV_666 with stage variation]

    Pass5 --> End[✓ VERIFIED as NAV_666]
```

### Code Structure (Generation Mode)

```python
# main.py (orchestrator)

from src.extractors.flattener import DataFlattener
from src.patterns.limited_patients import LimitedPatternFinder
from src.llm.pattern_analyzer import LLMRanker
from src.tree_builder import TreeBuilder
from src.validator import TreeValidator
from src.exporters.json_exporter import JSONExporter
from src.exporters.markdown_exporter import MarkdownExporter

def generate_tree_for_new_class(class_name, patients):
    """
    Generate verification tree for a class we've never seen before.
    """

    # Phase 1: Extract & Flatten
    flattener = DataFlattener()
    flat_data = []
    for patient in patients:
        flat_data.append(flattener.flatten(patient))

    # Phase 2: Pattern Discovery (Tier 2: N=2-5)
    pattern_finder = LimitedPatternFinder()
    consensus_facts = pattern_finder.find_consensus(flat_data, threshold=1.0)
    majority_facts = pattern_finder.find_consensus(flat_data, threshold=0.8)

    # LLM Ranking
    llm_ranker = LLMRanker()
    ranked_facts = llm_ranker.rank_facts(
        class_name=class_name,
        consensus_facts=consensus_facts,
        majority_facts=majority_facts,
        patient_count=len(patients)
    )

    # Phase 3: Tree Construction
    tree_builder = TreeBuilder()
    tree = tree_builder.build(
        class_name=class_name,
        ranked_facts=ranked_facts[:6],  # Top 6
        patient_count=len(patients)
    )

    # Phase 4: Validation
    validator = TreeValidator()
    validation_results = validator.validate_tree(tree, patients)

    if validation_results["accuracy"] < 1.0:
        print(f"Warning: Tree accuracy is {validation_results['accuracy']*100}%")

    # LLM Review
    llm_review = llm_ranker.review_tree(tree)
    if not llm_review["approved"]:
        print(f"Warning: LLM flagged issues: {llm_review['issues']}")

    # Export
    json_exporter = JSONExporter()
    json_exporter.export(tree, f"output/breast_cancer/trees/{class_name}.json")

    md_exporter = MarkdownExporter()
    md_exporter.export(tree, f"output/breast_cancer/trees/{class_name}.md")

    print(f"✓ Tree for {class_name} generated successfully!")
    return tree

# Usage
if __name__ == "__main__":
    # Load patients with class NAV_666
    patients_nav_666 = load_patients_by_class("NAV_666")

    # Check if tree already exists
    tree_path = f"output/breast_cancer/trees/NAV_666.json"

    if not os.path.exists(tree_path):
        # Generation Mode (first time seeing NAV_666)
        tree = generate_tree_for_new_class("NAV_666", patients_nav_666)
    else:
        # Verification Mode (tree already exists)
        verifier = TreeVerifier(tree_path)
        for patient in patients_nav_666:
            result = verifier.verify_patient(patient)
            print(f"Patient {patient['case_id']}: {result['overall_status']}")
```

### When to Use Generation Mode?

- **Initial Setup**: First time processing a cancer type (create trees for all classes)
- **New Classes**: When a new class label appears (NAV_666 appears for first time)
- **Tree Updates**: When you want to regenerate a tree with new patients (e.g., NAV_666 now has 10 patients instead of 5)
- **Research**: Exploring patterns in new datasets

---

## Comparison: Verification vs. Generation

| Aspect | **Verification Mode** | **Generation Mode** |
|--------|----------------------|---------------------|
| **Input** | 1 patient + existing tree | N patients (new class) |
| **Goal** | Validate patient matches class | Create tree for class |
| **Process** | Parse through tree checks | Discover patterns → build tree |
| **Output** | Verification report (PASS/FAIL) | Tree files (JSON/MD/Mermaid) |
| **Speed** | Fast (<1 second) | Slower (1-5 minutes with LLM) |
| **Use Case** | Production validation | Initial setup, research |
| **LLM Usage** | None | Yes (ranking, review) |
| **Files Created** | None (just report) | 3 files (JSON, MD, Mermaid) |

---

## Decision Tree: Which Mode to Use?

```mermaid
flowchart TD
    Start[New Patient with Class NAV_666]
    Start --> Check1{Does NAV_666 tree exist?}

    Check1 -->|YES| Verify[VERIFICATION MODE]
    Check1 -->|NO| CheckPatients{How many NAV_666 patients?}

    CheckPatients -->|Just 1| Collect[Collect more patients?]
    CheckPatients -->|2-5| Generate2[GENERATION MODE: Tier 2]
    CheckPatients -->|6+| Generate3[GENERATION MODE: Tier 3]

    Collect -->|Yes| Wait[Wait for more data]
    Collect -->|No| Generate1[GENERATION MODE: Tier 1]

    Verify --> Report[Output: Verification Report]
    Generate1 --> TreeFiles[Output: Tree Files - Dense]
    Generate2 --> TreeFiles2[Output: Tree Files - Consensus]
    Generate3 --> TreeFiles3[Output: Tree Files - Statistical]
```

---

## Practical Example: Timeline

### Day 1: First NAV_666 Patient Arrives
```
Patient: case_id="12345", class="NAV_666"
Tree Exists? NO
Patient Count: 1

Action: Wait (need at least 2-5 patients for meaningful patterns)
OR: Generate Tier 1 tree (all facts from single patient - very dense)

Decision: Wait for more patients
```

### Day 15: 5 NAV_666 Patients Collected
```
Patient Count: 5
Tree Exists? NO

Action: GENERATION MODE (Tier 2)
Process:
  1. Extract data from 5 patients
  2. Find consensus facts (100% agreement)
  3. LLM ranks facts
  4. Build tree (5 checks)
  5. Validate on 5 patients
  6. Export files

Output:
  - NAV_666.json
  - NAV_666.md
  - NAV_666_tree.mmd

Time: 3-5 minutes (with LLM calls)
```

### Day 16: New NAV_666 Patient Arrives
```
Patient: case_id="67890", class="NAV_666"
Tree Exists? YES

Action: VERIFICATION MODE
Process:
  1. Load NAV_666.json
  2. Parse through 5 checks
  3. Compare patient facts vs. expected values
  4. Generate report

Output:
  - Verification Report: PASS or FAIL

Time: <1 second
```

### Day 90: 20 NAV_666 Patients Collected
```
Patient Count: 20 (originally 5, now 20)
Tree Exists? YES (but old, from 5 patients)

Action: REGENERATE tree (optional)
Why? More patients → better patterns → more accurate tree

Process:
  1. Delete old NAV_666.json
  2. Run GENERATION MODE (Tier 3) with 20 patients
  3. Statistical frequency analysis (≥75% threshold)
  4. Build new tree (may be different from original)

Output:
  - Updated NAV_666.json (more robust)

Time: 5-10 minutes (with LLM calls)
```

---

## Summary

### Scenario 1: Verification (Tree Exists)
**What:** Parse new patient through existing tree checks
**How:** Sequential if-else logic (like a decision tree)
**Output:** PASS/FAIL report
**Speed:** <1 second
**Use Case:** Production validation, QA

### Scenario 2: Generation (First Time)
**What:** Discover patterns from N patients, build tree
**How:** Phase 1-4 pipeline (extract → discover → build → validate)
**Output:** Tree files (JSON/MD/Mermaid)
**Speed:** 1-10 minutes (depends on N and LLM calls)
**Use Case:** Initial setup, new class, research

---

## Next Steps

1. **Clarify Your Use Case:**
   - Are you building the initial trees (Generation)?
   - Or validating patients against existing trees (Verification)?
   - Or both?

2. **Implement Verification First** (easier):
   - Build simple tree parser
   - Test on known trees (NAV_1, NAV_3, NAV_5)
   - Validate accuracy

3. **Then Implement Generation** (more complex):
   - Start with Tier 2 (N=2-5)
   - Integrate LLM
   - Test on breast cancer data

4. **Decide on Tree Update Policy:**
   - When to regenerate trees? (e.g., when patient count doubles)
   - Versioning? (NAV_666_v1.json, NAV_666_v2.json)

Ready to start implementation? Which scenario should we focus on first?
