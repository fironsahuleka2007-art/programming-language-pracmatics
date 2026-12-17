# Rencana & Hasil Pengujian: Database Schema & Relation Validator DSL

**Mata Kuliah:** Programming Language Pragmatics Praktik  
**Kelas:** 2D - D4 Teknik Informatika, Politeknik Negeri Bandung  
**Folder Proyek:** `dsl-projects/kelas-2D/db-schema-validator/`  
**Acuan Aturan:** [`docs/rancangan-dsl.md`](../docs/rancangan-dsl.md) (Rules R1–R10)

> **Catatan Status:** Saat dokumen ini dibuat, `main.py` masih berupa prototipe *parser* awal dengan input `sample_dsl` yang di-*hardcode* (belum membaca argumen file dan belum memuat *Semantic Analyzer*). Kolom **Hasil Aktual** pada tiap skenario akan dilengkapi setelah implementasi `main.py` selesai.

---

## Ringkasan Skenario Uji

| ID | Kategori | Aturan Diuji | Ekspektasi Status | Status Aktual |
| :--- | :--- | :--- | :--- | :---: |
| **TC-01** | Valid | R1–R10 (lengkap, *composite PK/FK*) | `VALID` | ⏳ Belum diuji |
| **TC-02a** | Invalid (Sintaks) | Parser — kehilangan `;` | `SYNTAX ERROR` | ⏳ Belum diuji |
| **TC-02b** | Invalid (Sintaks) | Parser — kurung kurawal `{` tidak ditutup | `SYNTAX ERROR` | ⏳ Belum diuji |
| **TC-02c** | Invalid (Sintaks) | Parser — tipe data tidak dikenal | `SYNTAX ERROR` | ⏳ Belum diuji |
| **TC-03** | Invalid (Semantik) | R1, R2 | `INVALID` | ⏳ Belum diuji |
| **TC-04** | Invalid (Semantik) | R3, R7b, R9 | `INVALID` | ⏳ Belum diuji |
| **TC-05** | Invalid (Semantik) | R4, R5, R6 | `INVALID` | ⏳ Belum diuji |
| **TC-06a** | Invalid (Semantik) | R7a (siklus multi-tabel) | `INVALID` | ⏳ Belum diuji |
| **TC-06b** | Edge Case (Valid + Info) | R7a (*self-reference FK*) | `VALID` (dengan `INFO`) | ⏳ Belum diuji |
| **TC-07** | Valid with Warnings | R8, R10 | `VALID WITH WARNINGS` | ⏳ Belum diuji |

---

## Detail Test Cases

### TC-01 — Skema Multi-Tabel Valid (*Composite PK* & *Composite FK*)

* **Kategori:** Valid
* **Tujuan Uji:** Memastikan skema e-commerce multi-tabel yang memenuhi seluruh aturan R1–R10—termasuk *composite primary key*, *composite foreign key*, nilai `DEFAULT`, dan klausa `ON DELETE`—dinyatakan valid tanpa pesan kesalahan maupun peringatan.
* **Input DSL:**
```sql
-- Skema e-commerce valid: mencakup R1-R10, composite PK, dan composite FK
table users {
    id INT PRIMARY KEY;
    username VARCHAR(50) NOT NULL UNIQUE;
    email VARCHAR(100) NOT NULL UNIQUE;
    is_active BOOLEAN NOT NULL DEFAULT TRUE;
    created_at TIMESTAMP NOT NULL;
}

table products {
    id INT PRIMARY KEY;
    sku VARCHAR(30) NOT NULL UNIQUE;
    price DECIMAL(12, 2) NOT NULL DEFAULT 0.00;
}

table orders {
    id INT PRIMARY KEY;
    user_id INT NOT NULL REFERENCES users(id) ON DELETE RESTRICT;
    total_amount DECIMAL(12, 2) NOT NULL DEFAULT 0.00;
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

table order_item_notes {
    id INT PRIMARY KEY;
    order_id INT NOT NULL;
    product_id INT NOT NULL;
    note_text TEXT;
    FOREIGN KEY (order_id, product_id) REFERENCES order_items(order_id, product_id) ON DELETE CASCADE;
}
```
*(Catatan: `sample_dsl` pada `main.py` saat ini merupakan subset ringkas dari skema di atas.)*
* **Ekspektasi Output:**
  * Lolos tahap *parsing* dan seluruh pass *semantic analysis*.
  * Tidak ada `[ERROR]`, `[WARNING]`, maupun `[INFO]`.
  * Status akhir: **`VALID`**.
