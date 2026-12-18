from src.transform.common import (
    get_minio_client,
    load_latest_bronze_tables,
    upload_silver_parquet,
    upload_quarantine_parquet,
)

from src.transform.customers import transform_customers
from src.transform.products import transform_products
from src.transform.sellers import transform_sellers
from src.transform.orders import transform_orders
from src.transform.order_items import transform_order_items
from src.transform.order_payments import transform_order_payments
from src.transform.order_reviews import transform_order_reviews
from src.transform.geolocation import transform_geolocation
from src.transform.product_category_translation import transform_category_translation

from src.quality.customers import validate_customers
from src.quality.products import validate_products
from src.quality.sellers import validate_sellers
from src.quality.orders import validate_orders
from src.quality.order_items import validate_order_items
from src.quality.order_payments import validate_order_payments
from src.quality.order_reviews import validate_order_reviews
from src.quality.geolocation import validate_geolocation
from src.quality.product_category_translation import validate_category_translation


def main():

    # koneksi minio
    s3 = get_minio_client()

    # ambil tabel bronze terbaru
    tables = load_latest_bronze_tables(s3)

    transformation = {
        "olist_customers_dataset": {
            "transform": transform_customers,
            "validate": validate_customers,
        },
        "olist_products_dataset": {
            "transform": transform_products,
            "validate": validate_products,
        },
        "olist_sellers_dataset": {
            "transform": transform_sellers,
            "validate": validate_sellers,
        },
        "olist_orders_dataset": {
            "transform": transform_orders,
            "validate": validate_orders,
        },
        "olist_order_items_dataset": {
            "transform": transform_order_items,
            "validate": validate_order_items,
        },
        "olist_order_payments_dataset": {
            "transform": transform_order_payments,
            "validate": validate_order_payments,
        },
        "olist_order_reviews_dataset": {
            "transform": transform_order_reviews,
            "validate": validate_order_reviews,
        },
        "olist_geolocation_dataset": {
            "transform": transform_geolocation,
            "validate": validate_geolocation,
        },
        "product_category_name_translation": {
            "transform": transform_category_translation,
            "validate": validate_category_translation,
        },
    }

    for table_name, function in transformation.items():
        print(f"\nProcessing {table_name}")

        # dataframe bronze
        df_bronze = tables[table_name]

        # bronze to silver
        df_silver = function["transform"](df_bronze)

        # validasi
        clean_df, quarantine_df, report = function["validate"](df_silver)

        silver_result = upload_silver_parquet(s3=s3, df=clean_df, table_name=table_name)

        print("Silver result:", silver_result)

        # Upload data quarantine jika ada
        if not quarantine_df.empty:
            quarantine_result = upload_quarantine_parquet(
                s3=s3,
                df=quarantine_df,
                table_name=table_name,
            )

            print("Quarantine result:", quarantine_result)
        else:
            print("No quarantine data.")

        print(f"Clean rows: {len(clean_df)}")
        print(f"Quarantine rows: {len(quarantine_df)}")

        for rule in report:
            print(
                f"{rule['rule_name']}: "
                f"{rule['violations']} violations "
                f"({rule['rule_type']})"
            )


if __name__ == "__main__":
    main()
