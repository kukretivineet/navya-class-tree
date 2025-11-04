# NAV Classification Pipeline - Quick Start

## 🚀 One-Command Complete Automation

**NEW**: Fully automated tree generation with LLM and frequency tracking!

```bash
make pipeline NAV=1
```

That's it! This now generates:
- ✅ Patient data extraction
- ✅ Pattern analysis
- ✅ **LLM-generated tree structure** (Claude API)
- ✅ **Frequency-annotated tree** (patient counts per branch)
- ✅ **Mermaid diagram** (auto-generated)

**Total time**: ~50 seconds (was 1 hour manual)

---

## What Changed?

### Before (Manual)
1. Extract data (~5s)
2. Analyze patterns (~5s)
3. **CREATE TREE MANUALLY** (~30-60 minutes) ❌
4. Update verification script (~5 min)
5. Verify coverage (~3s)

**Total**: ~1 hour

### After (Automated)
1. Extract data (~5s)
2. Analyze patterns (~5s)
3. **LLM generates tree** (~30s) ✅ NEW!
4. **Add frequencies** (~3s) ✅ NEW!
5. **Generate Mermaid** (~2s) ✅ NEW!

**Total**: ~50 seconds

**Time saved**: 59 minutes per class!

---

## Quick Start

### 1. Setup (One-Time)

```bash
# Install dependencies
pip install anthropic pymongo

# Set API key
export ANTHROPIC_API_KEY="your_api_key_here"

# Or add to .env file
echo "ANTHROPIC_API_KEY=your_api_key" >> .env
```

### 2. Run Pipeline

```bash
# Complete automation
make pipeline NAV=1

# Or with Python directly
python3 run_pipeline.py NAV_1 --auto
```

### 3. Check Output

```bash
# View files
ls class_content/nav_1/

# Output structure:
class_content/nav_1/
├── data/
│   └── nav_1.json                          # Patient data
├── analysis/
│   └── nav_1_pattern_analysis.json         # Pattern analysis
├── trees/
│   ├── nav_1_tree_structure.json           # LLM-generated tree
│   ├── nav_1_tree_with_frequencies.json    # With patient counts
│   └── nav_1_branching_tree.md             # Mermaid diagram
└── reports/
    └── nav_1_tree_coverage_report.txt      # Coverage report
```

---

## New Features Explained

### 1. LLM-Generated Tree Structure

**File**: `trees/nav_XX_tree_structure.json`

**What it is**: Claude API automatically creates optimal tree structure based on:
- Patient data
- Pattern analysis (entry criteria + branches)
- Clinical workflow order
- Best practices for classification trees

**Example**:
```json
{
  "metadata": {
    "class": "NAV_1",
    "total_patients": 10,
    "generation_method": "llm_claude"
  },
  "entry_criteria": {
    "gender": "Female",
    "er": "Positive"
  },
  "tree": {
    "nodes": [
      {
        "id": "LATERALITY",
        "field_name": "laterality",
        "type": "decision",
        "branches": [
          {"value": "Left", "next": "GRADE_L"},
          {"value": "Right", "next": "GRADE_R"}
        ]
      }
    ]
  }
}
```

### 2. Frequency-Annotated Tree

**File**: `trees/nav_XX_tree_with_frequencies.json`

**What it is**: Same tree structure but with **patient counts for each value**!

**Example**:
```json
{
  "tree": {
    "nodes": [
      {
        "id": "LATERALITY",
        "field_name": "laterality",
        "values_distribution": {
          "Left": 3,       ← 3 patients
          "Right": 3,      ← 3 patients
          "Bilateral": 1   ← 1 patient
        },
        "branches": [
          {
            "value": "Left",
            "patient_count": 3,       ← Shows in tree!
            "percentage": 42.9,
            "next": "GRADE_L"
          }
        ]
      }
    ]
  }
}
```

**This is exactly what you asked for!**
- PR Status: Negative (11), Positive (7)
- Each fact shows patient counts
- Percentages calculated automatically

### 3. Auto-Generated Mermaid Diagram

**File**: `trees/nav_XX_branching_tree.md`

**What it is**: Visual flowchart with **frequencies shown on branches**!

**Example**:
```mermaid
graph TB
    START([NAV_1: Entry Criteria])
    START --> LATERALITY{laterality}
    LATERALITY -->|Left (3)| GRADE_L{grade}
    LATERALITY -->|Right (3)| GRADE_R{grade}
    LATERALITY -->|Bilateral (1)| GRADE_B{grade}
    GRADE_L -->|II (2)| STAGE_L_G2{stage}
    GRADE_L -->|III (1)| STAGE_L_G3{stage}
```

Notice: **Left (3)** means 3 patients!

---

## Commands Reference

### Main Pipeline Commands

```bash
# Run complete pipeline
make pipeline NAV=1

# Run without confirmations (auto mode)
make pipeline-auto NAV=1

# Force overwrite existing files
make pipeline-force NAV=1
```

### Individual Steps (Advanced)

```bash
# Just generate tree (after extraction/analysis)
python3 tree_generator_llm.py NAV_1

# Just add frequencies (after tree generation)
python3 frequency_calculator.py NAV_1

# Just generate Mermaid (after frequencies)
python3 mermaid_generator.py NAV_1
```

### Legacy Commands (Manual Workflow)

```bash
# Old workflow (manual tree creation)
make create NAV=1
make verify NAV=1
```

---

