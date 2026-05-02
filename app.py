from flask import Flask, render_template

app = Flask(__name__)

# Ruta principal: Carga el Dashboard
@app.route('/')
@app.route('/inicio')
def inicio():
    return render_template('inicio.html')

# Ruta para la cámara
@app.route('/escanear')
def escanear():
    return render_template('escanear.html')

# Ruta para la auditoría de gastos
@app.route('/auditoria')
def auditoria():
    return render_template('auditoria.html')

# Ruta para crear/editar la meta
@app.route('/meta')
def meta():
    return render_template('meta.html')

if __name__ == '__main__':
    app.run(debug=True)