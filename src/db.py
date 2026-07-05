"""Dummy 'Oracle/SQL' source system, backed by SQLite for local demo purposes.

Swapping to a real Oracle/SQL Server source later only means changing
get_connection() to open that driver's connection instead of sqlite3 -
everything downstream just consumes rows from EXTRACT_PARTNERS_SQL.
"""
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "partners.db"

PARTNERS = [
    {
        "partner_id": "P-1001",
        "partner_name": "Acme Logistics",
        "industry": "Logistics",
        "region": "North America",
        "country": "USA",
        "contact_name": "Laura Simmons",
        "contact_email": "laura.simmons@acmelogistics.com",
        "integration_type": "REST API",
        "data_format": "JSON",
        "sla_uptime_pct": 99.9,
        "contract_start_date": "2023-02-15",
        "contract_value_usd": 250000,
        "status": "Active",
        "notes": "Streams real-time shipment tracking events. Considered a reference integration for new API partners.",
    },
    {
        "partner_id": "P-1002",
        "partner_name": "Nordic Health Systems",
        "industry": "Healthcare",
        "region": "Europe",
        "country": "Sweden",
        "contact_name": "Erik Lindqvist",
        "contact_email": "erik.lindqvist@nordichealth.se",
        "integration_type": "SFTP batch",
        "data_format": "HL7/CSV",
        "sla_uptime_pct": 99.5,
        "contract_start_date": "2022-09-01",
        "contract_value_usd": 180000,
        "status": "Active",
        "notes": "Nightly batch sync of patient records. Subject to HIPAA and GDPR compliance review each quarter.",
    },
    {
        "partner_id": "P-1003",
        "partner_name": "Sakura Retail Co",
        "industry": "Retail",
        "region": "Asia Pacific",
        "country": "Japan",
        "contact_name": "Mio Tanaka",
        "contact_email": "mio.tanaka@sakuraretail.jp",
        "integration_type": "EDI",
        "data_format": "EDI X12",
        "sla_uptime_pct": 99.0,
        "contract_start_date": "2024-05-20",
        "contract_value_usd": 95000,
        "status": "Onboarding",
        "notes": "Migrating point-of-sale transaction feed from legacy EDI X12 to a REST API in the next contract cycle.",
    },
    {
        "partner_id": "P-1004",
        "partner_name": "Andes Mining Corp",
        "industry": "Mining",
        "region": "South America",
        "country": "Chile",
        "contact_name": "Camila Rojas",
        "contact_email": "camila.rojas@andesmining.cl",
        "integration_type": "Kafka message queue",
        "data_format": "Avro",
        "sla_uptime_pct": 98.5,
        "contract_start_date": "2021-11-10",
        "contract_value_usd": 310000,
        "status": "At Risk",
        "notes": "Intermittent connector failures traced to firewall changes on the partner side; escalated to L2 support.",
    },
]

EXTRACT_PARTNERS_SQL = """
    SELECT partner_id, partner_name, industry, region, country,
           contact_name, contact_email, integration_type, data_format,
           sla_uptime_pct, contract_start_date, contract_value_usd,
           status, notes
    FROM partners
    ORDER BY partner_id
"""


def get_connection() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(seed: bool = True) -> None:
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS partners (
            partner_id TEXT PRIMARY KEY,
            partner_name TEXT,
            industry TEXT,
            region TEXT,
            country TEXT,
            contact_name TEXT,
            contact_email TEXT,
            integration_type TEXT,
            data_format TEXT,
            sla_uptime_pct REAL,
            contract_start_date TEXT,
            contract_value_usd INTEGER,
            status TEXT,
            notes TEXT
        )
    """)
    if seed:
        conn.executemany(
            f"""INSERT OR REPLACE INTO partners VALUES (
                :partner_id, :partner_name, :industry, :region, :country,
                :contact_name, :contact_email, :integration_type, :data_format,
                :sla_uptime_pct, :contract_start_date, :contract_value_usd,
                :status, :notes
            )""",
            PARTNERS,
        )
    conn.commit()
    conn.close()


def extract_partners() -> list[dict]:
    conn = get_connection()
    rows = conn.execute(EXTRACT_PARTNERS_SQL).fetchall()
    conn.close()
    return [dict(row) for row in rows]


if __name__ == "__main__":
    init_db()
    for row in extract_partners():
        print(row)
