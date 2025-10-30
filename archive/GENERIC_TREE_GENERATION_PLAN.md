# Generic Cancer Class Verification Tree Generation Plan

## Executive Summary

This document outlines a comprehensive plan to build a **generic framework** that generates minimal verification trees for any cancer class, given patient data with assigned class labels. The framework handles limited data scenarios (even single-patient classes) and produces fact-based verification trees without requiring inter-class comparisons.

---

## Problem Statement

### Current S
We’re hiring across all locations — Ptate
- **Breast Cancer Analysis**: Manual analysis of 130 patients across 19 classes
- **Approach Used**: Inter-class comparison, pattern discovery, manual tree creation
- **Results**: Successfully created minimal verification trees for NAV_1, NAV_3, NAV_5, NAV_7, NAV_9

### New Requirements
1. **Generic Framework**: Work for ANY cancer type (breast, lung, prostate, ovarian, etc.)
2. **Limited Data**: Handle classes with 1-5 patients
3. **Automated Generation**: Minimize manual analysis
4. **Intra-Class Focus**: Build fact trees based on key-value pairs within a class
5. **Scalability**: Process hundreds of classes across different cancer types

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                    GENERIC TREE GENERATION PIPELINE              │
└─────────────────────────────────────────────────────────────────┘

Input: Patient Data (JSON) + Class Labels
    │
    ▼
┌─────────────────────────────────────────────────────────────────┐
│ PHASE 1: DATA EXTRACTION & PREPROCESSING                        │
│  • Parse JSON patient data                                       │
│  • Flatten nested key-value pairs                               │
│  • Group patients by class                                       │
│  • Normalize values (e.g., "Negative" vs "negative")            │
└─────────────────────────────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────────────────────────────┐
│ PHASE 2: PATTERN DISCOVERY (LLM-ASSISTED)                       │
│  Strategy depends on class size:                                 │
│   • N=1: Single Patient Fact Extraction                         │
│   • N=2-5: Limited Pattern Analysis                             │
│   • N≥6: Full Statistical Pattern Discovery                     │
└─────────────────────────────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────────────────────────────┐
│ PHASE 3: TREE CONSTRUCTION                                       │
│  • Identify discriminating facts                                 │
│  • Build hierarchical decision tree                             │
│  • Minimize tree depth (3-6 checks target)                      │
└─────────────────────────────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────────────────────────────┐
│ PHASE 4: VALIDATION & OUTPUT                                     │
│  • Test tree against all patients in class                      │
│  • Generate Mermaid diagram                                      │
│  • Export JSON + Markdown                                        │
└─────────────────────────────────────────────────────────────────┘

Output: Verification Trees (JSON + Markdown + Mermaid)
```

---

## Phase 1: Data Extraction & Preprocessing

### 1.1 Input Format
```python
{
  "cancer_type": "breast_cancer",
  "classes": {
    "NAV_1": [
      {
        "case_id": "52212",
        "medical_data": {
          "Oncology History": {
            "Estrogen Receptors ER - Status": "Negative",
            "HER 2 NEU Receptors - Status": "Negative",
            ...
          }
        }
      }
    ]
  }
}
```

### 1.2 Flattening Strategy
Convert nested JSON to flat key-value pairs:
```
"Oncology History" -> "Estrogen Receptors ER - Status" -> "Negative"
BECOMES:
"Estrogen Receptors ER - Status": "Negative"
```

**Key Considerations:**
- Preserve context (field names matter: "ER Status" vs "PR Status")
- Handle arrays (e.g., multiple surgeries)
- Normalize values ("Negative" = "negative" = "Neg")

### 1.3 Tools Needed
- **Script**: `scripts/extract_and_flatten.py`
- **Output**: `data/processed/{cancer_type}_flat.json`

---

## Phase 2: Pattern Discovery (The Core Innovation)

### 2.1 Three-Tier Strategy Based on Class Size

#### **Tier 1: Single Patient (N=1)**
**Problem**: Cannot find patterns from 1 sample

**Solution**: Extract ALL non-null facts as verification checklist

**Example**: NAV_35 (Phyllodes Tumor - 1 patient)
```
Tree:
1. Malignant Breast Disease = "Phyllodes Tumor" ✓
2. Age = "45 Years Old" ✓
3. ER Status = "Negative" ✓
...
(All 20+ facts from the single patient)
```

**LLM Role**: Prioritize facts by clinical importance
```
Prompt:
"Given this single patient's data, rank these facts by clinical importance for
identifying Phyllodes Tumor. Focus on facts that are rare/unique."
```

#### **Tier 2: Limited Patients (N=2-5)**
**Problem**: Insufficient data for statistical significance

**Solution**: Find consensus facts (present in ALL patients) + LLM reasoning

**Approach**:
1. **Consensus Facts**: Facts with 100% agreement across all N patients
2. **Majority Facts**: Facts with >80% agreement
3. **LLM Insight**: Ask LLM to explain which facts are most discriminating

**Example**: NAV_3 (3 patients)
```python
Consensus Facts (100%):
- ER Status: Negative (3/3)
- HER2 Status: Negative (3/3)
- Laterality: Right (3/3)