* **Hasil Aktual:** *(Akan diisi setelah implementasi `main.py` selesai.)*

---

### TC-02 — Kesalahan Sintaks (Parser Level)

Karena *parser* berhenti pada kesalahan sintaks pertama (`UnexpectedInput`), pengujian sintaks dipisah menjadi tiga sub-skenario agar masing-masing kasus terdeteksi secara terisolasi.

#### TC-02a — Kehilangan Titik Koma (`;`)
* **Tujuan Uji:** Memastikan *parser* menolak deklarasi kolom yang tidak diakhiri `;`.
* **Input DSL:**
```sql
table users {
    id INT PRIMARY KEY
    username VARCHAR(50) NOT NULL;
}
```
* **Ekspektasi Output:** `SYNTAX ERROR` di baris 3 (pada token `username`, mengharapkan `;` atau *column constraint*).
* **Hasil Aktual:** *(Akan diisi setelah implementasi `main.py` selesai.)*

#### TC-02b — Kurung Kurawal Tidak Seimbang
* **Tujuan Uji:** Memastikan *parser* menolak blok `table` yang tidak ditutup dengan `}`.
* **Input DSL:**
```sql
table users {
    id INT PRIMARY KEY;
    username VARCHAR(50) NOT NULL;
```
* **Ekspektasi Output:** `SYNTAX ERROR` pada akhir input (*unexpected EOF*, mengharapkan `}`).
* **Hasil Aktual:** *(Akan diisi setelah implementasi `main.py` selesai.)*

#### TC-02c — Tipe Data Tidak Dikenal
* **Tujuan Uji:** Memastikan *parser* menolak tipe data di luar daftar `base_type` pada `grammar.lark`.
* **Input DSL:**
```sql
table payments {
    id INT PRIMARY KEY;
    amount MONEY NOT NULL;
}
```
* **Ekspektasi Output:** `SYNTAX ERROR` di baris 3 (token `MONEY` tidak dikenali sebagai `base_type`).
* **Hasil Aktual:** *(Akan diisi setelah implementasi `main.py` selesai.)*

*(Catatan tambahan: penggunaan kata kunci bahasa seperti `date`, `text`, `key`, atau `default` sebagai nama kolom/tabel juga akan memicu `SYNTAX ERROR` karena prioritas token `IDENT.0` lebih rendah daripada kata kunci.)*

---

### TC-03 — Pelanggaran Struktur & *Entity Integrity* (R1 & R2)

