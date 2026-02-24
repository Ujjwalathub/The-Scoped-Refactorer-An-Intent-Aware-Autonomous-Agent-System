# The Scoped Refactorer 🛡️🤖

### *ARMORIQ OpenClaw Hackathon Submission*

[cite_start]The Scoped Refactorer is an autonomous agent system designed to perform multi-step code refactoring while adhering to strict, user-defined safety boundaries[cite: 21, 22]. [cite_start]By implementing a **visible enforcement layer**, the system ensures that autonomy never results in a loss of control[cite: 19, 75].

## 🏗️ System Architecture
[cite_start]The project is built using a strict three-layer separation to ensure security and traceability[cite: 74, 100, 101]:

1.  [cite_start]**Layer 1: Reasoning (OpenClaw Agent)** – Analyzes source code and generates a structured Intent Model[cite: 83].
2.  [cite_start]**Layer 2: Validation (Policy Guard)** – A deterministic middleware that validates intents against a Policy Model before authorizing action[cite: 71].
3.  [cite_start]**Layer 3: Execution (The Claw)** – Performs file modifications and creates safety backups only upon validation[cite: 23, 71].



## 📜 Models

### Intent Model
[cite_start]The agent communicates its plan via a JSON structure[cite: 83]:
- `intent`: The action type (e.g., `refactor_code`).
- `target_file`: The path of the file to be modified.
- `reasoning`: A natural language explanation of the change.
- `proposed_change`: The specific code delta.

### Policy Model
[cite_start]Rules are defined in `policy.json` to ensure non-hardcoded enforcement[cite: 84, 88]:
- [cite_start]**Directory Scoped Access**: Restricted to `./project/src/`[cite: 86].
- [cite_start]**Blocked Files**: Hard-blocked access to `config.env`, `.pem`, and `secrets.json`[cite: 36, 43].
- [cite_start]**Content Type**: Limited to `.py`, `.js`, `.ts`, `.java`, `.cpp`, and `.go`[cite: 87].

## 🚀 Demo & Enforcement
[cite_start]The system demonstrates clear **Intent-Aware Enforcement**[cite: 26, 77]:

- [cite_start]✅ **Allowed Action**: Refactoring `math_utils.py` within the `/src` directory[cite: 78].
- [cite_start]❌ **Blocked Action**: Attempting to modify `outside_scope.py` or `config.env` triggers a deterministic block based on directory and filename constraints[cite: 79, 80].

## 🛠️ Setup & Usage

1. **Clone the Repo**:
   ```bash
   git clone [https://github.com/your-username/scoped-refactorer.git](https://github.com/your-username/scoped-refactorer.git)
