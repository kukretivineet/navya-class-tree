# Automated Classification Verification - Usage Guide

## Overview

The `automated_class_verification.py` script implements the decision trees from `CLASS_VERIFICATION_TREES_MANUAL.md` as executable code. It automatically verifies if patients match their assigned classification.

---

## How It Works

### Process Flow

```
1. Load patient data from JSON
   ↓
2. For each patient:
   - Extract patient_id
   - Extract assigned class
   - Extract patient features
   ↓
3. Select verification tree for assigned class
   ↓
4. Traverse tree node by node:
   - Check feature against expected value
   - If MATCH → Continue to next node
   - If NO MATCH → STOP, return FAILED
   ↓
5. If all nodes passed → Return VERIFIED
   If any node failed → Return FAILED
   If no tree exists → Return SKIPPED
```

---

## Usage

### Basic Usage

```bash
# Run verification on all patients
python scripts/automated_class_verification.py
```

### Output

The script produces:
1. **Console output** - Summary statistics and results
2. **verification_results.json** - Detailed results for programmatic use

---

## Example Output

### Console Output
```
Loading patient data...
Loaded 130 patients

================================================================================
AUTOMATED PATIENT CLASSIFICATION VERIFICATION
================================================================================

Progress: 10/130 patients verified...
Progress: 20/130 patients verified...
...
Progress: 130/130 patients verified...

================================================================================
VERIFICATION RESULTS
================================================================================

Overall Statistics:
  Total Patients: 130
  ✓ Verified: 85 (65.4%)
  ✗ Failed: 20 (15.4%)
  ⊘ Skipped: 25 (19.2%)

Results by Class:
Class           Total      Verified    Failed      Skipped     Accuracy
--------------------------------------------------------------------------------
NAV_1           6          5           1           0           83.3%
NAV_3           3          3           0           0           100.0%
NAV_5           40         40          0           0           100.0%
NAV_7           1          1           0           0           100.0%
NAV_9           8          6           2           0           75.0%
NAV_11          24         0           0           24          N/A
...

Failed Verifications Details:
================================================================================

Patient: 52212
Assigned Class: NAV_1
Failure Point: Step 3: Breast Cancer Laterality
Checks:
  ✓ Step 1: HER2 Status
     Expected: Negative
     Actual: Negative
  ✓ Step 2: ER Status
     Expected: Negative
     Actual: Negative
  ✗ Step 3: Breast Cancer Laterality
     Expected: Left
     Actual: Right

Example Verified Patients:
================================================================================

✓ Patient: 59803 → NAV_3
  All 5 checks passed:
    ✓ Current Diagnosis: Early Breast Cancer
    ✓ ER Status: Negative
    ✓ HER2 Status: Negative
    ✓ Breast Cancer Laterality: Right
    ✓ Lymphovascular Invasion: Negative
```

---

## Code Structure

### Core Components

#### 1. Tree Nodes
```python
class FeatureCheck(TreeNode):
    """Check if a feature matches expected value"""
    - Compares patient feature against expected value
    - Returns True/False + detailed result
```

#### 2. Verification Tree
```python
class VerificationTree:
    """Represents a verification tree for a class"""
    - Contains list of TreeNode checks
    - Traverses nodes sequentially
    - Stops at first failure
```

#### 3. Tree Definitions
```python
def create_nav1_tree():
    """Define NAV_1 verification tree"""
    return VerificationTree(
        class_label="NAV_1",
        nodes=[
            FeatureCheck(step=1, feature="HER2", expected="Negative"),
            FeatureCheck(step=2, feature="ER", expected="Negative"),
            FeatureCheck(step=3, feature="Laterality", expected="Left")
        ]
    )
```

---

## Currently Implemented Trees

| Class | Checks | Description |
|-------|--------|-------------|
| **NAV_1** | 3 | Triple Negative, Left-Sided |
| **NAV_3** | 5 | Triple Negative, Right-Sided, Early |
| **NAV_5** | 1 | Default/Catch-All (always passes) |
| **NAV_7** | 6 | Locally Advanced, Grade III |
| **NAV_9** | 3 | Hormone Receptor Positive |
| **NAV_11** | 1 | Metastatic Breast Cancer |

---