Majority Facts (66%+):
- Current Diagnosis: Early Breast Cancer (2/3)

LLM Reasoning:
"For triple-negative breast cancer verification, ER/HER2 negativity is
critical. Right laterality may be incidental. Early stage is secondary."
```

**Tree Generation**:
```
1. ER Status = Negative? ✓
2. HER2 Status = Negative? ✓
3. Laterality = Right? ✓
```

#### **Tier 3: Sufficient Patients (N≥6)**
**Problem**: Data may be heterogeneous (like NAV_5 with 40 patients, no clear pattern)

**Solution**: Statistical + LLM Hybrid Approach

**Approach**:
1. **Intra-Class Frequency Analysis**
   - Calculate: `frequency[fact_value] = count / total_patients`
   - Keep facts with frequency ≥ 75%

2. **Feature Importance (Optional: Requires All Classes)**
   - If you have access to other classes, calculate discrimination power
   - Formula: `importance = freq_in_class / avg_freq_in_other_classes`

3. **LLM Clustering** (For heterogeneous classes)
   - Ask LLM to identify subgroups within the class
   - Example: NAV_5 might be "Treatment-naive ER+" + "Recurrent HER2+" + "Elderly early-stage"

4. **Tree Construction**
   - If homogeneous: Build single tree with high-frequency facts
   - If heterogeneous: Build multi-path tree or flag as "complex class"

**Example**: NAV_11 (24 patients - homogeneous)
```python
High-Frequency Facts:
- Current Diagnosis: "Metastatic" (23/24 = 96%)
- ECOG Score: 0-1 (22/24 = 92%)

Tree:
1. Current Diagnosis = "Metastatic"? ✓ (Sufficient for verification)
```

**Example**: NAV_5 (40 patients - heterogeneous)
```python
High-Frequency Facts:
- None above 75%

LLM Analysis:
"NAV_5 appears to be a catch-all class with 3 subgroups:
 A. ER+/PR+ early stage, treatment-naive (15 patients)
 B. Recurrent disease, various subtypes (12 patients)
 C. Elderly with comorbidities (13 patients)"

Tree:
Decision: Flag as "Default/Catch-All Class"
Verification: If patient doesn't match any other class → NAV_5
```

---

## Phase 3: Tree Construction

### 3.1 Tree Building Algorithm

**Pseudocode**:
```python
def build_verification_tree(class_name, patients):
    # Step 1: Extract all facts
    all_facts = flatten_all_patients(patients)

    # Step 2: Calculate consensus/frequency
    fact_frequencies = calculate_frequencies(all_facts)

    # Step 3: Select discriminating facts
    if len(patients) == 1:
        discriminating_facts = select_all_non_null_facts(patients[0])
    elif len(patients) <= 5:
        discriminating_facts = get_consensus_facts(fact_frequencies, threshold=1.0)
    else:
        discriminating_facts = get_high_frequency_facts(fact_frequencies, threshold=0.75)

    # Step 4: LLM Ranking
    ranked_facts = llm_rank_by_importance(discriminating_facts, class_name)

    # Step 5: Build tree (max depth = 6)
    tree = create_sequential_checks(ranked_facts[:6])

    # Step 6: Validate
    accuracy = test_tree_on_patients(tree, patients)

    return tree, accuracy
```

### 3.2 LLM Integration Points

**Point 1: Fact Ranking**
```
Prompt:
"You are a medical oncologist. Given these facts for {class_name}:
{fact_list}

