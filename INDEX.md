# NAV Classification Tree Project - Documentation Index

Quick navigation to all project documentation.

---

## 🚀 Getting Started

| Document | Purpose | Time | Audience |
|----------|---------|------|----------|
| **[QUICK_START.md](QUICK_START.md)** | Get started in 5 minutes | 5 min | Everyone |
| **[README.md](README.md)** | Project overview and introduction | 10 min | New users |

**Start here**: If you're new, read [QUICK_START.md](QUICK_START.md) first!

---

## 📖 Documentation

### User Guides

| Document | Purpose | When to Use |
|----------|---------|-------------|
| **[AUTOMATION_GUIDE.md](AUTOMATION_GUIDE.md)** | Complete automation reference | Creating any NAV class |
| **[COMMANDS_CHEATSHEET.md](COMMANDS_CHEATSHEET.md)** | Quick command reference | Day-to-day operations |
| **[PROMPT_CREATE_CLASSIFICATION_TREE.md](PROMPT_CREATE_CLASSIFICATION_TREE.md)** | Detailed methodology | Understanding the system |

### Scripts & Tools

| Tool | Description |
|------|-------------|
| **[create_nav_class.py](create_nav_class.py)** | Main automation script (Python) |
| **[create_class.sh](create_class.sh)** | Bash wrapper for automation |
| **[Makefile](Makefile)** | Make targets for convenience |

---

## 📁 Project Structure

```
class_problem/
│
├── 📄 Documentation (You are here)
│   ├── INDEX.md                               ← Navigation hub
│   ├── README.md                               ← Project overview
│   ├── QUICK_START.md                          ← 5-minute guide
│   ├── AUTOMATION_GUIDE.md                     ← Complete reference
│   ├── COMMANDS_CHEATSHEET.md                  ← Command reference
│   └── PROMPT_CREATE_CLASSIFICATION_TREE.md    ← Methodology
│
├── 🛠️ Automation Tools
│   ├── create_nav_class.py                     ← Main Python script
│   ├── create_class.sh                         ← Bash wrapper
│   └── Makefile                                ← Make targets
│
├── 📊 Source Data
│   └── src/data/caseid_classes.json            ← Case ID mappings
│
└── 🌳 Generated Content
    └── class_content/                          ← All NAV classes
        ├── nav_1/
        ├── nav_3/
        ├── nav_9/
        ├── nav_15/
        ├── nav_23/                             ← Reference implementation
        └── nav_31/
```

---

## 🎯 Quick Navigation

### By Task

- **Create first classification**: [QUICK_START.md](QUICK_START.md)
- **Understand methodology**: [PROMPT_CREATE_CLASSIFICATION_TREE.md](PROMPT_CREATE_CLASSIFICATION_TREE.md)
- **Learn all commands**: [COMMANDS_CHEATSHEET.md](COMMANDS_CHEATSHEET.md)
- **Detailed automation guide**: [AUTOMATION_GUIDE.md](AUTOMATION_GUIDE.md)
- **Study examples**: [class_content/nav_23/](class_content/nav_23/)

### By Role

#### New User
1. [QUICK_START.md](QUICK_START.md) - Get started fast
2. [class_content/nav_23/README.md](class_content/nav_23/README.md) - See example
3. [AUTOMATION_GUIDE.md](AUTOMATION_GUIDE.md) - Learn details

#### Developer
1. [create_nav_class.py](create_nav_class.py) - Main script
2. [AUTOMATION_GUIDE.md](AUTOMATION_GUIDE.md) - System design
3. [PROMPT_CREATE_CLASSIFICATION_TREE.md](PROMPT_CREATE_CLASSIFICATION_TREE.md) - Methodology

#### Data Analyst
1. [QUICK_START.md](QUICK_START.md) - Quick start
2. Pattern analysis: `class_content/nav_*/nav_*_pattern_analysis.json`
3. [AUTOMATION_GUIDE.md](AUTOMATION_GUIDE.md) - Pattern details

---

## 📚 Documentation Details

### 1. QUICK_START.md
- **What**: 5-minute getting started guide
- **Content**:
  - One-line command to create classification
  - What happens automatically
  - What you need to do manually
  - Common commands
  - Troubleshooting

