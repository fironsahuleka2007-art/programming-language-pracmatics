# Rancangan DSL: Database Schema & Relation Validator DSL

**Mata Kuliah:** Programming Language Pragmatics Praktik  
**Kelas:** 2D — D4 Teknik Informatika, Politeknik Negeri Bandung  
**Folder Proyek:** `dsl-projects/kelas-2D/db-schema-validator/`  
**Anggota Kelompok:**
1. `Firon Fariz Sahuleka` `[251524101]`
2. `Raza Mulki Firdaus` `[251524120]`

---

## 1. Latar Belakang dan Tujuan Pengembangan DSL

### 1.1 Latar Belakang
Pada tahap perancangan sistem perangkat lunak, kesalahan desain skema basis data relasional—seperti tabel tanpa *primary key*, *foreign key* yang merujuk ke kolom non-unik, ketidakcocokan tipe data antar-relasi, konflik *constraint*, hingga siklus dependensi antar-tabel—sering baru terdeteksi ketika skrip migrasi dijalankan pada DBMS. Penemuan kesalahan yang terlambat menyebabkan biaya perbaikan meningkat dan berisiko merusak konsistensi data.

Meskipun setiap DBMS (seperti PostgreSQL, MySQL, atau SQL Server) memiliki dialek DDL (*Data Definition Language*) masing-masing, belum tersedia bahasa ringkas yang netral terhadap DBMS untuk memvalidasi kaidah teoretis perancangan basis data secara statis sebelum implementasi. Oleh karena itu, dikembangkan sebuah **Domain-Specific Language (DSL)** deklaratif bernama **Database Schema & Relation Validator DSL**.

### 1.2 Tujuan
1. Menyediakan bahasa deklaratif yang ringkas dan mudah dibaca untuk mendefinisikan struktur skema basis data relasional (tabel, kolom, tipe data, kunci, dan *constraint*).
2. Melakukan validasi otomatis terhadap kebenaran sintaks (*syntactic analysis*) menggunakan **Python** dan **Lark**.
3. Melakukan validasi mendalam terhadap integritas skema, relasi antar-tabel, konsistensi penamaan, dan indikasi awal normalisasi (*semantic analysis*) sebelum skema diimplementasikan ke DBMS nyata.

### 1.3 Pembeda dengan Topik SQL Query Validation
DSL ini berfokus secara eksklusif pada **ranah desain dan struktur skema (DDL)** beserta hubungan antar-tabel, **bukan** pada validasi *query* manipulasi atau pengambilan data (DML seperti `SELECT`, `INSERT`, `UPDATE`, `DELETE`, `WHERE`, atau `JOIN`).

---

## 2. Praktik / Standar Acuan dan Argumentasi Pemilihan

### 2.1 Sumber Acuan yang Digunakan
Penyusunan *grammar* dan aturan validasi (*rules*) DSL ini merujuk pada sumber akademik dan standar industri yang dapat diverifikasi sebagai berikut:

1. **Model Relasional & Integritas Data (Silberschatz, Korth, & Sudarshan — *Database System Concepts*; Elmasri & Navathe — *Fundamentals of Database Systems*; E.F. Codd, 1970)**  
   Menjadi landasan teoretis utama untuk *Entity Integrity*, *Referential Integrity*, *Domain Constraint*, konsep *Candidate Key* (`PRIMARY KEY` dan `UNIQUE`), serta prinsip dasar *First Normal Form (1NF)* terkait penghindaran *repeating groups*.
2. **Standar ISO/IEC 9075 (SQL — Data Definition Language)**  
   Menjadi acuan struktur sintaksis deklarasi tipe data dasar (`INT`, `VARCHAR`, `DECIMAL`, dll.), *column-level* vs *table-level constraint*, serta klausa aksi referensial (`ON DELETE` / `ON UPDATE` dengan `CASCADE`, `RESTRICT`, `SET NULL`, `NO ACTION`).
3. **Konvensi Penamaan Basis Data Relasional (SQL / PostgreSQL Style Conventions)**  
   Menjadi acuan praktik terbaik (*best practice*) untuk konsistensi penamaan pengenal (*identifier*) menggunakan `snake_case` huruf kecil agar aman dari masalah *case-sensitivity* lintas DBMS.

