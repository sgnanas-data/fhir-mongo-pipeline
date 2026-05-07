# FHIR Bulk Data Ingestion Pipeline

A Python pipeline that ingests bulk **FHIR NDJSON** healthcare exports into **MongoDB** — simulating a real-world EHR data backend for clinical analytics, decision support, and downstream dashboards.

---

## What This Does

Bulk FHIR exports (used by hospital systems, payers, and health apps) deliver patient data as `.ndjson` files — one JSON record per line, per resource type. This pipeline:

1. Reads those NDJSON files from a local directory
2. Parses each line into a structured Python dict
3. Drops and recreates MongoDB collections (clean slate)
4. Inserts all records with error handling and logging
5. Prints a full ingestion summary

---

## Supported FHIR Resource Types

| Resource Type | Description |
|---|---|
| `Patient` | Demographics, identifiers |
| `Observation` | Lab results, vitals |
| `Condition` | Diagnoses, problem list |
| `Encounter` | Visits, admissions |
| `MedicationRequest` | Prescriptions |
| `Procedure` | Clinical procedures |
| `DiagnosticReport` | Lab/imaging reports |
| `Immunization` | Vaccine records |
| `Device` | Medical devices |
| `AllergyIntolerance` | Allergy records |
| `DocumentReference` | Clinical documents |

---

## Project Structure

```
fhir-mongo-pipeline/
├── ingest.py           # Main pipeline script
├── requirements.txt    # Python dependencies
├── .env.example        # Environment variable template
├── .gitignore
└── README.md
```

---

## Setup & Usage

### 1. Clone the repo

```bash
git clone https://github.com/sgnanas-data/fhir-mongo-pipeline.git
cd fhir-mongo-pipeline
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment

```bash
cp .env.example .env
# Edit .env with your MongoDB URI and data path
```

### 4. Add your FHIR data

Place your NDJSON files in the data directory:

```
data/fhir-export/
├── Patient.ndjson
├── Observation.ndjson
├── Condition.ndjson
...
```

> Supports both `Patient.ndjson` and `Patient.000.ndjson` filename formats.

> Free synthetic FHIR datasets: [Synthea](https://synthea.mitre.org/downloads)

### 5. Run the pipeline

```bash
python ingest.py
```

### Sample output

```
2026-05-07 [INFO] Connected to MongoDB — database: 'fhir_ehr'
2026-05-07 [INFO] Starting FHIR ingestion pipeline...
2026-05-07 [INFO] Dropped existing collection: Patient
2026-05-07 [INFO] Inserted 100 records into 'Patient'
2026-05-07 [INFO] Inserted 1432 records into 'Observation'
2026-05-07 [INFO] Inserted 387 records into 'Condition'
...
==================================================
Ingestion complete. Summary:
  Patient                   100 records
  Observation               1432 records
  Condition                 387 records
  Encounter                 612 records
  MedicationRequest         298 records
  Procedure                 445 records
  DiagnosticReport          213 records
  Immunization              189 records
  Device                    skipped (no file)
  AllergyIntolerance        94 records
  DocumentReference         skipped (no file)
  TOTAL                     3770 records
==================================================
```

---

## Why MongoDB for FHIR?

FHIR resources are deeply nested JSON objects — MongoDB's document model preserves this structure natively without flattening or schema migrations. This makes it ideal for:

- Clinical analytics and dashboards
- Clinical Decision Support (CDS) services
- FHIR-based API backends
- Exploratory research data pipelines

---

## Skills Demonstrated

- FHIR R4 resource types and bulk export format (NDJSON)
- Python data pipeline design (modular, configurable, error-handled)
- MongoDB document modeling for healthcare data
- Environment-based configuration (`.env`)
- Clinical data infrastructure patterns used in real EHR systems

---

## Background

Built as part of graduate coursework in **Biomedical Data Science & Informatics** at Clemson University, then independently refactored and extended with production-grade patterns including structured logging, environment configuration, and robust error handling.

Synthetic patient data generated using [Synthea](https://synthea.mitre.org/) — no real patient data is used or stored.

---

## Author

**Susitra Gnanasambhandam**  
MS Biomedical Data Science & Informatics — Clemson University  
[LinkedIn](https://linkedin.com/in/susitrag192a) | [Portfolio](https://sgnanas-data.github.io/susi-portfolio)
