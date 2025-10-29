# NAV_9 Verification Logic Flow

## Input → Output Flow

```
INPUT: classified_patient_records.json (130 patients, all classes)
   ↓
FILTER: Extract only NAV_9 patients
   ↓
VERIFY: Check each NAV_9 patient against NAV_9 tree
   ↓
OUTPUT: NAV_9 verification results only
```

---

## Step-by-Step Logic

### Step 1: Load JSON File

**File:** `classified_patient_records.json`

```json
[
  {
    "patient_id": "57687",
    "class": ["NAV_9"],  ← This is NAV_9, include it!
    "patient_data": {...}
  },
  {
    "patient_id": "52212",
    "class": ["NAV_1"],  ← This is NAV_1, skip it!
    "patient_data": {...}
  },
  {
    "patient_id": "62588",
    "class": ["NAV_9"],  ← This is NAV_9, include it!
    "patient_data": {...}
  },
  ...
  (130 patients total)
]
```

**Code:**
```python
def load_patient_data():
    data_path = Path("src/data/processed_patients/classified_patient_records.json")
    with open(data_path, 'r') as f:
        return json.load(f)  # Returns list of 130 patients

patients = load_patient_data()
```

---

### Step 2: Filter Only NAV_9 Patients

**Loop through all 130 patients and keep only NAV_9:**

```python
target_patients = []  # Will hold only NAV_9 patients

for patient_record in patients:  # Loop all 130
    class_list = patient_record.get('class', [])

    # Get assigned class
    if isinstance(class_list, list) and len(class_list) > 0:
        assigned_class = class_list[0]  # e.g., "NAV_9"
    else:
        assigned_class = str(class_list)

    # Check if this patient is NAV_9
    if assigned_class == "NAV_9":  # ← FILTER CONDITION
        target_patients.append(patient_record)  # Keep it!
    # Otherwise skip this patient
```

**Result:** `target_patients` now contains only 8 patients (all NAV_9)

---

### Step 3: Get NAV_9 Verification Tree

**The NAV_9 tree definition:**

```python
def create_nav9_tree():
    return VerificationTree(
        class_label="NAV_9",
        nodes=[
            FeatureCheck(
                step=1,
                feature_path="medical_data.Oncology History.Estrogen Receptors ER - Status",
                expected_value="Positive"
            ),
            FeatureCheck(
                step=2,
                feature_path="medical_data.Oncology History.Progesterone Receptors PR - Status",
                expected_value="Positive"
            ),
            FeatureCheck(
                step=3,
                feature_path="medical_data.Oncology History.HER 2 NEU Receptors - Status",
                expected_value="Negative"
            )
        ]
    )

# Get the tree
nav9_tree = VERIFICATION_TREES["NAV_9"]
```

---

### Step 4: Verify Each NAV_9 Patient

**Loop through the 8 NAV_9 patients:**

```python
results = {'verified': [], 'failed': []}

for patient_record in target_patients:  # Only 8 NAV_9 patients
    # Extract patient data
    patient_id = patient_record['patient_id']
    patient_data = patient_record['patient_data']

    # Extract features (flatten nested structure)
    features = extract_features(patient_data)
    # features = {
    #   "medical_data.Oncology History.ER Status": "Positive",
    #   "medical_data.Oncology History.PR Status": "Positive",
    #   ...
    # }

    # Run verification tree
    verification = nav9_tree.verify(features)

    # Categorize result
    if verification.result == VERIFIED:
        results['verified'].append(verification)
    else:
        results['failed'].append(verification)
```

---

### Step 5: Tree Traversal (Example: Patient 57687)

**Patient 57687 Data:**
```json
{
  "patient_id": "57687",
  "class": ["NAV_9"],
  "patient_data": {
    "medical_data": {
      "Oncology History": {
        "Estrogen Receptors ER - Status": "Positive",
        "Progesterone Receptors PR - Status": "Positive",
        "HER 2 NEU Receptors - Status": "Negative"
      }
    }
  }
}
```

**Tree Traversal:**