* **Kategori:** Invalid (Semantik)
* **Tujuan Uji:** Menguji penolakan nama tabel/kolom duplikat, tabel tanpa kolom, tabel tanpa PK, PK ganda, kolom PK bertanda `NULL`/`DEFAULT NULL`, serta kolom *composite PK* yang tidak terdefinisi.
* **Input DSL:**
```sql
-- R1: Nama tabel duplikat & nama kolom duplikat
table customers {
    id INT PRIMARY KEY;
    email VARCHAR(100) NOT NULL;
    email VARCHAR(100) NOT NULL;
}

table customers {
    id INT PRIMARY KEY;
}

-- R1: Tabel tanpa satupun definisi kolom (hanya table constraint)
table empty_cols {
    PRIMARY KEY (id);
}

-- R2: Tabel tanpa Primary Key
table audit_logs {
    message TEXT NOT NULL;
    created_at TIMESTAMP NOT NULL;
}

-- R2: Primary Key ganda pada satu tabel
table items {
    id INT PRIMARY KEY;
    code VARCHAR(20) NOT NULL;
    PRIMARY KEY (code);
}

-- R2: Kolom Primary Key diberi NULL eksplisit & DEFAULT NULL
table sessions {
    id INT PRIMARY KEY NULL;
    token VARCHAR(64) NOT NULL;
}

table tokens {
    id INT PRIMARY KEY DEFAULT NULL;
    value_text VARCHAR(64) NOT NULL;
}

-- R2: Kolom pada composite PK tidak terdefinisi
table role_permissions {
    role_id INT NOT NULL;
    PRIMARY KEY (role_id, permission_id);
}
```
*(Catatan desain: penulisan `table kosong {}` akan gagal lebih awal sebagai `SYNTAX ERROR` karena `member_def+` di `grammar.lark`; skenario `empty_cols` di atas digunakan agar pelanggaran R1 benar-benar masuk ke tahap semantik.)*
* **Ekspektasi Output:**
  * `[ERROR] [R1]` Kolom `email` duplikat pada tabel `customers`.
  * `[ERROR] [R1]` Nama tabel `customers` duplikat.
  * `[ERROR] [R1]` Tabel `empty_cols` tidak memiliki satupun definisi kolom.
  * `[ERROR] [R2]` Kolom `id` pada `PRIMARY KEY` tabel `empty_cols` belum dideklarasikan.
  * `[ERROR] [R2]` Tabel `audit_logs` tidak memiliki `PRIMARY KEY`.
  * `[ERROR] [R2]` Tabel `items` memiliki lebih dari satu definisi `PRIMARY KEY`.
  * `[ERROR] [R2]` Kolom `PRIMARY KEY` `id` pada tabel `sessions` tidak boleh bersifat `NULL`.
  * `[ERROR] [R2]` Kolom `PRIMARY KEY` `id` pada tabel `tokens` tidak boleh memiliki `DEFAULT NULL`.
  * `[ERROR] [R2]` Kolom `permission_id` pada *composite* `PRIMARY KEY` tabel `role_permissions` belum dideklarasikan.
  * Status akhir: **`INVALID`**.
* **Hasil Aktual:** *(Akan diisi setelah implementasi `main.py` selesai.)*

---

### TC-04 — *Domain Constraint*, Konflik *Constraint*, & `SET NULL` (R3, R7b, R9)

* **Kategori:** Invalid (Semantik)
* **Tujuan Uji:** Menguji validitas argumen tipe data, kecocokan tipe literal `DEFAULT`, konflik `NOT NULL` dengan `NULL`/`DEFAULT NULL`, peringatan `UNIQUE` redundan pada PK tunggal, dan `ON DELETE SET NULL` pada kolom `NOT NULL`.
* **Input DSL:**
```sql
-- Tabel induk valid sebagai referensi FK untuk pengujian R7b
table categories {
    id INT PRIMARY KEY;
    cat_name VARCHAR(50) NOT NULL;
}

-- R3: Parameter ukuran & presisi tidak valid serta argumen pada tipe tanpa ukuran
table invalid_types {
    id INT(11) PRIMARY KEY;
    short_code VARCHAR(0) NOT NULL;
    amount DECIMAL(2, 5) NOT NULL;
    notes TEXT(100);
    is_flag BOOLEAN(1) NOT NULL;
}

-- R3: Tipe nilai DEFAULT tidak cocok dengan tipe data kolom
table invalid_defaults {
    id INT PRIMARY KEY;
    age INT NOT NULL DEFAULT 'dua_puluh';
    full_name VARCHAR(50) NOT NULL DEFAULT 123;
    is_verified BOOLEAN NOT NULL DEFAULT 'yes';
    balance DECIMAL(10, 2) NOT NULL DEFAULT TRUE;
}

-- R9: Kontradiksi constraint & UNIQUE redundan pada PK tunggal
table constraint_conflicts {
    id INT PRIMARY KEY UNIQUE;
    title VARCHAR(100) NOT NULL NULL;
    subtitle VARCHAR(100) NOT NULL DEFAULT NULL;
}

-- R7b: ON DELETE SET NULL pada kolom FK yang bersifat NOT NULL
table articles {
    id INT PRIMARY KEY;
    category_id INT NOT NULL REFERENCES categories(id) ON DELETE SET NULL;
}
```
*(Catatan desain: argumen negatif seperti `VARCHAR(-5)` tertangkap di tahap `SYNTAX ERROR` karena token `type_args` hanya menerima `INT_LIT` tanpa tanda minus.)*
* **Ekspektasi Output:**
  * `[ERROR] [R3]` Argumen ukuran tidak diizinkan pada tipe `INT`, `TEXT`, dan `BOOLEAN` (`invalid_types`).
  * `[ERROR] [R3]` Ukuran `VARCHAR(0)` harus lebih dari `0` (`invalid_types.short_code`).
  * `[ERROR] [R3]` Presisi/skala `DECIMAL(2, 5)` tidak memenuhi syarat `p > 0` dan `0 <= s <= p` (`invalid_types.amount`).
  * `[ERROR] [R3]` Nilai `DEFAULT` tidak sesuai tipe data pada `age`, `full_name`, `is_verified`, dan `balance` (`invalid_defaults`).
  * `[WARNING] [R9]` `UNIQUE` redundan pada kolom `PRIMARY KEY` tunggal `constraint_conflicts.id`.
  * `[ERROR] [R9]` Konflik `NOT NULL` dan `NULL` pada `constraint_conflicts.title`.
  * `[ERROR] [R9]` Konflik `NOT NULL` dan `DEFAULT NULL` pada `constraint_conflicts.subtitle`.
  * `[ERROR] [R7]` Aksi `ON DELETE SET NULL` tidak valid pada kolom `NOT NULL` (`articles.category_id`).
  * Status akhir: **`INVALID`**.
