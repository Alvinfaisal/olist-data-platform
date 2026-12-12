	# DATA_CONTRACT — Olist Data Platform (nama: Moch Alvin Faisal)

Sumber: Brazilian E-Commerce Public Dataset by Olist (Kaggle, versi 1), diunduh 2026, `scripts/check_dataset.py` lulus pada 2026-10-20.
Semua stempel waktu: waktu lokal Brasil tanpa zona. Mata uang: BRL. Kode pos: **teks 5 digit** di semua tabel.
    
## 1. Tabel

### customers — `olist_customers_dataset.csv`

| Kolom | Tipe target | Null? | Catatan |
|---|---|---|---|
| customer_id | text | tidak | primary key , unik (dibuktikan: nunique=99.441 dari 99.441 baris) |
| customer_unique_id | text | tidak | ID asli pelanggan ("orang") |
| customer_zip_code_prefix | text | tidak | Wajib text agar nol di depan tidak terpotong |
| customer_city | text | tidak | Nama kota asal pelanggan |
| customer_state | text | tidak | Kode negara bagian asal pelanggan |

Baris diharapkan: 99.441. Natural key: `customer_unique_id`. Primary key: `customer_id`  ✅ 

### orders — `olist_orders_dataset.csv`

| Kolom | Tipe target | Null? | Catatan |
|---|---|---|---|
| order_id | text | tidak | Primary alami, unik (dibuktikan: nunique=99.441 dari 99.441 baris) |
| customer_id | text | tidak | FK ke tabel customers (menunjuk ke transaksi spesifik) |
| order_status | text | tidak | nilai: delivered, shipped, canceled, invoiced, processing, approved, unavailable, created |
| order_purchase_timestamp | timestamp | tidak | Waktu pelanggan melakukan pemesanan |
| order_approved_at | timestamp | ya | Waktu pembayaran disetujui |
| order_delivered_carrier_date | timestamp | ya | Waktu paket diserahkan ke kurir |
| order_delivered_customer_date | timestamp | ya | Waktu paket sampai di tangan pembeli |
| order_estimated_delivery_date | timestamp | tidak | Estimasi waktu pengiriman dari sistem |

Baris diharapkan: 99.441. Primary key: `order_id`. ✅

### order_items — `olist_order_items_dataset.csv`

| Kolom | Tipe target | Null? | Catatan |
|---|---|---|---|
| order_id | text | tidak | Bagian dari kunci komposit, FK ke tabel orders |
| order_item_id | integer | tidak | Nomor urut item di dalam satu pesanan |
| product_id | text | tidak | FK ke tabel products |
| seller_id | text | tidak | FK ke tabel sellers |
| shipping_limit_date | timestamp | tidak | Batas waktu seller menyerahkan barang ke kurir |
| price | numeric | tidak | Harga barang per item |
| freight_value | numeric | tidak | Nilai ongkos kirim barang |

Baris diharapkan: 112.650. Composite key: `order_id` + `order_item_id`. ✅🔑

### order_payments — `olist_order_payments_dataset.csv`

| Kolom | Tipe target | Null? | Catatan |
|---|---|---|---|
| order_id | text | tidak | FK ke tabel orders |
| payment_sequential | integer | tidak | Nomor urut metode pembayaran yang digunakan |
| payment_type | text | tidak | Jenis pembayaran (credit_card, boleto, voucher, debit_card) |
| payment_installments | integer | tidak | Jumlah cicilan pembayaran |
| payment_value | numeric | tidak | Total nominal uang yang dibayarkan |

Baris diharapkan: 103.886. Composite key: `order_id` + `payment_sequential`. ✅🔑

### order_reviews — `olist_order_reviews_dataset.csv`

| Kolom | Tipe target | Null? | Catatan |
|---|---|---|---|
| review_id | text | tidak | ID ulasan, tidak unik mutlak karena entri kembar |
| order_id | text | tidak | FK ke tabel orders |
| review_score | integer | tidak | Skor ulasan skala 1 sampai 5 |
| review_comment_title | text | ya | Judul komentar ulasan (banyak yang kosong) |
| review_comment_message | text | ya | Pesan komentar isi ulasan konsumen |
| review_creation_date | timestamp | tidak | Waktu survei ulasan dikirim ke pembeli |
| review_answer_timestamp | timestamp | tidak | Waktu pembeli mengisi survei ulasan |