```python
# Node 1: Check ER Status
node1 = FeatureCheck(
    step=1,
    feature="medical_data.Oncology History.Estrogen Receptors ER - Status",
    expected="Positive"
)

actual_er = features.get("medical_data.Oncology History.Estrogen Receptors ER - Status")
# actual_er = "Positive"

if actual_er == "Positive":  # ✓ PASS
    continue_to_next_node()

# Node 2: Check PR Status
node2 = FeatureCheck(
    step=2,
    feature="medical_data.Oncology History.Progesterone Receptors PR - Status",
    expected="Positive"
)

actual_pr = features.get("medical_data.Oncology History.Progesterone Receptors PR - Status")
# actual_pr = "Positive"

if actual_pr == "Positive":  # ✓ PASS
    continue_to_next_node()

# Node 3: Check HER2 Status
node3 = FeatureCheck(
    step=3,
    feature="medical_data.Oncology History.HER 2 NEU Receptors - Status",
    expected="Negative"
)

actual_her2 = features.get("medical_data.Oncology History.HER 2 NEU Receptors - Status")
# actual_her2 = "Negative"

if actual_her2 == "Negative":  # ✓ PASS
    all_checks_passed()

# Result: ✓ VERIFIED
```

---

### Step 6: Failed Example (Patient 67643)

**Patient 67643 Data:**
```json
{
  "patient_id": "67643",
  "class": ["NAV_9"],
  "patient_data": {
    "medical_data": {
      "Oncology History": {
        "Estrogen Receptors ER - Status": "Positive",
        "Progesterone Receptors PR - Status": "Negative",  ← This will fail!
        "HER 2 NEU Receptors - Status": "Negative"
      }
    }
  }
}
```

**Tree Traversal:**

```python
# Node 1: Check ER Status
actual_er = "Positive"
if actual_er == "Positive":  # ✓ PASS
    continue_to_next_node()

# Node 2: Check PR Status
actual_pr = "Negative"  ← Problem!
expected_pr = "Positive"

if actual_pr == "Positive":  # ✗ FAIL
    # Condition is False!
    return FAILED(
        failure_point="Step 2: PR Status",
        message="Expected 'Positive', got 'Negative'"
    )
    # STOP HERE - don't check Node 3

# Result: ✗ FAILED at Step 2
```

---

### Step 7: Output Results

**Console Output:**

```
Total NAV_9 Patients: 8

1. ✓ Patient 57687 - VERIFIED
2. ✗ Patient 62588 - FAILED at Step 3: HER2 Status
3. ✗ Patient 67643 - FAILED at Step 2: PR Status
4. ✓ Patient 70324 - VERIFIED
5. ✓ Patient 70923 - VERIFIED
6. ✓ Patient 70950 - VERIFIED
7. ✓ Patient 72060 - VERIFIED
8. ✗ Patient 72895 - FAILED at Step 1: ER Status

Summary:
✓ Verified: 5 (62.5%)
✗ Failed: 3 (37.5%)
```

**JSON Output File:** `verification_nav_9.json`

```json
{
  "class": "NAV_9",
  "total_patients": 8,
  "verified": 5,
  "failed": 3,
  "accuracy": 62.5,
  "verifications": [
    {
      "patient_id": "57687",
      "result": "✓ VERIFIED",
      "checks": [
        {"step": 1, "check_name": "ER Status", "expected": "Positive", "actual": "Positive", "passed": true},
        {"step": 2, "check_name": "PR Status", "expected": "Positive", "actual": "Positive", "passed": true},
        {"step": 3, "check_name": "HER2 Status", "expected": "Negative", "actual": "Negative", "passed": true}
      ]
    },
    {
      "patient_id": "67643",
      "result": "✗ FAILED",
      "failure_point": "Step 2: PR Status",
      "checks": [
        {"step": 1, "check_name": "ER Status", "expected": "Positive", "actual": "Positive", "passed": true},
        {"step": 2, "check_name": "PR Status", "expected": "Positive", "actual": "Negative", "passed": false}
      ]
    }
  ]
}
```

---

## Complete Code Flow Diagram