* **Hasil Aktual:** *(Akan diisi setelah implementasi `main.py` selesai.)*

---

### TC-05 — Pelanggaran Integritas Referensial & Kompatibilitas Tipe (R4, R5, R6)

* **Kategori:** Invalid (Semantik)
* **Tujuan Uji:** Menguji validasi keberadaan tabel/kolom sumber & target FK, syarat *candidate key* (`PK`/`UNIQUE`) secara utuh, kecocokan jumlah kolom *composite FK*, serta ketidakcocokan tipe data (error) vs perbedaan ukuran (warning).
* **Input DSL:**
```sql
-- Tabel induk valid sebagai target pengujian FK
table members {
    id INT PRIMARY KEY;
    email VARCHAR(100) NOT NULL UNIQUE;
    display_name VARCHAR(100) NOT NULL;
}

table enrollments {
    student_id INT NOT NULL;
    course_id INT NOT NULL;
    PRIMARY KEY (student_id, course_id);
}

table bad_references {
    id INT PRIMARY KEY;
    -- R4: Tabel target tidak ada
    ghost_id INT NOT NULL REFERENCES missing_table(id);
    -- R4: Kolom target tidak ada pada tabel members
    bad_col_id INT NOT NULL REFERENCES members(nonexistent_col);
    -- R5: Kolom target bukan PK maupun UNIQUE (kolom biasa)
    name_ref VARCHAR(100) NOT NULL REFERENCES members(display_name);
    -- R6 (ERROR): Tipe dasar FK tidak cocok (UUID ke INT)
    member_uuid UUID NOT NULL REFERENCES members(id);
    -- R6 (WARNING): Tipe dasar sama tetapi ukuran berbeda (VARCHAR(50) ke VARCHAR(100))
    member_email VARCHAR(50) NOT NULL REFERENCES members(email);
    -- R4: Jumlah kolom composite FK tidak cocok (1 kolom ke 2 kolom)
    partial_student_id INT NOT NULL;
    -- R5: Kolom target hanya sebagian dari composite PK (bukan candidate key utuh)
    only_student_id INT NOT NULL;
    FOREIGN KEY (partial_student_id) REFERENCES enrollments(student_id, course_id);
    FOREIGN KEY (only_student_id) REFERENCES enrollments(student_id);
}

-- R4: Kolom sumber FK tidak dideklarasikan di tabel asal
table missing_source_fk {
    id INT PRIMARY KEY;
    FOREIGN KEY (undeclared_member_id) REFERENCES members(id);
}
```
* **Ekspektasi Output:**
  * `[ERROR] [R4]` Tabel target `missing_table` tidak ditemukan (`bad_references.ghost_id`).
  * `[ERROR] [R4]` Kolom target `nonexistent_col` tidak ditemukan pada tabel `members`.
  * `[ERROR] [R5]` Kolom target `members(display_name)` bukan `PRIMARY KEY` maupun `UNIQUE`.
  * `[ERROR] [R6]` Tipe dasar tidak kompatibel: `UUID` vs `INT` (`bad_references.member_uuid -> members.id`).
  * `[WARNING] [R6]` Ukuran tipe berbeda: `VARCHAR(50)` vs `VARCHAR(100)` (`bad_references.member_email -> members.email`).
  * `[ERROR] [R4]` Jumlah kolom sumber FK (`1`) tidak sama dengan jumlah kolom target (`2`) pada `enrollments(student_id, course_id)`.
  * `[ERROR] [R5]` Kolom target `enrollments(student_id)` bukan `PRIMARY KEY` atau grup `UNIQUE` yang cocok secara utuh.
  * `[ERROR] [R4]` Kolom sumber FK `undeclared_member_id` tidak ditemukan pada tabel `missing_source_fk`.
  * Status akhir: **`INVALID`**.