Baris diharapkan: 99.224. Composite key: `order_id` + `review_id`. ✅🔑

### products — `olist_products_dataset.csv`

| Kolom | Tipe target | Null? | Catatan |
|---|---|---|---|
| product_id | text | tidak | Primary key, unik (dibuktikan: nunique=32.951 dari 32.951 baris) |
| product_category_name | text | ya | Nama kategori produk dalam bahasa Portugis |
| product_name_lenght | integer | ya | Panjang karakter nama produk |
| product_description_lenght | integer | ya | Panjang karakter deskripsi produk |
| product_photos_qty | integer | ya | Jumlah foto produk yang dipajang |
| product_weight_g | integer | ya | Berat produk dalam satuan gram |
| product_length_cm | integer | ya | Panjang produk dalam satuan centimeter |
| product_height_cm | integer | ya | Tinggi produk dalam satuan centimeter |
| product_width_cm | integer | ya | Lebar produk dalam satuan centimeter |

Baris diharapkan: 32.951. Primary key: `product_id`. ✅

### sellers — `olist_sellers_dataset.csv`

| Kolom | Tipe target | Null? | Catatan |
|---|---|---|---|
| seller_id | text | tidak | Primary key, unik (dibuktikan: nunique=3.095 dari 3.095 baris) |
| seller_zip_code_prefix | text | tidak | Wajib text agar nol di depan tidak terpotong |
| seller_city | text | tidak | Kota asal penjual |
| seller_state | text | tidak | Negara bagian asal penjual |

Baris diharapkan: 3.095. Primary key: `seller_id`.  ✅

### geolocation — `olist_geolocation_dataset.csv`

| Kolom | Tipe target | Null? | Catatan |
|---|---|---|---|
| geolocation_zip_code_prefix | text | tidak | Kode pos wilayah geolokasi (wajib string) |
| geolocation_lat | numeric | tidak | Koordinat garis lintang (latitude) |
| geolocation_lng | numeric | tidak | Koordinat garis bujur (longitude) |
| geolocation_city | text | tidak | Nama kota wilayah koordinat |
| geolocation_state | text | tidak | Negara bagian koordinat |

Baris diharapkan: 1.000.163. Combinasi kolom: (`zip_code_prefix` + `lat` + `lng`) ✅

### product_category_name_translation — `product_category_name_translation.csv`

| Kolom | Tipe target | Null? | Catatan |
|---|---|---|---|
| product_category_name | text | tidak | Primary key, nama kategori dalam bahasa Portugis |
| product_category_name_english | text | tidak | Nama terjemahan kategori dalam bahasa Inggris |

Baris diharapkan: 71. Primary key: `product_category_name`. ✅

---

## 2. Temuan "kotor" dan keputusannya