### 2.2 Argumentasi Logis Pemilihan Acuan
* **Relevan dan netral DBMS:** Prinsip model relasional dan ISO SQL berlaku universal di hampir seluruh RDBMS modern (PostgreSQL, MySQL/MariaDB, Oracle, SQL Server), sehingga DSL tidak terikat pada keunikan satu vendor tertentu.
* **Terukur secara statis:** Seluruh ketentuan integritas (kunci primer, kecocokan tipe data FK, konflik *constraint*, hingga graf ketergantungan tabel) dapat direpresentasikan secara formal menjadi aturan *grammar* dan *semantic analysis* yang deterministik.
* **Berjenjang sesuai tingkat risiko:** Mengacu pada praktik *linter* basis data, pelanggaran integritas struktural diklasifikasikan sebagai **ERROR** (skema tidak valid), sedangkan pelanggaran konvensi penamaan atau indikasi awal desain kurang ideal diklasifikasikan sebagai **WARNING** atau **INFO**.

### 2.3 Prinsip Acuan dan Batasan Ruang Lingkup

#### Prinsip yang Dicakup (In-Scope)
* **Uniqueness Struktur:** Nama tabel unik dalam satu skema; nama kolom unik dalam satu tabel.
* **Entity Integrity:** Setiap tabel wajib memiliki tepat satu definisi *Primary Key* (tunggal maupun *composite*), dan kolom PK tidak boleh bernilai `NULL`.
* **Domain Constraint:** Validitas tipe data, parameter ukuran/presisi (`VARCHAR(n)`, `DECIMAL(p, s)`), serta kecocokan tipe nilai `DEFAULT`.
* **Referential Integrity:** Validitas tabel/kolom tujuan *Foreign Key*, syarat kolom tujuan berupa *candidate key* (`PK`/`UNIQUE`), kesesuaian jumlah dan tipe data kolom (termasuk *composite FK*), serta keamanan aksi `ON DELETE/UPDATE SET NULL` terhadap kolom `NOT NULL`.
* **Dependensi Relasi:** Deteksi siklus ketergantungan antar-tabel (*circular dependency*) dengan membedakan *self-referencing FK* yang sah secara desain.
* **Praktik Penamaan & Indikasi Awal 1NF:** Konsistensi `snake_case` serta peringatan heuristik terhadap pola kolom *repeating groups* (misalnya `phone1`, `phone2`).

#### Batasan Ruang Lingkup (Out-of-Scope)
* **Normalisasi 2NF, 3NF, dan BCNF penuh:** Sengaja tidak dimasukkan ke ruang lingkup karena verifikasi bentuk normal lanjutan membutuhkan informasi *functional dependencies* semantik antar-atribut bisnis yang tidak tercermin hanya dari deklarasi DDL tabel.
* **Fitur DDL lanjutan & DML:** Pernyataan `ALTER TABLE`, `DROP`, `CREATE INDEX`, `VIEW`, `TRIGGER`, ekspresi `CHECK` arbitrer, serta query DML (`SELECT`, `INSERT`, `UPDATE`, `DELETE`) berada di luar ruang lingkup DSL ini.

---

## 3. Keterkaitan Standar Acuan dengan Grammar dan Rules

Tabel berikut memetakan secara eksplisit hubungan antara setiap ketentuan acuan, representasinya pada sintaks (`grammar.lark`), dan implementasi validasinya pada *semantic analysis* (`main.py`).

