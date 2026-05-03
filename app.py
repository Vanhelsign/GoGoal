import sqlite3
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def inicio():
    try:
        conn = get_db_connection()
        meta = conn.execute('SELECT * FROM metas ORDER BY id DESC LIMIT 1').fetchone()
        recientes = conn.execute('SELECT * FROM gastos ORDER BY fecha DESC LIMIT 3').fetchall()
        conn.close()
    except Exception as e:
        print(f"Error al leer DB: {e}")
        meta = None
        recientes = []
    return render_template('inicio.html', meta=meta, recientes=recientes)

@app.route('/escanear')
def escanear():
    return render_template('escanear.html')

@app.route('/auditoria')
def auditoria():
    return render_template('auditoria.html')

@app.route('/meta')
def meta():
    return render_template('meta.html')

@app.route('/guardar_meta', methods=['POST'])
def guardar_meta():
    # Captura de datos del nuevo formulario
    nombre = request.form.get('nombre_meta')
    monto = request.form.get('monto_objetivo')
    ingreso = request.form.get('ingreso_semanal')
    gastos = request.form.get('gastos_fijos')
    anos = request.form.get('plazo_anos') or 0
    meses = request.form.get('plazo_meses') or 0
    porcentaje = request.form.get('porcentaje_dedicacion')

    try:
        conn = get_db_connection()
        conn.execute('''
            INSERT INTO metas (
                nombre, monto_objetivo, ingreso_semanal, 
                gastos_fijos, plazo_anos, plazo_meses, porcentaje_dedicacion
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (nombre, monto, ingreso, gastos, anos, meses, porcentaje))
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Error al guardar meta: {e}")
        
    return redirect(url_for('inicio'))


@app.route('/registro_manual')
def registro_manual():
    return render_template('registro_manual.html')

@app.route('/guardar_gasto_manual', methods=['POST'])
def guardar_gasto_manual():
    nombre = request.form.get('nombre_gasto')
    monto = request.form.get('monto_gasto')
    categoria = request.form.get('categoria_gasto')
    descripcion = request.form.get('descripcion_gasto')

    try:
        conn = get_db_connection()
        conn.execute('''
            INSERT INTO gastos (nombre, monto, categoria, descripcion)
            VALUES (?, ?, ?, ?)
        ''', (nombre, monto, categoria, descripcion))
        conn.commit()
        conn.close()
        print("¡Gasto guardado con éxito!")
    except Exception as e:
        print(f"Error al guardar gasto: {e}")

    return redirect(url_for('inicio'))

if __name__ == '__main__':
    app.run(debug=True)