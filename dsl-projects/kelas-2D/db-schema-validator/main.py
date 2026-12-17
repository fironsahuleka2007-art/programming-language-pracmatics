from pathlib import Path
from lark import Lark, UnexpectedInput

grammar_path = Path(__file__).with_name("grammar.lark")
grammar = grammar_path.read_text(encoding="utf-8")
parser = Lark(grammar, parser="lalr", propagate_positions=True)

sample_dsl = """
-- Contoh skema valid untuk uji parser awal
table users {
    id INT PRIMARY KEY;
    username VARCHAR(50) NOT NULL UNIQUE;
    email VARCHAR(100) NOT NULL UNIQUE;
    is_active BOOLEAN NOT NULL DEFAULT TRUE;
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
}
"""

if __name__ == "__main__":
    try:
        tree = parser.parse(sample_dsl)
        print("PARSING BERHASIL!\n")
        print(tree.pretty())
    except UnexpectedInput as e:
        print(f"SYNTAX ERROR di baris {e.line}, kolom {e.column}:")
        print(e.get_context(sample_dsl))