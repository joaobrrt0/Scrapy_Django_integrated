import sqlite3

class EverydaybrazilPipeline:

    def open_spider(self, spider):
        db_path = r'C:\Users\User\Desktop\Teste_tecnico\Parte_1_2\django\db.sqlite3'
        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()

    def close_spider(self, spider):
        self.conn.commit()
        self.conn.close()

    def process_item(self, item, spider):   
        name        = item.get('name', '').replace('\n', '').strip()
        price       = item.get('price', '')
        url         = item.get('url', '') or ''
        brand       = item.get('brand', '') or ''
        description = item.get('description', '') or ''

        self.cursor.execute(
            'SELECT id FROM produtos_produto WHERE name = ?', (name,)
        )
        row = self.cursor.fetchone()

        if row:
            self.cursor.execute('''
                UPDATE produtos_produto
                SET price=?, url=?, brand=?, description=?
                WHERE name=?
            ''', (price, url, brand, description, name))
        else:
            self.cursor.execute('''
                INSERT INTO produtos_produto (name, price, url, brand, description)
                VALUES (?, ?, ?, ?, ?)
            ''', (name, price, url, brand, description))

        return item