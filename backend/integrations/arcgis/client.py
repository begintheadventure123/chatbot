import requests


class ArcGisFeatureClient:
    def __init__(self, feature_url: str, token: str | None = None):
        self.feature_url = feature_url
        self.token = token

    def fetch_features(self, result_offset: int = 0, result_record_count: int = 2000) -> dict:
        params = {
            "f": "json",
            "where": "1=1",
            "outFields": "*",
            "returnGeometry": "true",
            "resultOffset": result_offset,
            "resultRecordCount": result_record_count,
        }
        if self.token:
            params["token"] = self.token
        response = requests.get(self.feature_url, params=params, timeout=60)
        response.raise_for_status()
        return response.json()