```
classified_patient_records.json (130 patients)
             |
             v
   load_patient_data()
             |
             v
   Loop through all 130 patients
             |
             v
   Filter: if assigned_class == "NAV_9"
             |
             +---> NAV_1 patients → SKIP
             +---> NAV_3 patients → SKIP
             +---> NAV_9 patients → KEEP (8 patients)
             +---> NAV_11 patients → SKIP
             +---> etc.
             |
             v
   target_patients = [8 NAV_9 patients only]
             |
             v
   Get NAV_9 verification tree
   (3 nodes: ER, PR, HER2)
             |
             v
   For each of 8 NAV_9 patients:
      |
      +---> Extract features from patient_data
      |
      +---> Traverse tree:
      |       Node 1: ER = Positive?
      |          ✓ → Continue
      |          ✗ → FAILED, stop
      |
      |       Node 2: PR = Positive?
      |          ✓ → Continue
      |          ✗ → FAILED, stop
      |
      |       Node 3: HER2 = Negative?
      |          ✓ → VERIFIED!
      |          ✗ → FAILED, stop
      |
      +---> Store result (verified or failed)
             |
             v
   Output:
   - Console: Summary + details
   - File: verification_nav_9.json
```

---

## Key Filtering Logic

**This is the exact line that filters for NAV_9:**

```python
if assigned_class == "NAV_9":  # ← THIS LINE!
    target_patients.append(patient_record)
```

**Change this to filter for other classes:**

```python
# For NAV_1
if assigned_class == "NAV_1":
    target_patients.append(patient_record)

# For NAV_11
if assigned_class == "NAV_11":
    target_patients.append(patient_record)
```

---

## Data Structure at Each Step

### After Loading JSON
```python
patients = [
    {"patient_id": "52212", "class": ["NAV_1"], "patient_data": {...}},
    {"patient_id": "57687", "class": ["NAV_9"], "patient_data": {...}},
    {"patient_id": "62588", "class": ["NAV_9"], "patient_data": {...}},
    ... (130 total)
]
```

### After Filtering for NAV_9
```python
target_patients = [
    {"patient_id": "57687", "class": ["NAV_9"], "patient_data": {...}},
    {"patient_id": "62588", "class": ["NAV_9"], "patient_data": {...}},
    {"patient_id": "67643", "class": ["NAV_9"], "patient_data": {...}},
    {"patient_id": "70324", "class": ["NAV_9"], "patient_data": {...}},
    {"patient_id": "70923", "class": ["NAV_9"], "patient_data": {...}},
    {"patient_id": "70950", "class": ["NAV_9"], "patient_data": {...}},
    {"patient_id": "72060", "class": ["NAV_9"], "patient_data": {...}},
    {"patient_id": "72895", "class": ["NAV_9"], "patient_data": {...}}
]
# Only 8 patients
```

### After Verification
```python
results = {
    'verified': [
        PatientVerification(patient_id="57687", result=VERIFIED, checks=[...]),
        PatientVerification(patient_id="70324", result=VERIFIED, checks=[...]),
        PatientVerification(patient_id="70923", result=VERIFIED, checks=[...]),
        PatientVerification(patient_id="70950", result=VERIFIED, checks=[...]),
        PatientVerification(patient_id="72060", result=VERIFIED, checks=[...])
    ],  # 5 verified
    'failed': [
        PatientVerification(patient_id="62588", result=FAILED, failure_point="Step 3", checks=[...]),
        PatientVerification(patient_id="67643", result=FAILED, failure_point="Step 2", checks=[...]),
        PatientVerification(patient_id="72895", result=FAILED, failure_point="Step 1", checks=[...])
    ]  # 3 failed
}
```

---

## Summary

**INPUT:**
- File: `classified_patient_records.json`
- Contains: 130 patients across all classes

**FILTER:**
- Extract only patients where `class[0] == "NAV_9"`
- Result: 8 patients

**PROCESS:**
- For each NAV_9 patient:
  - Check ER = Positive?
  - Check PR = Positive?
  - Check HER2 = Negative?
  - If all pass → VERIFIED
  - If any fail → FAILED

**OUTPUT:**
- Console: Detailed results for 8 NAV_9 patients only
- File: `verification_nav_9.json` with complete details

**Result:** 5 verified, 3 failed (62.5% accuracy)

---

*This is exactly how the script filters 130 patients → 8 NAV_9 patients → verification results*