| Kode | Acuan & Prinsip | Representasi di `grammar.lark` (Sintaks) | Aturan Validasi di `main.py` (Semantik) | Level |
| :--- | :--- | :--- | :--- | :---: |
| **R1** | Model Relasional — *Structural Uniqueness* | `table_def` mewajibkan minimal satu anggota (`member_def+`). | Menolak nama tabel duplikat, tabel tanpa satupun definisi kolom, dan nama kolom duplikat dalam tabel yang sama. | `ERROR` |
| **R2** | Model Relasional — *Entity Integrity* | Mendukung `PRIMARY KEY` di `col_constraint` dan `PRIMARY KEY (ident_list);` di `table_constraint`. | Mewajibkan tepat satu definisi PK per tabel; menolak kolom PK yang diberi `NULL` eksplisit atau `DEFAULT NULL`; memastikan seluruh kolom pada *composite PK* telah dideklarasikan. | `ERROR` |
| **R3** | ISO SQL & Model Relasional — *Domain Constraint* | Membatasi `base_type`, format `type_args` (`(n)` atau `(p, s)`), dan nilai `DEFAULT literal`. | Memastikan `VARCHAR(n)` memiliki `n > 0`; `DECIMAL(p, s)` memiliki `p > 0` dan `0 <= s <= p`; menolak `type_args` pada tipe tanpa ukuran (`INT`, `TEXT`, `BOOLEAN`, `DATE`, `TIMESTAMP`, `UUID`); memverifikasi tipe literal `DEFAULT` sesuai tipe data kolom. | `ERROR` |
| **R4** | Model Relasional — *Referential Integrity (Eksistensi Target)* | Mendukung `REFERENCES tbl(col)` (*inline*) dan `FOREIGN KEY (cols) REFERENCES tbl(cols);` (*table-level*). | Memastikan kolom sumber FK ada di tabel asal, tabel target ada, seluruh kolom target ada, dan jumlah kolom FK sama persis dengan jumlah kolom target. | `ERROR` |
| **R5** | Model Relasional — *Referential Integrity (Candidate Key)* | Menampung deklarasi `PRIMARY KEY` dan `UNIQUE` baik di level kolom maupun tabel. | Memastikan himpunan kolom target FK merupakan `PRIMARY KEY` atau grup `UNIQUE` yang cocok persis di tabel target (bukan kolom biasa atau sebagian kolom *composite key*). | `ERROR` |
| **R6** | ISO SQL — *Type Compatibility pada Relasi* | Menyimpan token `base_type` dan `type_args` pada setiap `column_def`. | Menolak FK jika tipe dasar kolom sumber dan target berbeda (mis. `INT` ke `UUID`); memberi `WARNING` jika tipe dasar sama tetapi ukuran berbeda (mis. `VARCHAR(50)` ke `VARCHAR(100)`). | `ERROR` / `WARNING` |
| **R7** | Desain Basis Data — *Acyclic Dependency & Referential Action* | Menampung klausa `on_action` (`ON DELETE`/`ON UPDATE` dengan `CASCADE`, `RESTRICT`, `SET NULL`, `NO ACTION`). | Membangun *directed graph* antar-tabel dan menjalankan DFS 3-warna. Siklus multi-tabel (`A → B → A`) dilaporkan sebagai `ERROR`. *Self-referencing FK* (`A → A`) dilaporkan sebagai `INFO` karena sah untuk struktur hierarki. Selain itu, menolak `SET NULL` pada kolom FK yang memiliki `NOT NULL`. | `ERROR` / `INFO` |
| **R8** | Konvensi Penamaan SQL — *Naming Consistency* | Token `IDENT` mengizinkan huruf, angka, dan garis bawah (`[a-zA-Z_][a-zA-Z0-9_]*`). | Memeriksa apakah seluruh nama tabel dan kolom mematuhi pola `snake_case` huruf kecil (`^[a-z][a-z0-9_]*$`), serta memperingatkan gaya penamaan campuran (mis. `userId` bersamaan dengan `created_at`). | `WARNING` |
| **R9** | ISO SQL — *Constraint Consistency* | `col_constraint*` mengizinkan rangkaian beberapa *constraint* pada satu kolom. | Menolak kontradiksi `NOT NULL` + `NULL` atau `NOT NULL` + `DEFAULT NULL`; memberi `WARNING` jika `UNIQUE` dipasang ulang pada kolom PK tunggal yang secara implisit sudah unik. | `ERROR` / `WARNING` |
| **R10** | Normalisasi (Codd) — *Indikasi Awal 1NF (Repeating Groups)* | Tidak mengubah grammar (dianalisis dari daftar nama kolom tiap tabel). | Mendeteksi pola nama kolom berakhiran angka berurutan dalam satu tabel (mis. `phone1`, `phone2` atau `hobi_1`, `hobi_2`) sebagai indikasi potensi pelanggaran *First Normal Form (1NF)*. | `WARNING` |

---

## 4. Rancangan Sintaks dan Grammar DSL

### 4.1 Contoh Input DSL Valid
```sql
-- Contoh skema e-commerce sederhana yang memenuhi aturan R1-R10
table users {
    id INT PRIMARY KEY;
    username VARCHAR(50) NOT NULL UNIQUE;
    email VARCHAR(100) NOT NULL UNIQUE;
    is_active BOOLEAN NOT NULL DEFAULT TRUE;
}

table products {
    id INT PRIMARY KEY;
    sku VARCHAR(30) NOT NULL UNIQUE;
    price DECIMAL(12, 2) NOT NULL DEFAULT 0.00;
}

table orders {
    id INT PRIMARY KEY;
    user_id INT NOT NULL REFERENCES users(id) ON DELETE RESTRICT;
    status VARCHAR(20) NOT NULL DEFAULT 'pending';
}

table order_items {
    order_id INT NOT NULL;
    product_id INT NOT NULL;
    qty INT NOT NULL DEFAULT 1;
    PRIMARY KEY (order_id, product_id);
    FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE;
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE RESTRICT;
}
```