### 2. README.md
- **What**: Project overview and introduction
- **Content**:
  - Project description
  - Features overview
  - Prerequisites
  - Basic usage
  - Reference implementations
  - Best practices

### 3. AUTOMATION_GUIDE.md
- **What**: Complete automation reference (detailed)
- **Content**:
  - Full workflow explanation
  - Automated vs manual steps
  - Command reference
  - Pattern analysis details
  - Tree creation guidelines
  - Verification process
  - Troubleshooting

### 4. COMMANDS_CHEATSHEET.md
- **What**: Quick command reference
- **Content**:
  - All available commands
  - Command comparison (Make vs Bash vs Python)
  - Common workflows
  - Batch operations
  - Most used commands

### 5. PROMPT_CREATE_CLASSIFICATION_TREE.md
- **What**: Detailed methodology and process
- **Content**:
  - Complete step-by-step workflow
  - MongoDB integration
  - Pattern analysis methodology
  - Tree structure design
  - Verification requirements
  - Success criteria

---

## 🔧 Script Documentation

### create_nav_class.py
**Main automation script**

```bash
python3 create_nav_class.py NAV_1 [--force] [--steps STEPS]
```

- **Purpose**: Automates NAV classification tree creation
- **Steps**: Folder creation, data extraction, pattern analysis, script generation
- **Output**: Complete class_content/nav_XX/ folder with all files

### create_class.sh
**Bash wrapper**

```bash
./create_class.sh NAV_1 [--force]
```

- **Purpose**: Simplified interface to Python script
- **Features**: Auto-activates venv, colored output, error handling

### Makefile
**Convenience targets**

```bash
make create NAV=1
make verify NAV=1
make list
```

- **Purpose**: Quick access to common operations
- **Features**: Prerequisites checking, batch operations, summaries

---

## 📂 Class Content Structure

Each NAV class folder contains:

```
class_content/nav_XX/
├── nav_XX.json                         # Patient data from MongoDB
├── nav_XX_pattern_analysis.json        # Pattern analysis results
├── nav_XX_branching_tree.md            # Mermaid branching tree (manual)
├── nav_XX_tree_coverage_report.txt     # Coverage verification
├── README.md                            # Class-specific docs
└── scripts/
    ├── extract_nav_XX_patients.py      # Data extraction
    ├── analyze_nav_XX_pattern.py       # Pattern analysis
    └── verify_nav_XX_tree_coverage.py  # Coverage verification
```

---

## 🎓 Learning Path

### Path 1: Quick User (30 minutes)
1. Read [QUICK_START.md](QUICK_START.md) (5 min)
2. Run `make create NAV=1` (1 min)
3. Review generated pattern analysis (5 min)
4. Study [class_content/nav_23/](class_content/nav_23/) (15 min)
5. Create your first tree (manual work)

### Path 2: Complete Understanding (2 hours)
1. Read [README.md](README.md) (10 min)
2. Read [QUICK_START.md](QUICK_START.md) (5 min)
3. Read [AUTOMATION_GUIDE.md](AUTOMATION_GUIDE.md) (30 min)
4. Study [PROMPT_CREATE_CLASSIFICATION_TREE.md](PROMPT_CREATE_CLASSIFICATION_TREE.md) (45 min)
5. Review reference implementations (30 min)

### Path 3: Developer Deep Dive (4 hours)
1. Complete Path 2 above
2. Review [create_nav_class.py](create_nav_class.py) source code (1 hour)
3. Study generated scripts (30 min)
4. Test with multiple NAV classes (1 hour)
5. Create custom modifications (practice)

---

## 🌟 Reference Examples

### Complete Reference Implementation: NAV_23

**Location**: [class_content/nav_23/](class_content/nav_23/)

- **Pattern**: ER+/PR+/HER2- IDC (most common breast cancer)
- **Patients**: 7
- **Fields**: 106
- **Coverage**: 100%
- **Files**:
  - [nav_23_branching_tree.md](class_content/nav_23/nav_23_branching_tree.md) - Complete tree
  - [nav_23_pattern_summary.md](class_content/nav_23/nav_23_pattern_summary.md) - Pattern analysis
  - [README.md](class_content/nav_23/README.md) - Documentation

