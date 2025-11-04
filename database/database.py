import sqlite3

def create_connection(db_file):
    """ create a database connection to the SQLite database
        specified by db_file
    :param db_file: database file
    :return: Connection object or None
    """
    conn = None
    try:
        conn = sqlite3.connect(db_file)
        return conn
    except sqlite3.Error as e:
        print(e)

    return conn

def create_table(conn, create_table_sql):
    """ create a table from the create_table_sql statement
    :param conn: Connection object
    :param create_table_sql: a CREATE TABLE statement
    :return:
    """
    try:
        c = conn.cursor()
        c.execute(create_table_sql)
    except sqlite3.Error as e:
        print(e)

def get_all_equipment(conn):
    """Query all rows in the equipment table
    :param conn: the Connection object
    :return:
    """
    cur = conn.cursor()
    cur.execute("SELECT * FROM equipment")

    rows = cur.fetchall()

    return rows

def populate_with_test_data(conn):
    """Populate the equipment table with some test data."""
    cursor = conn.cursor()
    test_data = [
        ('Ноутбук Lenovo ThinkPad', 'INV001', 'SN001', '2023-01-15', 'В эксплуатации'),
        ('Монитор Dell UltraSharp', 'INV002', 'SN002', '2023-02-20', 'На складе'),
        ('Клавиатура Logitech MX Keys', 'INV003', 'SN003', '2023-03-10', 'В эксплуатации'),
        ('Мышь Logitech MX Master 3', 'INV004', 'SN004', '2023-03-10', 'В ремонте'),
        ('Принтер HP LaserJet Pro', 'INV005', 'SN005', '2022-11-05', 'Списано')
    ]
    cursor.execute("SELECT COUNT(*) FROM equipment")
    if cursor.fetchone()[0] == 0:
        cursor.executemany("INSERT INTO equipment (name, inventory_number, serial_number, purchase_date, status) VALUES (?,?,?,?,?)", test_data)
        conn.commit()
        print("Test data inserted.")
    else:
        print("Database already contains data.")


def main():
    database = r"equipment.db"

    sql_create_equipment_table = """ CREATE TABLE IF NOT EXISTS equipment (
                                        id integer PRIMARY KEY,
                                        name text NOT NULL,
                                        inventory_number text NOT NULL,
                                        serial_number text NOT NULL,
                                        purchase_date text NOT NULL,
                                        status text NOT NULL
                                    ); """

    # create a database connection
    conn = create_connection(database)

    # create tables
    if conn is not None:
        # create equipment table
        create_table(conn, sql_create_equipment_table)
        populate_with_test_data(conn)
        conn.close()
    else:
        print("Error! cannot create the database connection.")

if __name__ == '__main__':
    main()