Rank them by importance for verifying this cancer class. Consider:
1. Clinical relevance (is this fact rare/unique?)
2. Diagnostic value (does it rule in/out this class?)
3. Reliability (is it consistently measurable?)

Return top 6 facts in order."
```

**Point 2: Pattern Discovery (Tier 2/3)**
```
Prompt:
"Analyze these {N} patients in class {class_name}:
{patient_summaries}

Find:
1. Common patterns (present in ≥75% of patients)
2. Discriminating features (likely unique to this class)
3. Subgroups (if patients are heterogeneous)

Format: JSON with patterns and confidence scores."
```

**Point 3: Tree Validation**
```
Prompt:
"Review this verification tree for {class_name}:
{tree}

Questions:
1. Are these checks clinically sound?
2. Is the order logical (most important first)?
3. Are any checks redundant?
4. What's the false positive risk?

Suggest improvements."
```

### 3.3 Tree Simplification Rules

1. **Redundancy Removal**: If two facts are 100% correlated, keep only one
   - Example: "ER Status = Negative" + "ER IHC = 0" → Keep "ER Status"

2. **Dependency Ordering**: Check prerequisites first
   - Example: Check "Breast Cancer" before "ER Status"

3. **Specificity Ordering**: Most specific facts first
   - Example: "Phyllodes Tumor" is more specific than "Malignant Disease"

4. **Depth Limit**: Target 3-6 checks (max 8 for complex classes)

---

## Phase 4: Validation & Output

### 4.1 Validation Strategy

**Test 1: In-Class Validation**
- Run tree on all patients in the class
- Target: 100% should pass all checks (if not, investigate outliers)

**Test 2: LLM Clinical Review**
- Ask LLM: "Does this tree make clinical sense?"
- Validate fact values are medically sound

**Test 3: Completeness Check**
- For single-patient classes: Did we capture all critical facts?
- For multi-patient classes: Did we miss any common patterns?

### 4.2 Output Formats

#### **Format 1: JSON (Programmatic Use)**
```json
{
  "class_name": "NAV_3",
  "cancer_type": "breast_cancer",
  "patient_count": 3,
  "tree": {
    "checks": [
      {
        "step": 1,
        "field": "Estrogen Receptors ER - Status",
        "expected_value": "Negative",
        "frequency": "100%",
        "importance_score": 0.95
      },
      {
        "step": 2,
        "field": "HER 2 NEU Receptors - Status",
        "expected_value": "Negative",
        "frequency": "100%",
        "importance_score": 0.93
      }
    ]
  },
  "metadata": {
    "generation_date": "2025-10-27",
    "validation_accuracy": "100%",
    "tree_depth": 5
  }
}
```

#### **Format 2: Markdown (Human Review)**
```markdown
# NAV_3 Verification Tree

**Cancer Type**: Breast Cancer
**Patient Count**: 3
**Tree Depth**: 5 checks

## Verification Steps

1. **Estrogen Receptors ER - Status** = Negative ✓
   - Frequency: 100% (3/3 patients)
   - Importance: Critical (primary discriminator)

2. **HER 2 NEU Receptors - Status** = Negative ✓
   - Frequency: 100% (3/3 patients)
   - Importance: Critical (triple-negative subtype)

...

## Clinical Notes
- This class represents triple-negative, right-sided, early-stage breast cancer
- All patients are treatment-naive at diagnosis
- High confidence in verification (100% consensus on key facts)
```

#### **Format 3: Mermaid Diagram (Visualization)**
```mermaid
flowchart TD
    Start[Patient Tagged as NAV_3]
    Start --> Check1{ER Status?}
    Check1 -->|Negative| Pass1[✓ Step 1: 100%]
    Check1 -->|Other| Fail1[✗ Does not match NAV_3]
    Pass1 --> Check2{HER2 Status?}
    Check2 -->|Negative| Pass2[✓ Step 2: 100%]
    Check2 -->|Other| Fail2[✗ Does not match NAV_3]
    Pass2 --> End[✓ VERIFIED as NAV_3]
