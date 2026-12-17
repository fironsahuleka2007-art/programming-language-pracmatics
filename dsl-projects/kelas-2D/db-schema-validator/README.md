# Database Schema & Relation Validator DSL

**Mata Kuliah:** Programming Language Pragmatics Praktik  
**Kelas:** 2D — D4 Teknik Informatika, Politeknik Negeri Bandung  
**Topik DSL:** Validasi desain skema basis data relasional (DDL) dan integritas relasi antar-tabel

## Anggota Kelompok

| No | Nama Lengkap | NIM |
| :---: | :--- | :--- |
| 1 | Firon Fariz Sahuleka | 251524101 |
| 2 | Raza Mulki Firdaus | 251524120 |

## Ringkasan Proyek

**Database Schema & Relation Validator DSL** adalah *Domain-Specific Language* (DSL) deklaratif yang netral terhadap DBMS untuk mendefinisikan struktur skema basis data relasional—meliputi `table`, kolom, tipe data, `PRIMARY KEY`, `FOREIGN KEY`, dan *constraint* (`UNIQUE`, `NOT NULL`, `NULL`, `DEFAULT`, `ON DELETE`/`ON UPDATE`).

Berbeda dari validasi *query* DML (`SELECT`, `INSERT`, `UPDATE`, `DELETE`), DSL ini memvalidasi kaidah desain skema DDL secara statis menggunakan **Python** dan **Lark** (LALR(1)) sebelum skema dijalankan pada DBMS nyata.

## Cakupan Validasi Utama (R1–R10)

- **Struktur & Entity Integrity (R1, R2):** Menolak nama tabel/kolom duplikat, tabel kosong, tabel tanpa *Primary Key*, PK ganda, atau kolom PK yang bersifat `NULL`.
- **Domain & Constraint Consistency (R3, R9):** Memvalidasi argumen tipe data (`VARCHAR(n)`, `DECIMAL(p, s)`), kecocokan nilai `DEFAULT`, serta mendeteksi konflik *constraint* (seperti `NOT NULL` + `NULL` atau `UNIQUE` redundan pada PK tunggal).
- **Referential Integrity (R4, R5, R6):** Memastikan target *Foreign Key* ada, berupa *candidate key* (`PK` atau `UNIQUE`), jumlah kolom *composite FK* cocok, dan tipe datanya kompatibel.
- **Deteksi Siklus & Aksi Referensial (R7):** Mendeteksi siklus dependensi antar-tabel menggunakan DFS 3-warna (`ERROR`), membedakan *self-referencing FK* yang sah (`INFO`), serta menolak `SET NULL` pada kolom `NOT NULL`.
- **Konvensi Penamaan & Heuristik 1NF (R8, R10):** Memberikan `WARNING` untuk penamaan di luar `snake_case` huruf kecil (atau gaya campuran) serta indikasi *repeating groups* seperti `phone1`, `phone2`.

## Struktur Folder Proyek

```text
db-schema-validator/
├── README.md
├── grammar.lark
├── main.py
├── docs/
│   └── rancangan-dsl.md
└── test_cases/
    └── test_cases.md