### 4.2 Spesifikasi Grammar (`grammar.lark`)
Grammar dirancang agar kompatibel dengan algoritma *parsing* **LALR(1)** di Lark, *case-insensitive* pada kata kunci (menggunakan akhiran `i`), serta menetapkan prioritas rendah (`.0`) pada token `IDENT` untuk mencegah konflik dengan kata kunci bahasa.

```lark
start: table_def+

table_def: "table"i IDENT "{" member_def+ "}"

member_def: column_def
          | table_constraint

column_def: IDENT data_type col_constraint* ";"

data_type: base_type type_args?

!base_type: "INT"i | "BIGINT"i | "VARCHAR"i | "TEXT"i | "DECIMAL"i
          | "BOOLEAN"i | "DATE"i | "TIMESTAMP"i | "UUID"i

type_args: "(" INT_LIT ("," INT_LIT)? ")"

col_constraint: "PRIMARY"i "KEY"i                                  -> pk_col
              | "NOT"i "NULL"i                                     -> not_null_col
              | "NULL"i                                            -> null_col
              | "UNIQUE"i                                          -> unique_col
              | "DEFAULT"i literal                                 -> default_col
              | "REFERENCES"i IDENT "(" IDENT ")" on_action*       -> ref_col

table_constraint: "PRIMARY"i "KEY"i "(" ident_list ")" ";"         -> pk_table
                | "UNIQUE"i "(" ident_list ")" ";"                 -> unique_table
                | "FOREIGN"i "KEY"i "(" ident_list ")" "REFERENCES"i IDENT "(" ident_list ")" on_action* ";" -> fk_table

on_action: "ON"i on_event action_type
!on_event: "DELETE"i | "UPDATE"i
!action_type: "CASCADE"i | "RESTRICT"i | "SET"i "NULL"i | "NO"i "ACTION"i

ident_list: IDENT ("," IDENT)*

!literal: STRING_LIT
        | sign_num
        | "TRUE"i
        | "FALSE"i
        | "NULL"i

sign_num: SIGN? FLOAT_LIT
        | SIGN? INT_LIT

SIGN: /[+-]/
IDENT.0: /[a-zA-Z_][a-zA-Z0-9_]*/
FLOAT_LIT: /[0-9]+\.[0-9]+/
INT_LIT: /[0-9]+/
STRING_LIT: /'[^']*'/ | /"[^"]*"/

COMMENT: /--[^\n]*/ | /\/\/[^\n]*/
%ignore COMMENT
%import common.WS
%ignore WS
```

### 4.3 Penjelasan Struktur Grammar
* **Struktur Blok (`table_def`):** Satu berkas DSL terdiri atas satu atau lebih blok `table <nama> { ... }`. Di dalam blok terdapat campuran definisi kolom (`column_def`) dan *constraint* tingkat tabel (`table_constraint`), masing-masing diakhiri tanda `;`.
* **Tipe Data (`data_type`):** Mendukung 9 tipe data umum basis data relasional beserta argumen opsional 1 parameter `(n)` atau 2 parameter `(p, s)`.
* **Komentar dan Spasi:** Mendukung komentar satu baris gaya SQL (`-- ...`) maupun gaya C/Java (`// ...`) yang diabaikan pada tahap *lexing*.
* **Pelestarian Nilai (`!`):** Aturan `!base_type`, `!on_event`, `!action_type`, dan `!literal` diberi tanda seru agar token *keyword* tetap dipertahankan pada *parse tree* untuk kebutuhan *semantic analysis*.

---

## 5. Rancangan Implementasi dan Semantic Analysis

### 5.1 Arsitektur Pemrosesan (`main.py`)
Implementasi menggunakan **Python 3** dan pustaka **Lark** dengan alur 4 tahap:

```text
[File / Teks DSL]
       │
       ▼
1. Lark Parser (parser="lalr", propagate_positions=True)
   └─ Jika gagal → tangkap UnexpectedInput, tampilkan baris, kolom, & konteks error
       │
       ▼
2. SchemaBuilder (lark.Transformer)
   └─ Mengonversi parse tree menjadi model data terstruktur:
      Schema -> Table -> Column, PrimaryKey, UniqueGroup, ForeignKey (beserta nomor baris)
       │
       ▼
3. SemanticAnalyzer (Pass Validasi R1–R10)
   ├─ Pass 1: Struktur Tabel, PK, & Konflik Constraint (R1, R2, R9)
   ├─ Pass 2: Validitas Domain Tipe Data & Nilai Default (R3)
   ├─ Pass 3: Integritas Referensial, Candidate Key, Tipe FK, & SET NULL (R4, R5, R6, R7b)
   ├─ Pass 4: Deteksi Siklus Relasi dengan Graf DFS 3-Warna (R7a)
   └─ Pass 5: Konvensi Penamaan & Heuristik 1NF (R8, R10)
       │
       ▼
4. Reporter / CLI Output
   └─ Menampilkan daftar [ERROR], [WARNING], [INFO] beserta nomor baris
      dan status akhir: VALID / VALID WITH WARNINGS / INVALID
```

