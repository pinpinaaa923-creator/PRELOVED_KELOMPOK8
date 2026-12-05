from datetime import datetime
import pandas as pd


class PrelovedParser:

    @staticmethod
    def parse_products(
        raw_rows: list, keyword: str, client=None, fetch_detail: bool = False
    ) -> pd.DataFrame:
        parsed_records = []
        scraped_timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        for item in raw_rows:
            product_id = item.get("id")
            if product_id is None:
                continue

            slug = item.get("slug", "")
            product_url = (
                f"https://preloved.co.id/p/{slug}"
                if slug
                else f"https://preloved.co.id/product/{product_id}"
            )

            categories_list = [
                cat.get("slug", "")
                for cat in (item.get("categories") or [])
                if cat.get("slug")
            ]
            categories_str = (
                ", ".join(categories_list) if categories_list else "Umum"
            )

            condition_obj = item.get("product_condition") or {}
            condition = condition_obj.get("title", "Tidak disebutkan")

            size_obj = item.get("size") or {}
            size = (
                size_obj.get("intl")
                or size_obj.get("eu")
                or size_obj.get("us")
                or "All Size"
            )

            images = item.get("images") or []
            thumbnail_url = images[0].get("url", "") if images else ""

            description = item.get("description", "")
            if fetch_detail and client and product_id:
                detail_data = client.fetch_product_detail(product_id)
                description = detail_data.get(
                    "description", "Deskripsi tersedia di halaman produk"
                )
            elif not description:
                description = f"Produk {item.get('title', '')} kondisi {condition} (Ukuran: {size})"

            parsed_records.append({
                "product_id": str(product_id),
                "seller_id": str(item.get("sellerId") or ""),
                "title": str(item.get("title") or "").strip(),
                "price": int(float(item.get("price") or 0)),
                "condition": str(condition),
                "size": str(size),
                "categories": str(categories_str),
                "like_count": int(float(item.get("likeCount") or 0)),
                "created_at": str(item.get("createdAt") or ""),
                "product_url": str(product_url),
                "thumbnail_url": str(thumbnail_url),
                "description": str(description).strip(),
                "search_keyword": str(keyword),
                "scraped_at": scraped_timestamp,
            })

        df = pd.DataFrame(parsed_records)
        if not df.empty:
            df.drop_duplicates(subset=["product_id"], inplace=True)
        return df