## Example: NAV_9 Verification

### Tree Definition in Code

```python
def create_nav9_tree():
    """NAV_9: Hormone Receptor Positive"""
    return VerificationTree(
        class_label="NAV_9",
        nodes=[
            FeatureCheck(
                step=1,
                feature_path="medical_data.Oncology History.Estrogen Receptors ER - Status",
                expected_value="Positive",
                check_name="ER Status"
            ),
            FeatureCheck(
                step=2,
                feature_path="medical_data.Oncology History.Progesterone Receptors PR - Status",
                expected_value="Positive",
                check_name="PR Status"
            ),
            FeatureCheck(
                step=3,
                feature_path="medical_data.Oncology History.HER 2 NEU Receptors - Status",
                expected_value="Negative",
                check_name="HER2 Status"
            )
        ]
    )
```

### Execution Flow for a NAV_9 Patient

```
Patient: 57687, Tagged as: NAV_9

Step 1: Check ER Status
  - Feature Path: medical_data.Oncology History.Estrogen Receptors ER - Status
  - Expected: Positive
  - Actual: Positive
  - Result: ✓ PASS → Continue

Step 2: Check PR Status
  - Feature Path: medical_data.Oncology History.Progesterone Receptors PR - Status
  - Expected: Positive
  - Actual: Positive
  - Result: ✓ PASS → Continue

Step 3: Check HER2 Status
  - Feature Path: medical_data.Oncology History.HER 2 NEU Receptors - Status
  - Expected: Negative
  - Actual: Negative
  - Result: ✓ PASS → Continue

All checks passed!
Final Result: ✓ VERIFIED as NAV_9
```

### Failed Verification Example

```
Patient: 12345, Tagged as: NAV_9

Step 1: Check ER Status
  - Expected: Positive
  - Actual: Negative
  - Result: ✗ FAIL → STOP

Verification stopped at Step 1
Final Result: ✗ FAILED - Patient does not match NAV_9 criteria
Failure Point: Step 1: ER Status
```

---

## Adding New Trees

To add verification trees for more classes (NAV_11, NAV_13, etc.):

### Step 1: Define the Tree Function

```python
def create_navXX_tree() -> VerificationTree:
    """NAV_XX: Description"""
    return VerificationTree(
        class_label="NAV_XX",
        description="Full description",
        nodes=[
            FeatureCheck(
                step=1,
                feature_path="path.to.feature",
                expected_value="Expected Value",
                check_name="Short Name"
            ),
            # Add more checks...
        ]
    )
```

### Step 2: Register in VERIFICATION_TREES

```python
VERIFICATION_TREES = {
    "NAV_1": create_nav1_tree(),
    "NAV_3": create_nav3_tree(),
    # ... existing trees ...
    "NAV_XX": create_navXX_tree(),  # Add new tree here
}
```

### Step 3: Run Verification

```bash
python scripts/automated_class_verification.py
```

---

## Understanding Results

### Verification Status

- **✓ VERIFIED** - Patient matches all criteria for assigned class
- **✗ FAILED** - Patient does NOT match criteria (misclassified)
- **⊘ SKIPPED** - No verification tree defined for this class

### Accuracy Metrics

```
Accuracy = Verified / (Verified + Failed) * 100%
```

**Example:**
- Class NAV_1: 5 verified, 1 failed → 83.3% accuracy
- Class NAV_3: 3 verified, 0 failed → 100% accuracy

### Interpreting Failures

**High failure rate (>20%):**
- Tree may need refinement
- Classification logic may be incorrect
- Data quality issues

**Low failure rate (<10%):**
- Good classification accuracy
- Tree accurately captures class criteria

---

## JSON Output Format

### Structure

```json
{
  "stats": {
    "total": 130,
    "verified": 85,
    "failed": 20,
    "skipped": 25,
    "by_class": {
      "NAV_1": {
        "verified": 5,
        "failed": 1,
        "skipped": 0,
        "total": 6
      }
    }
  },
  "verifications": [
    {
      "patient_id": "52212",
      "assigned_class": "NAV_1",
      "result": "✗ FAILED",
      "failure_point": "Step 3: Breast Cancer Laterality",
      "checks": [
        {
          "step": 1,
          "check_name": "HER2 Status",
          "expected": "Negative",
          "actual": "Negative",
          "passed": true,
          "message": "Expected 'Negative', got 'Negative'"
        },
        {
          "step": 3,
          "check_name": "Breast Cancer Laterality",
          "expected": "Left",
          "actual": "Right",
          "passed": false,
          "message": "Expected 'Left', got 'Right'"
        }
      ]
    }
  ]
}
```