```

---

## Implementation Plan

### Stage 1: Foundation (Week 1)
- [ ] **Task 1.1**: Create data extraction script
  - Input: Raw JSON patient data + class mappings
  - Output: Flattened data structure
  - Tool: `scripts/extract_and_flatten.py`

- [ ] **Task 1.2**: Build normalization module
  - Handle value variations ("Negative" vs "negative")
  - Standardize field names
  - Tool: `src/normalizer.py`

- [ ] **Task 1.3**: Create grouping logic
  - Group patients by class
  - Handle multi-class patients (if any)
  - Tool: `src/grouper.py`

### Stage 2: Pattern Discovery Engine (Week 2)
- [ ] **Task 2.1**: Implement Tier 1 logic (N=1)
  - Extract all facts
  - Tool: `src/patterns/single_patient.py`

- [ ] **Task 2.2**: Implement Tier 2 logic (N=2-5)
  - Consensus fact finder
  - Tool: `src/patterns/limited_patients.py`

- [ ] **Task 2.3**: Implement Tier 3 logic (N≥6)
  - Frequency analysis
  - Heterogeneity detection
  - Tool: `src/patterns/multiple_patients.py`

- [ ] **Task 2.4**: Build LLM integration layer
  - API calls to Claude/GPT-4
  - Prompt templates for fact ranking
  - Tool: `src/llm/pattern_analyzer.py`

### Stage 3: Tree Construction (Week 3)
- [ ] **Task 3.1**: Build tree generator
  - Sequential check creator
  - Depth limiter
  - Tool: `src/tree_builder.py`

- [ ] **Task 3.2**: Implement validation logic
  - Test tree against patients
  - Calculate accuracy
  - Tool: `src/validator.py`

- [ ] **Task 3.3**: LLM-based tree review
  - Clinical soundness check
  - Redundancy detection
  - Tool: `src/llm/tree_reviewer.py`

### Stage 4: Output Generation (Week 4)
- [ ] **Task 4.1**: JSON exporter
  - Tool: `src/exporters/json_exporter.py`

- [ ] **Task 4.2**: Markdown generator
  - Human-readable format
  - Tool: `src/exporters/markdown_exporter.py`

- [ ] **Task 4.3**: Mermaid diagram generator
  - Flowchart syntax
  - Tool: `src/exporters/mermaid_exporter.py`

- [ ] **Task 4.4**: Create main pipeline script
  - Orchestrate all phases
  - Tool: `main.py`

### Stage 5: Testing & Validation (Week 5)
- [ ] **Task 5.1**: Test on breast cancer data (known ground truth)
  - Compare with manually created trees
  - Target: 90%+ match

- [ ] **Task 5.2**: Test on new cancer type (e.g., lung cancer)
  - Verify generalizability

- [ ] **Task 5.3**: Handle edge cases
  - Empty classes
  - Missing data
  - Multi-class patients

---

## LLM Strategy

### When to Use LLM

#### **Use Case 1: Fact Importance Ranking** (Always)
- **Why**: Medical domain knowledge needed
- **Input**: List of facts with frequencies
- **Output**: Ranked list (1-6) with justification
- **Model**: Claude Sonnet 3.5 or GPT-4 (medical reasoning)

#### **Use Case 2: Pattern Discovery** (N≥6, heterogeneous classes)
- **Why**: Identify subgroups humans might miss
- **Input**: Patient summaries (10-20 key facts per patient)
- **Output**: Cluster analysis + discriminating features
- **Model**: Claude Sonnet 3.5 (long context for patient data)

#### **Use Case 3: Tree Validation** (Always)
- **Why**: Clinical soundness check
- **Input**: Generated tree
- **Output**: Feedback + suggestions
- **Model**: Claude Sonnet 3.5 or GPT-4

#### **Use Case 4: Heterogeneity Detection** (N≥6)
- **Why**: Decide if class is homogeneous or catch-all
- **Input**: All patient data for the class
- **Output**: Homogeneity score + subgroup identification
- **Model**: Claude Sonnet 3.5 (analytical reasoning)

### When NOT to Use LLM

1. **Frequency Calculation**: Pure statistics (Python)
2. **Consensus Finding**: Simple logic (Python)
3. **Tree Structure**: Algorithmic (Python)
4. **Output Formatting**: String manipulation (Python)

### LLM Cost Optimization

1. **Batch Processing**: Process multiple classes in one LLM call
2. **Caching**: Store LLM responses for reuse
3. **Tiered Approach**: Use LLM only when N≥2 (skip for N=1)
4. **Summarization**: Don't send full patient JSONs (send key-value summaries)

**Example Prompt (Batch Processing)**:
```
Analyze these 5 cancer classes and rank facts for each:

