# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html

from itemadapter import ItemAdapter
import mysql.connector

class RestaurentsPipeline:
    def open_spider(self, spider):
        # Using the same connection details from your provided raw code
        self.conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="actowiz",
            database="restaurents"  # Assuming you want to keep this from the raw code
        )
        self.cursor = self.conn.cursor()
        
        # Create Tables for dominos and burgerking
        self.create_table('dominos')
        self.create_table('burgerking')

    def create_table(self, table_name):
        # creating table mapping your `res_Item` structure + id and status
        self.cursor.execute(f"""
            CREATE TABLE IF NOT EXISTS {table_name} (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(255),
                state VARCHAR(255),
                city VARCHAR(255),
                area VARCHAR(255),
                address TEXT,
                pincode VARCHAR(50),
                delivery VARCHAR(255),
                phone VARCHAR(50),
                timings VARCHAR(255),
                map_url TEXT,
                Menu_Url TEXT,
                status VARCHAR(20) DEFAULT 'pending'
            )
        """)
        self.conn.commit()

    def process_item(self, item, spider):
        adapter = ItemAdapter(item)
        table_name = ''
        
        # Determine table based on spider name (dominos vs burgerking)
        if spider.name == 'pizza':
            table_name = 'dominos'
        elif spider.name == 'burger':
            table_name = 'burgerking'
        else:
            return item
        
        # Insert the item
        query = f"""
            INSERT INTO {table_name} 
            (name, state, city, area, address, pincode, delivery, phone, timings, map_url, Menu_Url, status) 
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'pending')
        """
        values = (
            adapter.get('name'), adapter.get('state'), adapter.get('city'),
            adapter.get('area'), adapter.get('address'), adapter.get('pincode'),
            adapter.get('delivery'), adapter.get('phone'), adapter.get('timings'),
            adapter.get('map_url'), adapter.get('Menu_Url')
        )
        try:
            self.cursor.execute(query, values)
            self.conn.commit()
        except mysql.connector.Error as err:
            print(f"Error inserting item: {err}")
            self.conn.rollback()

        return item

    def close_spider(self, spider):
        self.cursor.close()
        self.conn.close()
