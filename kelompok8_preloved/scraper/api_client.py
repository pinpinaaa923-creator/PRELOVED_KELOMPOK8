import time
import requests


class PrelovedMobileClient:
    BASE_URL = "https://preloved.co.id/web-api/product"

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": (
                "Mozilla/5.0 (Linux; Android 14; SM-A155F) AppleWebKit/537.36 "
                "(KHTML, like Gecko) Chrome/128.0.6613.127 Mobile Safari/537.36"
            ),
            "Accept": "application/json, text/plain, */*",
            "Accept-Language": "id-ID,id;q=0.9,en-US;q=0.8",
            "Referer": "https://preloved.co.id/",
            "Origin": "https://preloved.co.id",
        })

    def fetch_products(
        self, query: str = "jersey", limit: int = 20, max_pages: int = 2
    ) -> list:
        all_rows = []
        cursor = None

        for page in range(1, max_pages + 1):
            params = {
                "limit": limit,
                "q": query,
                "sort": "relevance",
                "desktop": "false",
            }
            if cursor:
                params["cursor"] = cursor

            try:
                response = self.session.get(
                    self.BASE_URL, params=params, timeout=15
                )
                response.raise_for_status()
                payload = response.json()

                rows = payload.get("rows", [])
                if not rows:
                    break

                all_rows.extend(rows)
                cursor = payload.get("nextCursor") or payload.get("cursor")
                if not cursor:
                    break

                time.sleep(1)
            except requests.RequestException as e:
                print(f"[ERROR] Gagal mengambil halaman {page}: {e}")
                break

        return all_rows

    def fetch_product_detail(self, product_id) -> dict:
        detail_url = f"{self.BASE_URL}/{product_id}"
        try:
            response = self.session.get(detail_url, timeout=10)
            if response.status_code == 200:
                return response.json()
        except requests.RequestException:
            pass
        return {}