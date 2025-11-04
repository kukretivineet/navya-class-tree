# Pattern Analysis Methodology

This document explains how the system identifies patterns from patients appearing in the same classification class using frequency analysis and statistical methods.

## Overview

The pattern analysis system discovers common characteristics and branching decision points by analyzing patient facts across all patients within a specific NAV class (e.g., NAV_15, NAV_3, NAV_23, NAV_31).

---

## 1. Data Collection Process

**Script**: `scripts/extract_patients.py`

### Process:
1. Extracts all patients belonging to a specific NAV class
2. Collects all medical facts/fields for each patient
3. Stores data in JSON format: `class_content/nav_*/nav_*.json`

### Data Structure:
```json
{
  "case_id_1": {
    "field_name": {
      "value": "...",
      "category": "..."
    }
  },
  "case_id_2": {...}
}
```

---

## 2. Pattern Detection Methods

**Scripts**:
- `class_content/nav_15/scripts/analyze_nav15_pattern.py`
- `class_content/nav_3/scripts/analyze_nav_3_pattern.py`
- Similar scripts for other NAV classes

### Core Analysis Functions

#### A. Field Frequency Tracking

```python
# From analyze_nav15_pattern.py:15-37
def analyze_field_frequencies(patients):
    field_presence = defaultdict(set)      # Which patients have field X
    field_values = defaultdict(list)       # What values does field X have

    for case_id, fields in patients.items():
        for field_name, field_data in fields.items():
            # Track that this patient has this field
            field_presence[field_name].add(case_id)

            # Track the value of this field
            value = field_data['value']
            field_values[field_name].append(str(value))

    return field_presence, field_values
```

**Purpose**:
- `field_presence`: Tracks which patients have each field (Set of case_ids)
- `field_values`: Tracks what values each field contains across all patients (List of values)

---

### B. Entry Criteria Detection (100% Common with Same Value)

```python
# From analyze_nav15_pattern.py:40-63
def find_100_percent_common(field_presence, field_values, total_patients):
    common_fields = {}

    for field_name, patient_set in field_presence.items():
        # Calculate coverage percentage
        presence_pct = (len(patient_set) / total_patients) * 100

        if presence_pct == 100.0:
            # Count value frequencies
            values = field_values[field_name]
            value_counts = Counter(values)
            most_common_value, count = value_counts.most_common(1)[0]

            # Calculate value consistency
            value_pct = (count / len(values)) * 100

            common_fields[field_name] = {
                'presence_pct': presence_pct,
                'value': most_common_value,
                'value_pct': value_pct,
                'all_values': dict(value_counts)
            }

    return common_fields
```

**Calculations**:
- **Presence Percentage**: `(patients_with_field / total_patients) × 100`
- **Value Percentage**: `(count_of_most_common_value / total_values) × 100`

**Purpose**: Identifies fields that are:
1. Present in 100% of patients
2. Have the same value across all patients
3. These become **entry criteria** for the class

**Example from NAV_15** (9 patients):
```json
{
  "gender": {
    "presence_pct": 100.0,
    "value": "female",
    "value_pct": 100.0,
    "all_values": {"female": 9}
  },
  "primary_site": {
    "presence_pct": 100.0,
    "value": "breast",
    "value_pct": 100.0,
    "all_values": {"breast": 9}
  }
}
```

**Interpretation**: ALL 9 NAV_15 patients are female with breast cancer (100% match)

---

### C. Branching Point Detection (Multiple Values)

```python
# From analyze_nav15_pattern.py:66-87
def find_branching_points(field_presence, field_values, total_patients):
    branching_fields = {}

    for field_name, patient_set in field_presence.items():
        presence_pct = (len(patient_set) / total_patients) * 100

        # Only consider fields present in most patients (≥50%)
        if presence_pct >= 50.0:
            values = field_values[field_name]
            value_counts = Counter(values)

            # Branching if multiple distinct values
            if len(value_counts) > 1:
                branching_fields[field_name] = {
                    'presence_pct': presence_pct,
                    'num_values': len(value_counts),
                    'value_distribution': dict(value_counts)
                }

    return branching_fields
```

**Conditions for Branching Points**:
1. Field present in ≥50% of patients
2. Field has multiple distinct values (2+)

**Purpose**: Identifies decision points where patients diverge in their characteristics

**Example from NAV_15**:
```json
{
  "er.status": {
    "presence_pct": 100.0,
    "num_values": 2,
    "value_distribution": {
      "negative": 3,
      "positive": 6
    }
  },
  "pr.status": {
    "presence_pct": 100.0,
    "num_values": 2,
    "value_distribution": {
      "negative": 4,
      "positive": 5
    }
  },
  "her2.status": {
    "presence_pct": 100.0,
    "num_values": 2,
    "value_distribution": {
      "positive": 1,
      "negative": 8
    }
  }
}
```