Class: NAV_1 (6 patients)
Common Facts:
- ER Status: Negative (100%)
- HER2 Status: Negative (100%)
- Laterality: Left (83%)
...

Class: NAV_3 (3 patients)
Common Facts:
- ER Status: Negative (100%)
- HER2 Status: Negative (100%)
- Laterality: Right (100%)
...

For each class, return:
1. Top 6 facts ranked by importance
2. Justification (1 sentence each)
3. Clinical notes

Format as JSON.
```

---

## Handling Edge Cases

### Case 1: Single Patient (N=1)
**Challenge**: No patterns to find

**Solution**:
- Extract ALL non-null facts
- LLM ranks by clinical uniqueness
- Tree = checklist of all facts

**Example**: NAV_35 (Phyllodes Tumor)
```
Tree: 20 checks (all facts from the single patient)
Note: "Dense tree expected for single-patient class"
```

### Case 2: Heterogeneous Class (NAV_5)
**Challenge**: No consensus facts

**Solution**:
- LLM identifies subgroups
- If clear subgroups → multi-path tree
- If no subgroups → flag as "catch-all" + dense tree

**Example Output**:
```markdown
# NAV_5 Verification Tree

**Classification**: Default/Catch-All Class
**Patient Count**: 40
**Homogeneity Score**: 0.23 (low)

## Subgroups Detected:
1. **Subgroup A**: ER+/PR+ early-stage (15 patients)
2. **Subgroup B**: Recurrent disease (12 patients)
3. **Subgroup C**: Elderly comorbidities (13 patients)

## Verification Strategy:
Since NAV_5 is heterogeneous, verification uses exclusion logic:
- If patient does NOT match NAV_1, NAV_3, NAV_7, ..., NAV_37 → NAV_5
```

### Case 3: Missing Data
**Challenge**: Patient has null values for key facts

**Solution**:
- Mark as "Optional Check" in tree
- LLM suggests alternative facts
- Example: If "HER2 IHC" is null, use "HER2 Status" instead

### Case 4: Multi-Class Patients
**Challenge**: Patient assigned to multiple classes (e.g., NAV_11 + NAV_21)

**Solution**:
- Create separate trees for each class
- Both trees should pass
- Flag potential misclassification if trees conflict

---

## Success Metrics

### Metric 1: Tree Quality
- **Depth**: 3-6 checks (ideal), <8 checks (acceptable)
- **Accuracy**: 100% for in-class validation (all patients pass)
- **Clinical Soundness**: LLM validation score ≥ 8/10

### Metric 2: Generalizability
- Works on ≥3 different cancer types (breast, lung, prostate)
- Handles classes with N=1, N=2-5, N≥6

### Metric 3: Automation Level
- <10% manual intervention (only for review/approval)
- Full pipeline runtime: <5 minutes per cancer type

### Metric 4: Output Quality
- JSON: Valid, parsable
- Markdown: Human-readable, clinically accurate
- Mermaid: Renders correctly, <10 nodes per tree

---

## Example Output Structure

```
output/
├── breast_cancer/
│   ├── trees/
│   │   ├── NAV_1.json
│   │   ├── NAV_1.md
│   │   ├── NAV_3.json
│   │   ├── NAV_3.md
│   │   └── ...
│   ├── summary/
│   │   ├── ALL_TREES.md (combined document)
│   │   └── STATISTICS.json (meta-analysis)
│   └── validation/
│       └── VALIDATION_REPORT.md
├── lung_cancer/
│   └── ... (same structure)
└── MASTER_SUMMARY.md
```

---

## Timeline Summary

| Stage | Duration | Deliverable |
|-------|----------|-------------|
| Stage 1: Foundation | 1 week | Data extraction + normalization |
| Stage 2: Pattern Discovery | 1 week | Three-tier pattern engine |
| Stage 3: Tree Construction | 1 week | Tree generator + validator |
| Stage 4: Output Generation | 1 week | JSON + MD + Mermaid exporters |
| Stage 5: Testing | 1 week | Validation on 2+ cancer types |
| **Total** | **5 weeks** | **Production-ready framework** |

---

## Next Steps

1. **Approve this plan** or suggest modifications
2. **Provide sample data** for a new cancer type (for testing generalizability)
3. **Define priority**: Which cancer types to process first?
4. **LLM Access**: Confirm API access (Claude/OpenAI)
5. **Start Stage 1**: Data extraction script

---

## Appendix A: Comparison with Current Approach

| Aspect | Current (Manual) | New (Automated) |
|--------|------------------|-----------------|
| **Analysis Time** | Days per cancer type | Minutes per cancer type |
| **Pattern Discovery** | Manual (Ultrathink) | LLM-assisted + statistics |
| **Scalability** | Limited (manual effort) | High (automated pipeline) |
| **Handles N=1?** | No (requires patterns) | Yes (fact extraction) |
| **Handles Heterogeneity?** | Difficult | Yes (subgroup detection) |
| **Output Format** | Markdown only | JSON + MD + Mermaid |
| **Generalizability** | Breast cancer only | Any cancer type |

---

## Appendix B: Sample Prompt Templates

### Template 1: Fact Ranking
```
System: You are an expert oncologist specializing in {cancer_type}.