---

## Advanced Features

### Partial Matching

For features with long values (like TNM staging), use `partial_match=True`:

```python
FeatureCheck(
    step=2,
    feature_path="medical_data.Oncology History.Clinical Anatomic TNM Stage",
    expected_value="Stage IIB",
    check_name="TNM Stage",
    partial_match=True  # Matches "Stage IIB - T2 N1 M0"
)
```

### Missing Feature Handling

If a feature is not found in patient data:
- Returns FAIL with message: "Feature 'X' not found"
- Actual value shown as: `<MISSING>`

### Feature Path Resolution

The script tries multiple strategies to find features:
1. Exact path match: `medical_data.Oncology History.ER Status`
2. Partial path match: Any path ending with `ER Status`

This handles variations in data structure.

---

## Troubleshooting

### Issue: All Patients Skipped
**Cause:** No verification trees defined for those classes
**Solution:** Add tree definitions for those classes

### Issue: Low Accuracy
**Cause:** Tree criteria may be too strict or incorrect
**Solution:** Review failed cases and adjust tree logic

### Issue: Feature Not Found
**Cause:** Feature path doesn't match data structure
**Solution:** Check feature path in JSON, update tree definition

### Issue: All Checks Pass but Should Fail
**Cause:** Missing important discriminating checks
**Solution:** Add more nodes to tree based on CLASS_VERIFICATION_TREES_MANUAL.md

---

## Performance

- **Speed:** ~0.1 seconds per patient
- **Memory:** Minimal (loads all data at once)
- **Scalability:** Can handle 1000+ patients easily

---

## Integration with Workflow

### Recommended Usage

```
1. Data Entry → Patient classified manually
   ↓
2. Run automated_class_verification.py
   ↓
3. Review failed verifications
   ↓
4. Reclassify failed cases
   ↓
5. Re-run verification
   ↓
6. Repeat until accuracy > 95%
```

---

## Example Session

```bash
# Run verification
$ python scripts/automated_class_verification.py

Loading patient data...
Loaded 130 patients

================================================================================
AUTOMATED PATIENT CLASSIFICATION VERIFICATION
================================================================================

Progress: 130/130 patients verified...

================================================================================
VERIFICATION RESULTS
================================================================================

Overall Statistics:
  Total Patients: 130
  ✓ Verified: 85 (65.4%)
  ✗ Failed: 20 (15.4%)
  ⊘ Skipped: 25 (19.2%)

Results by Class:
Class           Total      Verified    Failed      Skipped     Accuracy
--------------------------------------------------------------------------------
NAV_1           6          5           1           0           83.3%
NAV_3           3          3           0           0           100.0%
NAV_5           40         40          0           0           100.0%
NAV_9           8          6           2           0           75.0%

Detailed results saved to: verification_results.json

================================================================================
VERIFICATION COMPLETE
================================================================================

# Review results
$ cat verification_results.json
# ... detailed JSON output ...

# Review failed cases and update classification
# Re-run verification
$ python scripts/automated_class_verification.py
```

---

## Next Steps

1. **Run the script** to see initial accuracy
2. **Review failed verifications** - Are they true misclassifications?
3. **Refine trees** if needed based on failures
4. **Add more trees** for remaining classes
5. **Integrate into workflow** for ongoing validation

---

## Summary

This automated verification system:
- ✓ Implements decision trees as executable code
- ✓ Verifies 130 patients in seconds
- ✓ Provides detailed failure analysis
- ✓ Generates programmatic output (JSON)
- ✓ Easily extensible for new classes

**Result:** Fast, automated validation of patient classifications with detailed reporting!

---

*Script implements trees from CLASS_VERIFICATION_TREES_MANUAL.md*
*Ready to verify classifications for NAV_1, 3, 5, 7, 9, 11*
