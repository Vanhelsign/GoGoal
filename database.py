import sqlite3

def init_db():
    # Creamos la conexión (esto genera el archivo .db si no existe)
    conexion = sqlite3.connect('database.db')
    cursor = conexion.cursor()

    # 1. Tabla de Metas: Guarda el objetivo principal
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS metas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            monto_objetivo REAL NOT NULL,
            monto_actual REAL DEFAULT 0,
            ingreso_semanal REAL,
            gastos_fijos REAL,
            fecha_inicio TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # 2. Tabla de Gastos: Guarda lo que detecte la IA (OCR)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS gastos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            meta_id INTEGER,
            concepto TEXT NOT NULL,
            monto REAL NOT NULL,
            fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (meta_id) REFERENCES metas (id)
        )
    ''')

    conexion.commit()
    conexion.close()
    print("¡Base de datos inicializada correctamente!")

if __name__ == '__main__':
    init_db()