## Output Files Explained

### 1. Patient Data (`data/nav_XX.json`)
- Raw patient atomic facts from MongoDB
- Organized by case_id
- Excludes notes/descriptions

### 2. Pattern Analysis (`analysis/nav_XX_pattern_analysis.json`)
- Entry criteria (100% common fields)
- Branching points (fields with multiple values)
- Field coverage statistics
- Category groupings

### 3. Tree Structure (`trees/nav_XX_tree_structure.json`)
- **LLM-generated** optimal tree
- Pure structure (no frequencies yet)
- Follows clinical workflow
- Complete pathway expansion

### 4. Tree with Frequencies (`trees/nav_XX_tree_with_frequencies.json`)
- Same tree + **patient counts**
- Shows distribution: "Negative (11), Positive (7)"
- Percentages calculated
- **This is the key output you wanted!**

### 5. Mermaid Diagram (`trees/nav_XX_branching_tree.md`)
- Visual flowchart
- Frequencies shown on branches
- Can view in GitHub or Markdown viewers
- Auto-generated from frequency tree

---

## Example Workflow

### Complete Automation (50 seconds)

```bash
# 1. Run pipeline
make pipeline NAV=23

# Pipeline runs:
# [1/5] Extract Patient Data... ✓ (5s)
# [2/5] Analyze Patterns... ✓ (5s)
# [3/5] Generate Tree (LLM)... ✓ (30s)
# [4/5] Add Frequencies... ✓ (3s)
# [5/5] Generate Mermaid... ✓ (2s)
#
# 🎉 Pipeline complete! Total: 45s

# 2. View frequency tree
cat class_content/nav_23/trees/nav_23_tree_with_frequencies.json | jq

# 3. View Mermaid diagram
cat class_content/nav_23/trees/nav_23_branching_tree.md

# 4. Check patient counts
python3 -c "
import json
with open('class_content/nav_23/trees/nav_23_tree_with_frequencies.json') as f:
    tree = json.load(f)
    for node in tree['tree']['nodes']:
        if 'values_distribution' in node:
            print(f\"{node['field_name']}:\")
            for value, count in node['values_distribution'].items():
                print(f\"  - {value}: {count} patients\")
"
```

---

## Frequency Examples

### What You Get

For every field in the tree, you see patient counts:

```json
{
  "field_name": "pr",
  "values_distribution": {
    "Positive": 7,    ← 7 patients have PR positive
    "Negative": 11    ← 11 patients have PR negative
  },
  "branches": [
    {
      "value": "Positive",
      "patient_count": 7,       ← Shown here!
      "percentage": 38.9,
      "next": "HER2_POSITIVE"
    },
    {
      "value": "Negative",
      "patient_count": 11,      ← And here!
      "percentage": 61.1,
      "next": "HER2_NEGATIVE"
    }
  ]
}
```

### In Mermaid Diagram

```mermaid
PR{pr} -->|Positive (7)| HER2_POSITIVE{her2}
PR{pr} -->|Negative (11)| HER2_NEGATIVE{her2}
```

**Exactly what you asked for!**

---

## Configuration

### Environment Variables

Create `.env` file:
```bash
ANTHROPIC_API_KEY=sk-ant-...
MONGODB_URI=mongodb://localhost:27017
MONGO_DATABASE=navya_kb
MONGO_COLLECTION=patient_atomic_facts
```

### API Key Setup

```bash
# Option 1: Export
export ANTHROPIC_API_KEY="your_key"

# Option 2: .env file
echo "ANTHROPIC_API_KEY=your_key" >> .env

# Option 3: Pass directly
ANTHROPIC_API_KEY=your_key make pipeline NAV=1
```

---

## Troubleshooting

### "ANTHROPIC_API_KEY not set"

```bash
export ANTHROPIC_API_KEY="your_key_here"
```

### "anthropic package not installed"

```bash
pip install anthropic
```

### "MongoDB connection failed"

```bash
# Start MongoDB
sudo systemctl start mongodb

# Or on macOS
brew services start mongodb-community
```

### "No patients found"

```bash
# Check caseid_classes.json
grep "NAV_1" src/data/caseid_classes.json
```

---

## Comparison: Old vs New

| Feature | Old (Manual) | New (Automated) |
|---------|--------------|-----------------|
| Extract data | ✅ Auto | ✅ Auto |
| Analyze patterns | ✅ Auto | ✅ Auto |
| Create tree | ❌ Manual (30-60 min) | ✅ **LLM Auto (30s)** |
| Add frequencies | ❌ Not available | ✅ **Auto (3s)** |
| Generate Mermaid | ❌ Manual | ✅ **Auto (2s)** |
| **Total time** | ~1 hour | **~50 seconds** |
| Patient counts | ❌ No | ✅ **Yes (per branch!)** |

---

## Next Steps

1. **Try it**: `make pipeline NAV=1`
2. **View output**: `ls class_content/nav_1/trees/`
3. **Check frequencies**: Open `nav_1_tree_with_frequencies.json`
4. **See diagram**: Open `nav_1_branching_tree.md`

---

## Full Documentation

- **Architecture**: `PIPELINE_ARCHITECTURE.md`
- **Detailed guide**: `README.md`
- **Commands**: `COMMANDS_CHEATSHEET.md`

---

**Ready to generate trees with frequencies automatically?**

```bash
make pipeline NAV=1
```

🎉 **Complete automation in 50 seconds!**
