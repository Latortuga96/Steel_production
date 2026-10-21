"""Build the factual source dossier from cached documents and access records."""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]


def main():
    access = pd.read_csv(ROOT / "metadata/source_access.csv").fillna("")
    rows = []
    verified_web = {
        "R05": "Full public asset page inspected; contemporary fields not backdated",
        "R06": "Full public tracker description; March/September 2026 release; download form present, no historical snapshot obtained",
        "R08": "Full methodology page inspected via web; dated 2024-09-08",
        "R09": "Registration form inspected only; no form submitted or polygons obtained",
        "R10": "Terms inspected via web; CC BY-NC 4.0 with source exceptions; polygons not used",
        "R11": "Official processing documentation inspected",
        "R12": "April 2023 quality report inspected; date 2023-04-12",
        "R13": "Official sensor specification inspected",
        "R14": "Official API documentation and actual catalogue query inspected",
        "R15": "Annual emissions metadata inspected; not steel-output labels",
    }
    excerpts = {
        "R17": "Primary publisher indexed extract corroborates 3.1 Mt; complete original file inaccessible",
        "R20": "Primary publisher indexed extract corroborates September 2023 idling and idle during 2024; complete original inaccessible",
        "R21": "Indexed company quarterly results are group/segment totals, not Fos monthly labels",
        "R22": "Indexed company annual/quarterly results are group/segment totals, not Fos monthly labels",
        "R23": "Primary publisher indexed extract corroborates 3.0 Mt in 2020; complete original inaccessible",
        "R24": "Primary publisher indexed extract corroborates 3.8 Mt in 2019, p.53; complete original inaccessible",
    }
    for r in access.to_dict("records"):
        sid = r["source_id"]
        status = "downloaded_not_fact_verified"
        note = "Access result retained; no factual reliance unless specified"
        if sid in verified_web:
            status = "inspected"
            note = verified_web[sid]
        elif sid in excerpts:
            status = "indexed_excerpt_only"
            note = excerpts[sid]
        elif sid in ["R03", "R07"]:
            status = "downloaded_and_inspected"
            note = "Text and relevant PDF pages inspected locally"
        elif r["status"] == "unavailable":
            status = "unavailable"
            note = "Not inspected in full; see access error"
        rows.append(
            {
                **r,
                "verification_status": status,
                "verification_note": note,
                "value": None,
                "unit": None,
                "period": None,
                "entity_boundary": None,
                "document_page": None,
                "publication_date": None,
                "quantity_status": "context_only",
                "confidence": "not_applicable",
                "usage_rights": "Public document; factual citation only; full copyrighted source not redistributed",
            }
        )
    source = pd.DataFrame(rows)

    def fact(sid, **values):
        for key, value in values.items():
            source.loc[source.source_id == sid, key] = value

    fact(
        "R03",
        value="4000000",
        unit="tonnes crude steel/year capacity",
        period="2025 description; 2023 applicability unverified",
        entity_boundary="Fos-sur-Mer site, two BFs",
        document_page="printed 6, PDF index 5; also p.14",
        publication_date="2025-04 (PDF created 2025-04-18; publication day unknown)",
        quantity_status="nominal_capacity_later_reference",
        confidence="high for document; provisional for 2023",
    )
    fact(
        "R07",
        value="27",
        unit="percent reported facility discrepancy in another model",
        period="2018/2019",
        entity_boundary="Fos-sur-Mer benchmark, not current model",
        document_page="printed 28-29, PDF index 14; methods PDF indices 6-7",
        publication_date="2021-09-03",
        quantity_status="published_model_benchmark",
        confidence="verified table; not transferable accuracy",
    )
    old = pd.read_csv(ROOT / "metadata/references.csv").fillna("")
    for r in old.to_dict("records"):
        if r["id"] == "S01":
            rowsource = {
                "source_id": "S01",
                "title": r["title"],
                "url": r["url"],
                "verification_status": "local_company_pdf_inspected",
                "verification_note": "Corporate-authored mirror pp.97/99 inspected; SEC direct access failed",
                "value": "2400000",
                "unit": "tonnes crude steel",
                "period": "calendar 2023",
                "entity_boundary": "ArcelorMittal Mediterranee: Fos-sur-Mer + Saint-Chely finishing",
                "document_page": "printed 97 and 99; PDF indices 96 and 98",
                "publication_date": "2024-03 (PDF edition 2024-03-27; first publication day unknown)",
                "quantity_status": "reported_annual_entity_output",
                "confidence": "high for annual reporting unit; not a matched H2/month label",
                "usage_rights": "Company copyright; facts cited, source PDF not redistributed",
            }
            source = pd.concat([source, pd.DataFrame([rowsource])], ignore_index=True)
    source.to_csv(ROOT / "metadata/sources.csv", index=False)
    history = []
    for year, tonnes, sid, status, page in [
        (2019, 3800000, "R24", "primary_indexed_extract_only", "53"),
        (
            2020,
            3000000,
            "R23",
            "primary_indexed_extract_only",
            "Europe property table; page unverified",
        ),
        (
            2021,
            3400000,
            "R05;R18",
            "GEM value; primary file unavailable; unverified",
            "GEM table 8",
        ),
        (
            2022,
            3100000,
            "R17",
            "primary_indexed_extract_only",
            "Europe property table; page unverified",
        ),
        (2023, 2400000, "S01", "primary_company_pdf_verified", "97;99"),
    ]:
        history.append(
            {
                "year": year,
                "crude_steel_tonnes": tonnes,
                "source_id": sid,
                "document_page": page,
                "verification_status": status,
                "entity_boundary": "Mediterranee reporting unit, Fos-sur-Mer/Saint-Chely",
                "site_attribution": "Fos is integrated steelmaking; Saint-Chely finishing; attribution plausible but not an independent site-metered label",
                "used_in_fitting": False,
            }
        )
    pd.DataFrame(history).to_csv(ROOT / "metadata/production_history.csv", index=False)
    pd.DataFrame(
        [
            {
                "asset": "site",
                "value": 4000000,
                "unit": "tonnes crude steel/year",
                "source_id": "R03",
                "valid_year": "2025 reference; provisional 2023 scenario",
                "status": "later_nominal_reference",
            },
            {
                "asset": "BF2",
                "value": 2000000,
                "unit": "tonnes/year; hot metal vs steel equivalent ambiguous",
                "source_id": "S03",
                "valid_year": "2023",
                "status": "unverified_unit_basis",
            },
            {
                "asset": "BF1",
                "value": None,
                "unit": "tonnes hot metal/year",
                "source_id": "ASSUMED",
                "valid_year": "2023",
                "status": "no_verified_rating; scenarios 1.6/2.0/2.4 Mt",
            },
            {
                "asset": "BOF1+BOF2",
                "value": 5100000,
                "unit": "tonnes crude steel/year unit sum",
                "source_id": "R05",
                "valid_year": "2026 current page",
                "status": "excluded_from_2023_effective_capacity",
            },
            {
                "asset": "future_EAF",
                "value": 2000000,
                "unit": "tonnes crude steel/year",
                "source_id": "R05",
                "valid_year": "announced future project",
                "status": "excluded_not_operating_2023",
            },
            {
                "asset": "site_whitepaper_assumption",
                "value": 5500000,
                "unit": "tonnes steel/year assumed capacity",
                "source_id": "R07",
                "valid_year": "2021 study",
                "status": "not_regulatory_limit; not_used",
            },
        ]
    ).to_csv(ROOT / "metadata/capacity_registry.csv", index=False)
    pd.DataFrame(
        [
            {
                "asset": "bf1",
                "event": "temporary idling",
                "event_start": "2023-09-01",
                "event_end": "2023-09-30",
                "date_precision": "month",
                "source_id": "S01;R20",
                "publication_period": "2024-03;2025 retrospective",
                "validation_role": "post-fit month corroboration; no exact day",
            },
            {
                "asset": "bf2",
                "event": "restart",
                "event_start": "2023-04-01",
                "event_end": "2023-04-30",
                "date_precision": "month",
                "source_id": "S01",
                "publication_period": "2024-03 retrospective",
                "validation_role": "context outside supplied observation window",
            },
            {
                "asset": "bf2",
                "event": "temporary idling",
                "event_start": "2022-12-01",
                "event_end": "2022-12-31",
                "date_precision": "month",
                "source_id": "S01",
                "publication_period": "2024-03 retrospective",
                "validation_role": "context outside supplied observation window",
            },
        ]
    ).to_csv(ROOT / "metadata/operational_events.csv", index=False)
    print("Saved source, output history, capacity and operating-event registries")


if __name__ == "__main__":
    main()