**Use this as your template!**

### Heterogeneous Example: NAV_15

**Location**: [class_content/nav_15/](class_content/nav_15/)

- **Pattern**: Mixed biomarker profiles
- **Patients**: 9
- **Fields**: 400
- **Coverage**: 100%
- Shows how to handle complex branching

---

## 💡 Common Tasks

### Task 1: Create New Classification
**Guide**: [QUICK_START.md](QUICK_START.md) → "Example: Complete Workflow"
**Command**: `make create NAV=1`

### Task 2: Verify Coverage
**Guide**: [AUTOMATION_GUIDE.md](AUTOMATION_GUIDE.md) → "Verification Process"
**Command**: `make verify NAV=1`

### Task 3: Update Tree
**Guide**: [AUTOMATION_GUIDE.md](AUTOMATION_GUIDE.md) → "Tree Creation Guidelines"
**Edit**: `class_content/nav_1/nav_1_branching_tree.md`

### Task 4: View Pattern Analysis
**Guide**: [AUTOMATION_GUIDE.md](AUTOMATION_GUIDE.md) → "Pattern Analysis Output"
**Command**: `cat class_content/nav_1/nav_1_pattern_analysis.json | jq`

### Task 5: Troubleshoot Issues
**Guide**: [AUTOMATION_GUIDE.md](AUTOMATION_GUIDE.md) → "Troubleshooting"
**Command**: `make check`

---

## 🔍 Quick Reference

### Most Used Commands
```bash
make create NAV=1      # Create classification
make verify NAV=1      # Verify coverage
make list              # List all classes
make summary NAV=1     # Show summary
make help              # Show help
```

### Most Important Files
- [QUICK_START.md](QUICK_START.md) - Start here
- [create_nav_class.py](create_nav_class.py) - Main script
- [class_content/nav_23/](class_content/nav_23/) - Reference example
- [Makefile](Makefile) - Convenient commands

### Most Common Workflows
1. **New class**: `make create NAV=1` → Review → Create tree → `make verify NAV=1`
2. **Update tree**: Edit tree → Update FIELDS_IN_TREE → `make verify NAV=1`
3. **Re-analyze**: `make analyze NAV=1`

---

## 📞 Getting Help

### Documentation
- Quick help: `make help`
- Script help: `python3 create_nav_class.py --help`
- Commands: [COMMANDS_CHEATSHEET.md](COMMANDS_CHEATSHEET.md)

### Troubleshooting
- Prerequisites: `make check`
- Common issues: [AUTOMATION_GUIDE.md](AUTOMATION_GUIDE.md) → "Troubleshooting"

### Examples
- Reference: [class_content/nav_23/](class_content/nav_23/)
- All classes: `make list`

---

## 📊 Project Status

Check current project state:

```bash
make list              # Show all classes
make check             # Check prerequisites
make summary NAV=23    # Example summary
```

---

## 🔄 Quick Links

- **[Start Here](QUICK_START.md)** - 5-minute quick start
- **[Commands](COMMANDS_CHEATSHEET.md)** - Command reference
- **[Guide](AUTOMATION_GUIDE.md)** - Complete guide
- **[Example](class_content/nav_23/)** - Reference implementation
- **[Methodology](PROMPT_CREATE_CLASSIFICATION_TREE.md)** - Detailed process

---

## 📝 Document Status

| Document | Status | Last Updated |
|----------|--------|--------------|
| INDEX.md | ✅ Complete | Current |
| README.md | ✅ Complete | Current |
| QUICK_START.md | ✅ Complete | Current |
| AUTOMATION_GUIDE.md | ✅ Complete | Current |
| COMMANDS_CHEATSHEET.md | ✅ Complete | Current |
| PROMPT_CREATE_CLASSIFICATION_TREE.md | ✅ Complete | Current |

---

**Need help? Start with [QUICK_START.md](QUICK_START.md)!**

**Ready to create your first classification?**
```bash
make create NAV=1
```