### 5.2 Catatan Teknis Semantic Analysis
* **Composite Key Matching (R4–R5):** Pencocokan *composite foreign key* dilakukan dengan membandingkan *tuple* kolom tujuan terhadap *set* kolom *Primary Key* maupun setiap grup `UNIQUE` pada tabel target, sekaligus memvalidasi tipe data setiap pasangan kolom sesuai urutannya.
* **Deteksi Siklus Relasi (R7):** Setiap relasi FK membentuk sisi berarah `tabel_asal -> tabel_target`. Jika `tabel_asal == tabel_target`, relasi dicatat terpisah sebagai *self-reference* (`INFO`) dan tidak dimasukkan sebagai pelanggaran siklus. Pada sisi antar-tabel berbeda, algoritma DFS 3-warna (`UNVISITED`, `VISITING`, `VISITED`) mendeteksi *back-edge* untuk melaporkan jalur siklus lengkap (mis. `orders -> shipments -> orders`).

---

## 6. Rencana Pengujian dan Status Progres

### 6.1 Rencana Kasus Uji
Rincian lengkap *test cases* valid, tidak valid (sintaks & semantik), dan *edge cases* didokumentasikan pada file `test_cases/test_cases.md`, mencakup:
* **TC-01 (Valid):** Skema multi-tabel lengkap termasuk *composite PK* dan *composite FK*.
* **TC-02 (Invalid — Sintaks):** Kehilangan titik koma `;`, kurung kurawal tidak seimbang, atau tipe data tidak dikenal.
* **TC-03 (Invalid — R1 & R2):** Nama tabel/kolom duplikat, tabel tanpa PK, PK ganda, dan kolom PK bertanda `NULL`.
* **TC-04 (Invalid — R3 & R9):** `VARCHAR(0)`, `DECIMAL(2, 5)`, tipe `DEFAULT` salah, konflik `NOT NULL NULL`, serta `ON DELETE SET NULL` pada kolom `NOT NULL`.
* **TC-05 (Invalid — R4, R5, R6):** FK ke tabel/kolom fiktif, FK ke kolom non-unique, jumlah kolom *composite FK* tidak cocok, dan tipe data FK tidak kompatibel.
* **TC-06 (Invalid vs Edge Case — R7):** Siklus `table_a -> table_b -> table_a` (`ERROR`) dibandingkan *self-reference* `employees.manager_id -> employees.id` (`INFO`).
* **TC-07 (Valid with Warnings — R8 & R10):** Penamaan *camelCase* campuran dan pola kolom *repeating groups* (`telp1`, `telp2`, `telp3`).

### 6.2 Status Progres Pengembangan
* [x] Penentuan topik dan ruang lingkup DSL
* [x] Identifikasi standar acuan dan pemetaan ke *grammar* serta *rules* (R1–R10)
* [x] Perancangan draf awal `grammar.lark`
* [ ] Implementasi `SchemaBuilder` dan *Semantic Analyzer* MVP (R1–R6, R9) di `main.py`
* [ ] Implementasi fitur lanjutan (R7, R8, R10) dan antarmuka CLI
* [ ] Eksekusi seluruh *test cases* dan pencatatan hasil aktual pengujian

### 6.3 Hasil Pengujian
*(Akan dilengkapi setelah implementasi `main.py` dan eksekusi seluruh skenario pada `test_cases/test_cases.md` selesai dilakukan.)*

---

## 7. Daftar Pustaka

1. Codd, E. F. (1970). *A Relational Model of Data for Large Shared Data Banks*. Communications of the ACM, 13(6), 377–387.
2. Elmasri, R., & Navathe, S. B. *Fundamentals of Database Systems*. Pearson. *(Lengkapi edisi & tahun sesuai referensi perkuliahan)*
3. Silberschatz, A., Korth, H. F., & Sudarshan, S. *Database System Concepts*. McGraw-Hill. *(Lengkapi edisi & tahun sesuai referensi perkuliahan)*
4. ISO/IEC 9075 — *Information technology — Database languages — SQL*. International Organization for Standardization.
5. Lark Parser Documentation — *Lark: A Parsing Toolkit for Python*. https://lark-parser.readthedocs.io/