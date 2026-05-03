import sqlite3

def init_db():
    # Creamos la conexión (esto genera el archivo .db si no existe)
    conexion = sqlite3.connect('database.db')
    cursor = conexion.cursor()

    # Eliminamos la tabla si existe para crearla con la nueva estructura
    cursor.execute('DROP TABLE IF EXISTS metas')

    # 1. Tabla de Metas: Guarda el objetivo principal
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS metas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            monto_objetivo REAL NOT NULL,
            monto_actual REAL DEFAULT 0,
            ingreso_semanal REAL NOT NULL,
            gastos_fijos REAL NOT NULL,
            plazo_anos INTEGER DEFAULT 0,
            plazo_meses INTEGER DEFAULT 0,
            porcentaje_dedicacion INTEGER NOT NULL
        )
    ''')

    # 2. Tabla de Gastos: Guarda lo que detecte la IA (OCR)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS gastos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            monto REAL NOT NULL,
            categoria TEXT NOT NULL,
            descripcion TEXT,
            fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    conexion.commit()
    conexion.close()
    print("¡Base de datos inicializada correctamente!")

if __name__ == '__main__':
    init_db()