* **Hasil Aktual:** *(Akan diisi setelah implementasi `main.py` selesai.)*

---

### TC-06 — Siklus Dependensi Relasi vs *Self-Reference* (R7a)

#### TC-06a — Siklus Multi-Tabel (`ERROR`)
* **Kategori:** Invalid (Semantik)
* **Tujuan Uji:** Memastikan DFS 3-warna mendeteksi siklus dependensi antar-tabel (`table_a -> table_b -> table_a`). Kolom FK sengaja dibuat *nullable* agar tidak memicu konflik `SET NULL` (R7b).
* **Input DSL:**
```sql
-- R7a (ERROR): Siklus dependensi multi-tabel table_a -> table_b -> table_a
table table_a {
    id INT PRIMARY KEY;
    b_id INT REFERENCES table_b(id) ON DELETE SET NULL;
}

table table_b {
    id INT PRIMARY KEY;
    a_id INT REFERENCES table_a(id) ON DELETE SET NULL;
}
```
* **Ekspektasi Output:**
  * `[ERROR] [R7]` Terdeteksi siklus relasi: `table_a -> table_b -> table_a`.
  * Status akhir: **`INVALID`**.
* **Hasil Aktual:** *(Akan diisi setelah implementasi `main.py` selesai.)*

#### TC-06b — *Self-Referencing Foreign Key* (`INFO`)
* **Kategori:** Edge Case (Valid dengan `INFO`)
* **Tujuan Uji:** Memastikan relasi FK ke tabel sendiri (`employees -> employees`) tidak salah diklasifikasikan sebagai error siklus, melainkan dilaporkan sebagai `INFO`.
* **Input DSL:**
```sql
-- R7a (INFO): Self-reference sah untuk struktur hierarki (atasan-bawahan)
table employees {
    id INT PRIMARY KEY;
    full_name VARCHAR(100) NOT NULL;
    manager_id INT REFERENCES employees(id) ON DELETE SET NULL;
}
```
* **Ekspektasi Output:**
  * `[INFO] [R7]` Terdeteksi *self-referencing FK* pada `employees(manager_id) -> employees(id)` (sah untuk struktur hierarki).
  * Tidak ada `[ERROR]` maupun `[WARNING]`.
  * Status akhir: **`VALID`**.
* **Hasil Aktual:** *(Akan diisi setelah implementasi `main.py` selesai.)*

---

### TC-07 — Konvensi Penamaan & Indikasi Awal 1NF (R8 & R10)

* **Kategori:** Valid with Warnings
* **Tujuan Uji:** Memastikan skema yang valid secara struktural tetap lolos, tetapi memunculkan `WARNING` untuk penamaan campuran di luar `snake_case` huruf kecil serta pola kolom *repeating groups*.
* **Input DSL:**
```sql
-- R8 (WARNING): Penamaan PascalCase/camelCase bercampur dengan snake_case
-- R10 (WARNING): Pola kolom repeating groups (telp1, telp2, telp3)
table UserProfiles {
    id INT PRIMARY KEY;
    user