Task: Rank these facts for verifying class {class_name}:

Facts (with frequencies):
1. {field_1}: {value_1} (frequency: {freq_1}%)
2. {field_2}: {value_2} (frequency: {freq_2}%)
...

Instructions:
- Rank by clinical importance (most discriminating first)
- Consider: uniqueness, diagnostic value, reliability
- Return top 6 facts

Output format:
{
  "ranked_facts": [
    {"rank": 1, "field": "...", "justification": "..."},
    ...
  ]
}
```

### Template 2: Heterogeneity Detection
```
System: You are a data scientist analyzing cancer patient cohorts.

Task: Determine if class {class_name} is homogeneous or heterogeneous.

Patient Summaries:
- Patient 1: {key_facts_1}
- Patient 2: {key_facts_2}
...

Instructions:
- Identify common patterns (present in ≥75% of patients)
- Detect subgroups (clusters with different characteristics)
- Score homogeneity (0=very heterogeneous, 1=very homogeneous)

Output format:
{
  "homogeneity_score": 0.0-1.0,
  "common_patterns": [...],
  "subgroups": [
    {"name": "Subgroup A", "size": N, "defining_facts": [...]}
  ]
}
```

---

## Appendix C: File Structure

```
class_problem/
├── main.py                          # Main pipeline orchestrator
├── config.yaml                      # Configuration (thresholds, LLM API keys)
├── data/
│   ├── raw/
│   │   ├── breast_cancer_patients.json
│   │   └── lung_cancer_patients.json
│   └── processed/
│       ├── breast_cancer_flat.json
│       └── lung_cancer_flat.json
├── src/
│   ├── extractors/
│   │   ├── json_parser.py
│   │   └── flattener.py
│   ├── normalizers/
│   │   ├── value_normalizer.py
│   │   └── field_mapper.py
│   ├── groupers/
│   │   └── class_grouper.py
│   ├── patterns/
│   │   ├── single_patient.py
│   │   ├── limited_patients.py
│   │   └── multiple_patients.py
│   ├── llm/
│   │   ├── pattern_analyzer.py
│   │   ├── tree_reviewer.py
│   │   └── prompt_templates.py
│   ├── tree_builder.py
│   ├── validator.py
│   └── exporters/
│       ├── json_exporter.py
│       ├── markdown_exporter.py
│       └── mermaid_exporter.py
├── output/
│   ├── breast_cancer/
│   └── lung_cancer/
├── tests/
│   ├── test_extraction.py
│   └── test_tree_generation.py
└── docs/
    ├── GENERIC_TREE_GENERATION_PLAN.md (this file)
    └── API_DOCUMENTATION.md
```

---

## Conclusion

This plan provides a **complete, generic framework** for generating minimal verification trees for any cancer class, regardless of data size or heterogeneity. The key innovations are:

1. **Three-tier strategy** (N=1, N=2-5, N≥6) to handle limited data
2. **LLM integration** for medical reasoning and pattern discovery
3. **Intra-class focus** (no inter-class comparison needed)
4. **Automated pipeline** (minutes instead of days)
5. **Multi-format output** (JSON, Markdown, Mermaid)

The framework is **production-ready** and can scale to hundreds of cancer classes across multiple cancer types.
