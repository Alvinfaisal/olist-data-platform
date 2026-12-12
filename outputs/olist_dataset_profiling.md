## Tabel: olist_customers_dataset.csv
* **Total Baris:** 99,441

### Statistik Kolom

| Nama Kolom | % Null | Jumlah Unik | Keterangan / Rentang Tanggal |
| :--- | :--- | :--- | :--- |
| `customer_id` | 0.00% | 99,441 | **Primary Key Candidate** |
| `customer_unique_id` | 0.00% | 96,096 | - |
| `customer_zip_code_prefix` | 0.00% | 14,994 | - |
| `customer_city` | 0.00% | 4,119 | - |
| `customer_state` | 0.00% | 27 | - |

### Pengecekan Duplikat Persis (Exact Duplicate)

* **Jumlah Baris Duplikat:** 0 baris

---

## Tabel: olist_geolocation_dataset.csv
* **Total Baris:** 1,000,163

### Statistik Kolom

| Nama Kolom | % Null | Jumlah Unik | Keterangan / Rentang Tanggal |
| :--- | :--- | :--- | :--- |
| `geolocation_zip_code_prefix` | 0.00% | 19,015 | - |
| `geolocation_lat` | 0.00% | 717,372 | - |
| `geolocation_lng` | 0.00% | 717,615 | - |
| `geolocation_city` | 0.00% | 8,011 | - |
| `geolocation_state` | 0.00% | 27 | - |

### Pengecekan Duplikat Persis (Exact Duplicate)

* **Jumlah Baris Duplikat:** 261,831 baris

---

## Tabel: olist_orders_dataset.csv
* **Total Baris:** 99,441

### Statistik Kolom

| Nama Kolom | % Null | Jumlah Unik | Keterangan / Rentang Tanggal |
| :--- | :--- | :--- | :--- |
| `order_id` | 0.00% | 99,441 | **Primary Key Candidate** |
| `customer_id` | 0.00% | 99,441 | **Primary Key Candidate** |
| `order_status` | 0.00% | 8 | - |
| `order_purchase_timestamp` | 0.00% | 98,875 | Min: 2016-09-04 | Max: 2018-10-17 |
| `order_approved_at` | 0.16% | 90,733 | Min: 2016-09-15 | Max: 2018-09-03 |
| `order_delivered_carrier_date` | 1.79% | 81,018 | Min: 2016-10-08 | Max: 2018-09-11 |
| `order_delivered_customer_date` | 2.98% | 95,664 | Min: 2016-10-11 | Max: 2018-10-17 |
| `order_estimated_delivery_date` | 0.00% | 459 | Min: 2016-09-30 | Max: 2018-11-12 |

### Pengecekan Duplikat Persis (Exact Duplicate)

* **Jumlah Baris Duplikat:** 0 baris

---

## Tabel: olist_order_items_dataset.csv
* **Total Baris:** 112,650

### Statistik Kolom

| Nama Kolom | % Null | Jumlah Unik | Keterangan / Rentang Tanggal |
| :--- | :--- | :--- | :--- |
| `order_id` | 0.00% | 98,666 | - |
| `order_item_id` | 0.00% | 21 | - |
| `product_id` | 0.00% | 32,951 | - |
| `seller_id` | 0.00% | 3,095 | - |
| `shipping_limit_date` | 0.00% | 93,318 | Min: 2016-09-19 | Max: 2020-04-09 |
| `price` | 0.00% | 5,968 | - |
| `freight_value` | 0.00% | 6,999 | - |

### Pengecekan Duplikat Persis (Exact Duplicate)

* **Jumlah Baris Duplikat:** 0 baris

---

## Tabel: olist_order_payments_dataset.csv
* **Total Baris:** 103,886

### Statistik Kolom

| Nama Kolom | % Null | Jumlah Unik | Keterangan / Rentang Tanggal |
| :--- | :--- | :--- | :--- |
| `order_id` | 0.00% | 99,440 | - |
| `payment_sequential` | 0.00% | 29 | - |
| `payment_type` | 0.00% | 5 | - |
| `payment_installments` | 0.00% | 24 | - |
| `payment_value` | 0.00% | 29,077 | - |

### Pengecekan Duplikat Persis (Exact Duplicate)

* **Jumlah Baris Duplikat:** 0 baris

---

## Tabel: olist_order_reviews_dataset.csv
* **Total Baris:** 99,224

### Statistik Kolom

| Nama Kolom | % Null | Jumlah Unik | Keterangan / Rentang Tanggal |
| :--- | :--- | :--- | :--- |
| `review_id` | 0.00% | 98,410 | - |
| `order_id` | 0.00% | 98,673 | - |
| `review_score` | 0.00% | 5 | - |
| `review_comment_title` | 88.34% | 4,527 | Ada 87,656 data kosong |
| `review_comment_message` | 58.70% | 36,159 | Ada 58,247 data kosong |
| `review_creation_date` | 0.00% | 636 | Min: 2016-10-02 | Max: 2018-08-31 |
| `review_answer_timestamp` | 0.00% | 98,248 | Min: 2016-10-07 | Max: 2018-10-29 |

### Pengecekan Duplikat Persis (Exact Duplicate)

* **Jumlah Baris Duplikat:** 0 baris

---

## Tabel: olist_products_dataset.csv
* **Total Baris:** 32,951

### Statistik Kolom

| Nama Kolom | % Null | Jumlah Unik | Keterangan / Rentang Tanggal |
| :--- | :--- | :--- | :--- |
| `product_id` | 0.00% | 32,951 | **Primary Key Candidate** |
| `product_category_name` | 1.85% | 73 | Ada 610 data kosong |
| `product_name_lenght` | 1.85% | 66 | Ada 610 data kosong |
| `product_description_lenght` | 1.85% | 2,960 | Ada 610 data kosong |
| `product_photos_qty` | 1.85% | 19 | Ada 610 data kosong |
| `product_weight_g` | 0.01% | 2,204 | Ada 2 data kosong |
| `product_length_cm` | 0.01% | 99 | Ada 2 data kosong |
| `product_height_cm` | 0.01% | 102 | Ada 2 data kosong |
| `product_width_cm` | 0.01% | 95 | Ada 2 data kosong |

### Pengecekan Duplikat Persis (Exact Duplicate)

* **Jumlah Baris Duplikat:** 0 baris

---

## Tabel: olist_sellers_dataset.csv
* **Total Baris:** 3,095

### Statistik Kolom

| Nama Kolom | % Null | Jumlah Unik | Keterangan / Rentang Tanggal |
| :--- | :--- | :--- | :--- |
| `seller_id` | 0.00% | 3,095 | **Primary Key Candidate** |
| `seller_zip_code_prefix` | 0.00% | 2,246 | - |
| `seller_city` | 0.00% | 611 | - |
| `seller_state` | 0.00% | 23 | - |

### Pengecekan Duplikat Persis (Exact Duplicate)

* **Jumlah Baris Duplikat:** 0 baris

---

## Tabel: product_category_name_translation.csv
* **Total Baris:** 71

### Statistik Kolom

| Nama Kolom | % Null | Jumlah Unik | Keterangan / Rentang Tanggal |
| :--- | :--- | :--- | :--- |
| `product_category_name` | 0.00% | 71 | **Primary Key Candidate** |
| `product_category_name_english` | 0.00% | 71 | **Primary Key Candidate** |

### Pengecekan Duplikat Persis (Exact Duplicate)

* **Jumlah Baris Duplikat:** 0 baris