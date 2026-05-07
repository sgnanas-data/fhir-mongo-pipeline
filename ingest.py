"""
FHIR Bulk Data Ingestion Pipeline
Author: Susitra Gnanasambhandam

Ingests bulk FHIR NDJSON exports into MongoDB.
Supports 11 FHIR resource types used in clinical analytics.
"""

import os
import json
import logging
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, BulkWriteError

# --- Logging Setup ---
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
log = logging.getLogger(__name__)

# --- Config ---
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
DB_NAME = os.getenv("FHIR_DB", "fhir_ehr")
DATA_DIR = os.getenv("FHIR_DATA_DIR", "data/fhir-export/")

# Supported FHIR resource types
RESOURCE_TYPES = [
    "Patient",
    "Observation",
    "Condition",
    "Encounter",
    "MedicationRequest",
    "Procedure",
    "DiagnosticReport",
    "Immunization",
    "Device",
    "AllergyIntolerance",
    "DocumentReference",
]


def connect_mongo(uri: str = MONGO_URI, db_name: str = DB_NAME):
    """Connect to MongoDB and return client + db."""
    try:
        client = MongoClient(uri, serverSelectionTimeoutMS=5000)
        client.admin.command("ping")
        db = client[db_name]
        log.info(f"Connected to MongoDB — database: '{db_name}'")
        return client, db
    except ConnectionFailure as e:
        log.error(f"MongoDB connection failed: {e}")
        raise


def parse_ndjson(file_path: str) -> list[dict]:
    """
    Parse a NDJSON file (one JSON object per line).
    Returns a list of dicts.
    """
    records = []
    with open(file_path, "r", encoding="utf-8") as f:
        for line_num, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError as e:
                log.warning(f"Skipping line {line_num} in {file_path}: {e}")
    return records


def find_ndjson_file(resource_type: str, data_dir: str) -> str | None:
    """
    Locate the NDJSON file for a given FHIR resource type.
    Supports filenames like: Patient.ndjson, Patient.000.ndjson
    """
    candidates = [
        f"{resource_type}.ndjson",
        f"{resource_type}.000.ndjson",
    ]
    for name in candidates:
        path = os.path.join(data_dir, name)
        if os.path.exists(path):
            return path
    return None


def ingest_resource(db, resource_type: str, data_dir: str, drop_existing: bool = True):
    """
    Load one FHIR resource type from NDJSON into MongoDB.
    Drops and recreates the collection if drop_existing=True.
    """
    file_path = find_ndjson_file(resource_type, data_dir)

    if not file_path:
        log.warning(f"No file found for resource type: {resource_type} — skipping.")
        return 0

    records = parse_ndjson(file_path)
    if not records:
        log.warning(f"No records parsed from {file_path} — skipping.")
        return 0

    collection = db[resource_type]

    if drop_existing:
        collection.drop()
        log.info(f"Dropped existing collection: {resource_type}")

    try:
        result = collection.insert_many(records, ordered=False)
        count = len(result.inserted_ids)
        log.info(f"Inserted {count} records into '{resource_type}'")
        return count
    except BulkWriteError as bwe:
        log.error(f"Bulk write error for {resource_type}: {bwe.details}")
        return 0


def run_pipeline(data_dir: str = DATA_DIR, drop_existing: bool = True):
    """
    Main pipeline: connects to MongoDB and ingests all FHIR resource types.
    """
    log.info("Starting FHIR ingestion pipeline...")
    log.info(f"Data directory: {data_dir}")

    client, db = connect_mongo()

    summary = {}
    total = 0

    for resource_type in RESOURCE_TYPES:
        count = ingest_resource(db, resource_type, data_dir, drop_existing)
        summary[resource_type] = count
        total += count

    client.close()

    log.info("=" * 50)
    log.info("Ingestion complete. Summary:")
    for resource, count in summary.items():
        status = f"{count} records" if count > 0 else "skipped (no file)"
        log.info(f"  {resource:<25} {status}")
    log.info(f"  {'TOTAL':<25} {total} records")
    log.info("=" * 50)

    return summary


if __name__ == "__main__":
    run_pipeline()