**Interpretation**:
- ER status splits patients: 67% positive (6/9), 33% negative (3/9)
- PR status splits patients: 56% positive (5/9), 44% negative (4/9)
- HER2 status splits patients: 89% negative (8/9), 11% positive (1/9)

---

### D. Field Coverage Analysis

```python
# From analyze_nav_3_pattern.py:75-96
def identify_branching_points(field_patient_count, field_values, total_patients, min_coverage=40):
    branching_fields = {}

    for field_name, patient_set in field_patient_count.items():
        coverage = len(patient_set) / total_patients * 100
        values = field_values[field_name]
        unique_values = len(values)

        # Branching points criteria:
        # - Present in at least min_coverage% of patients
        # - Have multiple distinct values (2+)
        # - Not too many values (< 20 to be manageable)
        if coverage >= min_coverage and 2 <= unique_values < 20:
            branching_fields[field_name] = {
                'coverage': coverage,
                'unique_values': unique_values,
                'values': dict(values),
                'patient_count': len(patient_set)
            }

    return branching_fields
```

**Coverage Tiers**:
- **100% coverage**: Present in all patients (universal field)
- **≥60% coverage**: Primary branching candidates (high relevance)
- **40-60% coverage**: Secondary branching candidates
- **<40% coverage**: Optional/rare characteristics

---

## 3. Key Metrics Tracked

### For Each Field:

1. **Presence Percentage**
   ```
   presence_pct = (number_of_patients_with_field / total_patients) × 100
   ```

2. **Value Distribution**
   ```python
   value_counts = Counter(field_values[field_name])
   # Example: {"positive": 6, "negative": 3}
   ```

3. **Value Percentage**
   ```
   value_pct = (count_of_specific_value / total_occurrences) × 100
   ```

4. **Number of Unique Values**
   ```python
   num_values = len(Counter(field_values[field_name]))
   ```

---

## 4. Analysis Output Structure

**Output File**: `class_content/nav_*/nav_*_pattern_analysis.json`

```json
{
  "total_patients": 9,
  "case_ids": ["55909", "63709", "65912", ...],

  "common_fields_100pct": {
    "gender": {
      "presence_pct": 100.0,
      "value": "female",
      "value_pct": 100.0,
      "all_values": {"female": 9}
    },
    "primary_site": {
      "presence_pct": 100.0,
      "value": "breast",
      "value_pct": 100.0,
      "all_values": {"breast": 9}
    }
  },

  "branching_fields": {
    "er.status": {
      "presence_pct": 100.0,
      "num_values": 2,
      "value_distribution": {
        "negative": 3,
        "positive": 6
      }
    },
    "stage": {
      "presence_pct": 100.0,
      "num_values": 3,
      "value_distribution": {
        "IA": 6,
        "IIA": 2,
        "IIB": 1
      }
    }
  }
}
```

---

## 5. Practical Application

### NAV_15 Example Analysis (9 patients)

#### Entry Criteria (Must Match):
- Gender: Female (100%)
- Primary Site: Breast (100%)

#### Branching Logic (Decision Points):

| Field | Distribution | Interpretation |
|-------|--------------|----------------|
| ER Status | Positive: 6 (67%)<br>Negative: 3 (33%) | Primary biomarker split |
| PR Status | Positive: 5 (56%)<br>Negative: 4 (44%) | Secondary biomarker split |
| HER2 Status | Negative: 8 (89%)<br>Positive: 1 (11%) | Most patients HER2-negative |
| Stage | IA: 6 (67%)<br>IIA: 2 (22%)<br>IIB: 1 (11%) | Mostly early stage |
| Grade | I: 4 (44%)<br>II: 3 (33%)<br>III: 2 (22%) | Wide grade distribution |

#### Decision Tree Construction:

```
NAV_15 Entry
├─ Female + Breast Cancer (100%)
    ├─ ER Positive (67%)
    │   ├─ PR Positive (subgroup)
    │   └─ PR Negative (subgroup)
    └─ ER Negative (33%)
        ├─ PR Positive (subgroup)
        └─ PR Negative (subgroup)
```

---

## 6. Pathway Complexity Estimation

```python
# From analyze_nav_3_pattern.py:176-193
# Take top branching fields with high coverage (>60%)
primary_branches = [info for _, info in sorted_branching[:5]
                    if info['coverage'] >= 60]

# Calculate total pathways
total_pathways = 1
for field_name, info in primary_branches:
    total_pathways *= info['unique_values']

print(f"Estimated base pathways: {total_pathways}")
```

