from typing import Any

from backend.core.config import Settings
from backend.data.postgres.client import PostgresClient


class StructuredIncidentRepository:
    """Repository for dashboard-style factual questions."""

    ALLOWED_FILTERS = {"country", "countries", "year", "month", "day", "weapon", "weapons", "incident_type"}

    def __init__(self, client: PostgresClient, settings: Settings):
        self.client = client
        self.table = settings.dashboard_table

    def count(self, filters: dict[str, Any]) -> dict[str, Any]:
        where, params = self._where(filters)
        sql = f"SELECT COUNT(*) AS value FROM {self.table}{where}"
        count = self.client.scalar(sql, params) or 0
        rows = self.latest(filters, limit=3)["rows"] if count else []
        return {
            "rows": rows,
            "facts": {"count": count},
            "result_count": count,
            "filters": filters,
            "sql_query": sql,
            "map_result_ids": self.map_ids(filters) if count >= 15 else [],
        }

    def latest(self, filters: dict[str, Any], limit: int = 1) -> dict[str, Any]:
        where, params = self._where(filters)
        sql = (
            "SELECT global_id, report_id, incident_headline, incident_summary, incident_date, country, "
            f"weapons, groups_involved, report_url FROM {self.table}{where} "
            "ORDER BY incident_date DESC NULLS LAST LIMIT :limit"
        )
        rows = self.client.query(sql, {**params, "limit": limit})
        return {"rows": rows, "facts": {"latest": rows[0] if rows else None}, "result_count": len(rows), "filters": filters, "sql_query": sql}

    def rank_by_country(self, filters: dict[str, Any], limit: int = 10) -> dict[str, Any]:
        where, params = self._where(filters)
        sql = (
            f"SELECT country AS group_value, COUNT(*) AS incident_count FROM {self.table}{where}"
            f"{' AND' if where else ' WHERE'} country IS NOT NULL AND country <> '' "
            "GROUP BY country ORDER BY incident_count DESC, country ASC LIMIT :limit"
        )
        rows = self.client.query(sql, {**params, "limit": limit})
        selected = rows[0] if rows else None
        selected_filters = {**filters, "country": selected["group_value"]} if selected else filters
        return {
            "rows": rows,
            "facts": {"ranking": rows, "selected": selected},
            "result_count": selected["incident_count"] if selected else 0,
            "filters": filters,
            "sql_query": sql,
            "map_result_ids": self.map_ids(selected_filters) if selected and selected["incident_count"] >= 15 else [],
        }

    def map_ids(self, filters: dict[str, Any]) -> list[str]:
        where, params = self._where(filters)
        sql = f"SELECT global_id FROM {self.table}{where} ORDER BY incident_date DESC NULLS LAST"
        return [row["global_id"] for row in self.client.query(sql, params) if row.get("global_id")]

    def data_as_of(self) -> str | None:
        sql = f"SELECT MAX(incident_date) AS data_as_of FROM {self.table}"
        value = self.client.scalar(sql)
        return value.isoformat() if hasattr(value, "isoformat") else value

    def _where(self, filters: dict[str, Any]) -> tuple[str, dict[str, Any]]:
        clauses = []
        params: dict[str, Any] = {}
        countries = filters.get("countries")
        if countries:
            clauses.append("country = ANY(:countries)")
            params["countries"] = countries
        elif filters.get("country"):
            clauses.append("country = :country")
            params["country"] = filters["country"]
        if filters.get("year"):
            clauses.append("incident_year = :year")
            params["year"] = int(filters["year"])
        if filters.get("month"):
            clauses.append("incident_month = :month")
            params["month"] = int(filters["month"])
        if filters.get("day"):
            clauses.append("incident_day = :day")
            params["day"] = int(filters["day"])
        weapons = filters.get("weapons") or ([filters["weapon"]] if filters.get("weapon") else [])
        if weapons:
            clauses.append("weapons && :weapons")
            params["weapons"] = weapons
        return (f" WHERE {' AND '.join(clauses)}" if clauses else ""), params
