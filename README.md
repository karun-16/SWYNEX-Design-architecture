# SWYNEX — Design Architecture (Task 1)

**Project:** Simulated Demo Web Deployment  
**Task:** 1 — Design architecture  
**Input classification:** Fictional synthetic practice data supplied with the assignment  
**Execution mode:** Local validation only; no real cloud account or production system accessed.

## 1. Objective
Produce a logical test architecture showing identity, storage, and network boundaries; preserve and validate the supplied practice input; and provide reproducible evidence for normal, empty-input, and constraint-violation cases.

## 2. Architecture
Open the PNG preview below, [`architecture/architecture.svg`](architecture/architecture.svg) for the vector diagram, or [`architecture/architecture.mmd`](architecture/architecture.mmd) for editable Mermaid source.

![Demo Web Deployment logical architecture](architecture/architecture.png)

### Boundaries
- **Network:** A public HTTPS entry point forwards permitted web traffic to an application service in a private application subnet. The database and object storage are not directly exposed to the public internet.
- **Identity:** An identity provider authenticates users. Role-based access control separates administrator, application, and read-only permissions. MFA is proposed for privileged access.
- **Storage:** Structured application data is held in a private database; static assets and backups use private object storage. Access is mediated by application identity and least-privilege policies.
- **Operations:** Central logs, audit events, health checks, and metrics provide review evidence.

This is a logical reference design, not a deployed AWS/Azure/GCP topology. Provider-specific services, subnet CIDRs, scaling limits, availability targets, and pricing are intentionally not asserted because the brief does not specify a provider or workload service-level objectives.

## 3. Supplied inputs
The `inputs/` directory preserves the supplied files:
- `practice-data.csv` — 24 rows, 5 fields.
- `data-dictionary.csv` — field names, examples, and meanings/units.
- `mock-input.json` — supplied JSON mock input.
- `validation-template.csv` — supplied three-case validation template.
- Task brief, learning guide, and submission checklist PDFs.

The original CSV is not overwritten. `outputs/validated-practice-data.csv` is a separate working output.

## 4. Field definitions
| Field | Meaning from supplied dictionary | Handling in this project |
|---|---|---|
| `component` | Component; fictional practice value | Allowed values: `compute`, `storage`, `network` |
| `environment` | Environment; fictional practice value | Allowed values: `local`, `preview` |
| `requests` | Requests; fictional practice value | Numeric, whole number, non-negative |
| `storage_gb` | Storage gb; fictional practice value | Numeric, whole number, non-negative |
| `unit_cost` | Unit cost; fictional practice value | Numeric, non-negative; unit/currency not specified |

The allowed values and numeric constraints above are **documented project validation assumptions**, not additional facts stated in the supplied dictionary. No missing values are imputed. No currency is inferred for `unit_cost`.

## 5. Assumptions and decisions
1. The assignment is a fictional practice case, not a real client deployment.
2. Only supplied inputs are used for the normal case. T03 uses a temporary synthetic copy with a negative request value and an unsupported component; the original dataset is never modified.
3. `component` is restricted to the three observed categories in the supplied practice dataset.
4. `environment` is restricted to the two observed categories in the supplied practice dataset.
5. `requests` and `storage_gb` are treated as whole-number quantities; all numeric fields must be non-negative.
6. `unit_cost` has no currency or billing-period definition in the supplied dictionary; it is retained as a numeric input and not converted into a monetary estimate.
7. The architecture is provider-neutral because the task brief does not require a named cloud provider.
8. No credentials, personal records, or production endpoints are used.


## 6. Processing workflow

The project follows a reproducible input-to-output validation workflow.

1. **Input inspection:** Read the supplied practice-data.csv and data-dictionary.csv files. Identify the five fields, record count, and documented meanings.
2. **Assumption definition:** Document the permitted component and environment values, non-negative numeric constraints, and whole-number requirements.
3. **Normal validation:** Execute the validator against the original supplied CSV without modifying it.
4. **Negative testing:** Generate temporary CSV fixtures for empty input, missing required columns, and constraint violations.
5. **Validation results:** Record expected behaviour, observed behaviour, pass/fail status, and evidence file paths in outputs/validation-results.csv.
6. **Output preservation:** Keep the original input unchanged and maintain the validated working output separately in outputs/validated-practice-data.csv.
7. **Reproducibility:** Run python src/run_validation_tests.py to regenerate the validation evidence and completed results.

The supplied inputs/validation-template.csv is preserved unchanged as the original template. Its three test scenarios are completed in outputs/validation-results.csv using the same result fields, with detailed observations and evidence references.


## 7. Reproduce locally
Requirements: Python 3.9+; no third-party packages required. Run commands from the repository root.

Run the complete three-scenario test suite:

```bash
python src/run_validation_tests.py
```

Expected summary:

```text
VALIDATION TEST SUITE PASSED: 3/3
T01: PASS — 24 data rows checked; 0 validation errors.
T02: PASS — Empty input and missing required columns are rejected.
T03: PASS — negative requests and unsupported component are rejected.
```

The test runner creates temporary empty and invalid CSV fixtures, executes the same validator, writes the detailed evidence logs and updates `outputs/validation-results.csv`. Temporary fixtures are deleted automatically. The supplied original CSV is not modified.

To validate only the supplied normal input:

```bash
python src/validate_input.py inputs/practice-data.csv
```

Expected output:

```text
VALIDATION PASSED
Input: inputs/practice-data.csv
All required fields and documented constraints passed.
```

## 8. Limitations / not implemented
- No live cloud infrastructure was provisioned; this task's project context is simulated and its working conditions prohibit accessing real accounts or production systems.
- The diagram is logical and does not include provider-specific resources, real IP ranges, deployment manifests, or credentials.
- No performance benchmark, real traffic load test, or real cloud cost estimate is claimed.
- `unit_cost` lacks a currency/unit definition; no currency conversion or total bill is calculated.
- Authentication, MFA, network rules, backups, monitoring, and role permissions are design recommendations, not live configured services.

## 9. File map
- `architecture/` — diagram source and rendered SVG.
- `inputs/` — unchanged supplied source files.
- `outputs/` — validated working CSV and completed validation template.
- `src/` — validator and reproducible three-case test runner.
- `evidence/` — test logs and complete test-suite run for T01–T03.

---
Prepared for SWYNEX Cloud Computing Internship — Task 1. Synthetic practice project only.
