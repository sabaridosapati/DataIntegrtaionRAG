"""Renders extracted SQL rows into narrative NLP text via a Jinja2 template."""
from pathlib import Path
from jinja2 import Environment, FileSystemLoader

TEMPLATE_DIR = Path(__file__).resolve().parent / "templates"

_env = Environment(loader=FileSystemLoader(str(TEMPLATE_DIR)))
_template = _env.get_template("partner_profile.j2")


def row_to_text(row: dict) -> str:
    return _template.render(**row).strip()


def rows_to_documents(rows: list[dict]) -> list[dict]:
    """Returns [{"id": partner_id, "text": ..., "metadata": row}, ...]"""
    return [
        {"id": row["partner_id"], "text": row_to_text(row), "metadata": row}
        for row in rows
    ]


if __name__ == "__main__":
    from db import extract_partners, init_db

    init_db()
    for doc in rows_to_documents(extract_partners()):
        print(doc["text"])
        print("---")