| No | Tabel | Temuan | Angka | Keputusan | Diterapka di |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | customers | dua jenis ID pelanggan dengan makna yang berbeda (`customer_id` dan `customer_unique_id`) | `customer_id`: 99.441 unik, `customer_unique_id`: 96.096 unik | Pertahankan keduanya di Silver, namun kunci customer_unique_id sebagai kunci utama di tabel dimensi. | T4 `dim_customer`  |
| 2 | order_reviews | kunci tidak unik ditabel reviews (review_id & order_id) | `review_id`: 98.410 / `order_id`: 98,673 | Buat composite key baru dari gabungan `review_id` + `order_id` | T2 `silver_order_reviews` |
| `3` | customers, sellers, geolocation | Kolom kode pos kehilangan angka nol di depan (leading zero) akibat salah baca tipe data numeric. | Ditemukan pada kolom zip_code_prefix di tiga tabel tersebut. | Transformasikan kolom menggunakan .str.zfill(5) agar panjang karakter tetap 5 digit baku. | T2 silver layer |
| 4 | geolocation | Koordinat spasial ekstrem yang lokasinya berada di luar wilayah negara Brasil (outlier wilayah). | 42 Baris outlier 0.0042%| Karantina atau drop baris data koordinat yang terbukti melompat ke luar batas negara Brasil. | T2 `silver_geolocation` |
| 5 | orders, order_items | order tidak punya item | 775 baris | karantina | T2 `silver_orders`  |
| 6 | orders, order_payment | order tanpa bayar, Payment Rp 0 | 1 baris | karantina | T2 `silver_orders`  |
| 7 | orders | Tanggal pengiriman kurir kosong padahal status delivered | 2 baris (0.002%) | Karantina | T2 `silver_orders` |
| `8` | orders | Tanggal barang diterima konsumen lebih awal dibanding tanggal kurir jalan  | Perlu di-profile menggunakan kondisi logika: customer_date < carrier_date| Karantina record yang garis waktunya terbalik karena secara fisik mustahil terjadi | T2 `silver_orders`  |
| 9 | order_items, order_payments | Total nilai belanja (price + freight_value) tidak klop dengan nilai total pembayaran. | Ditemukan selisih finansial lintas tabel dengan banyak penyebab. | Lakukan rekonsiliasi data dan buat kolom penanda (flagging anomaly) di tabel fakta Gold. | T4 `fact_orders`  |
| 10 | orders| Pemotongan data (data truncation) di mana bulan pertama dan terakhir hanya berisi sedikit order. | Terlihat pada batas bawah Min: 2016-09-04 dan Max: 2018-10-17. | Biarkan data lewat ke Silver, namun berikan catatan penafian (disclaimer) tren untuk tim analis. | T5 `mart_dashboard`  |
| 11 | product_category_name_translation | Ada hidden byte berupa karakter BOM di awal file yang membuat proses join kategori gagal. | Terdeteksi di baris pertama file translasi nama kategori produk.| Paksa pembacaan file mentah menggunakan opsi parameter encoding='utf-8-sig' sejak awal. | T1 `bronze_ingestion`  |
| 12 | order_reviews | kolom `review_comment_title` kosong | 87.656 baris (88.34%) | Fallback: berikan nilai default "No title"| T2 `silver_order_reviews` |
| 13| order_reviews | kolom `review_comment_message` kosong | 58.247 (58.70%) | Fallback: berikan nilai default "No text" | T2 `silver_order_reviews`  |
| 14 | geolocation| terdapat baris duplikat yang sama persis | 261831 baris (26.17%) | Karantina: Drop  | T2 `silver_geolocation` |
| 15 | orders | kolom `order_approved_at` ada yang null tapi order_status delivered |  160 baris (0.16%)| Fallback: berikan nilai dari kolom `order_purchase_timestam`  | T2 `silver_orders`  |


## 3. Aturan kualitas (gate silver)

| Tabel | Aturan | Jenis (hard/soft) | Tindakan | Ambang |
|---|---|---|---|---|
| orders | check_delivered_date | hard | Karantina baris | 2% |
| finance | check_fatal_financial_diff| hard | Karantina baris | 2% |
| customers | zip_code_must_be_text | hard | Pipeline FAIL jika int | 0% |
| reviews | review_comment_msg_fallback| soft | Isi default text | 100% |

Ambang karantina per tabel: **2%** — alasan: Menoleransi anomali minor akibat kesalahan operasional atau kegagalan sinkronisasi aplikasi kasir secara wajar di ekosistem e-commerce tanpa perlu mematikan pipa data utama perusahaan [T2].

---

## 4. Keputusan pemodelan yang mengikuti dari kontrak ini

- grain `dim_customer` = Berdasarkan `customer_unique_id` untuk mengonsolidasikan seluruh riwayat perilaku belanja pelanggan berulang [T0].
- kebijakan `fact_review` = Memilih data ulasan dengan stempel waktu terbaru (`review_answer_timestamp`) jika satu `order_id` memiliki entri ganda ulasan [T0].
- `is_late` = Flag boolean aktif di mana nilai bernilai True jika `order_delivered_customer_date` > `order_estimated_delivery_date` [T0].
- bulan lengkap = Agregasi dan analisis performa penjualan hanya dihitung dari bulan transaksi yang memiliki siklus tanggal utuh dari tanggal 1 sampai akhir bulan [T0].