**Example**:
If top 3 branching fields are:
- ER Status: 2 values
- PR Status: 2 values
- Stage: 3 values

**Estimated Pathways**: 2 × 2 × 3 = **12 possible patient pathways**

---

## 7. Key Files Reference

### Global Analysis:
- `scripts/analyze_classifications.py` - Analyzes patient distribution across all classes

### Class-Specific Analysis:
- `class_content/nav_15/scripts/analyze_nav15_pattern.py` - NAV_15 pattern analysis
- `class_content/nav_3/scripts/analyze_nav_3_pattern.py` - NAV_3 pattern analysis
- `class_content/nav_23/scripts/build_nav23_proper_tree.py` - NAV_23 tree building
- `class_content/nav_31/scripts/analyze_nav_31_pattern.py` - NAV_31 pattern analysis

### Output Files:
- `class_content/nav_*/nav_*.json` - Extracted patient data
- `class_content/nav_*/nav_*_pattern_analysis.json` - Pattern analysis results
- `class_content/nav_*/nav_*_tree_coverage_report.txt` - Tree coverage verification

---

## 8. Algorithm Summary

### Step-by-Step Process:

1. **Extract Patients**
   - Filter patients by NAV class
   - Collect all medical facts per patient

2. **Track Field Presence**
   - For each field, record which patients have it
   - Calculate: `presence_pct = (patients_with_field / total) × 100`

3. **Track Field Values**
   - For each field, collect all values across patients
   - Use `Counter` to count value frequencies

4. **Identify Entry Criteria**
   - Find fields with 100% presence
   - Check if all values are identical
   - These are mandatory characteristics

5. **Identify Branching Points**
   - Find fields with ≥50% presence
   - Check if multiple values exist
   - These create decision trees

6. **Calculate Distribution**
   - For each branching field, show value counts
   - Example: `{"positive": 6, "negative": 3}`

7. **Estimate Complexity**
   - Multiply unique values of top branching fields
   - Gives rough pathway count estimate

---

## 9. Statistical Foundations

### Frequency Analysis:
```python
value_counts = Counter(values)
# Returns: Counter({'positive': 6, 'negative': 3})

most_common_value, count = value_counts.most_common(1)[0]
# Returns: ('positive', 6)
```

### Percentage Calculations:
```python
# Field presence across patients
presence_pct = (len(patient_set) / total_patients) * 100

# Value consistency within field
value_pct = (count / len(values)) * 100

# Coverage (same as presence_pct)
coverage = len(patient_set) / total_patients * 100
```

### Uniqueness Metrics:
```python
# Number of distinct values
unique_values = len(Counter(values))

# Number of patients with field
patient_count = len(patient_set)
```

---

## 10. Use Cases

### A. Building Decision Trees
Use branching points to create hierarchical routing logic:
- Start with entry criteria (100% common)
- Branch on high-coverage fields (>60%)
- Sub-branch on secondary fields (40-60%)

### B. Validating Classifications
Check if new patients match expected patterns:
- Do they meet entry criteria?
- Do they fall within known value distributions?
- Are they outliers?

### C. Understanding Class Characteristics
Summarize what makes a class unique:
- What do all patients share? (Entry criteria)
- How do patients differ? (Branching points)
- What are rare characteristics? (Low coverage fields)

---

## 11. Example: Complete NAV_15 Analysis Results

### Total Patients: 9
**Case IDs**: 55909, 63709, 65912, 69429, 69949, 70723, 70950, 72668, 73150

### Entry Criteria (100% Same):
- Gender: Female
- Primary Site: Breast

### Top Branching Fields:

| Field | Coverage | Values | Distribution |
|-------|----------|--------|--------------|
| ER Status | 100% | 2 | Positive: 6, Negative: 3 |
| PR Status | 100% | 2 | Positive: 5, Negative: 4 |
| HER2 Status | 100% | 2 | Negative: 8, Positive: 1 |
| Stage | 100% | 3 | IA: 6, IIA: 2, IIB: 1 |
| Grade | 100% | 3 | I: 4, II: 3, III: 2 |
| Histology | 100% | 2 | IDC: 8, ACC: 1 |

### Interpretation:
NAV_15 represents female breast cancer patients with:
- Predominantly ER+ (67%)
- Mixed PR status (56% positive)
- Mostly HER2- (89%)
- Primarily early stage (IA: 67%)
- Wide grade distribution

---

## Conclusion

The pattern analysis system uses **frequency counting** and **statistical analysis** to:

1. Identify universal characteristics (entry criteria)
2. Discover decision points (branching fields)
3. Quantify value distributions
4. Estimate pathway complexity
5. Validate classification logic

This data-driven approach ensures that decision trees are based on actual patient data patterns rather than assumptions.
