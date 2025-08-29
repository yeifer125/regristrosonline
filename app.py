from flask import Flask, request, jsonify, send_file, current_app
import sqlite3
import pandas as pd
import io
import json

DB_FILE = '/home/yeifercarbonato/agricola_pc.db'  # ruta absoluta en PythonAnywhere
conn = sqlite3.connect(DB_FILE, check_same_thread=False)
cursor = conn.cursor()

# Crear tabla si no existe
cursor.execute('''
CREATE TABLE IF NOT EXISTS registros (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fecha TEXT,
    nombre_comercial TEXT,
    ingrediente_activo TEXT,
    dosis TEXT,
    lote TEXT,
    costo REAL,
    mano_obra REAL,
    cultivo TEXT,
    etapa TEXT,
    observaciones TEXT,
    recetado_por TEXT
)
''')
conn.commit()

app = Flask(__name__)

@app.route('/')
def index():
    return "API Agricola funcionando. Usa /registros para acceder a los datos."

@app.route('/registros', methods=['GET'])
def obtener_registros():
    cursor.execute("SELECT * FROM registros ORDER BY fecha DESC")
    rows = cursor.fetchall()
    registros = [dict(
        id=row[0], fecha=row[1], nombre_comercial=row[2], ingrediente_activo=row[3],
        dosis=row[4], lote=row[5], costo=row[6], mano_obra=row[7], cultivo=row[8],
        etapa=row[9], observaciones=row[10], recetado_por=row[11]
    ) for row in rows]
    return jsonify(registros)

@app.route('/registros', methods=['POST'])
def agregar_registro():
    data = request.json
    cursor.execute('''
        INSERT INTO registros (fecha, nombre_comercial, ingrediente_activo, dosis, lote, costo, mano_obra, cultivo, etapa, observaciones, recetado_por)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        data['fecha'], data['nombre_comercial'], data['ingrediente_activo'], data['dosis'],
        data['lote'], data.get('costo', 0), data.get('mano_obra', 0), data['cultivo'],
        data['etapa'], data['observaciones'], data['recetado_por']
    ))
    conn.commit()
    return jsonify({"mensaje": "Registro agregado"}), 201

@app.route('/registros/<int:id>', methods=['PUT'])
def actualizar_registro(id):
    data = request.json
    cursor.execute('''
        UPDATE registros SET
            fecha=?, nombre_comercial=?, ingrediente_activo=?, dosis=?, lote=?, costo=?, mano_obra=?, cultivo=?, etapa=?, observaciones=?, recetado_por=?
        WHERE id=?
    ''', (
        data['fecha'], data['nombre_comercial'], data['ingrediente_activo'], data['dosis'],
        data['lote'], data.get('costo', 0), data.get('mano_obra', 0), data['cultivo'],
        data['etapa'], data['observaciones'], data['recetado_por'], id
    ))
    conn.commit()
    return jsonify({"mensaje": "Registro actualizado"})

@app.route('/registros/<int:id>', methods=['DELETE'])
def eliminar_registro(id):
    cursor.execute('DELETE FROM registros WHERE id=?', (id,))
    conn.commit()
    return jsonify({"mensaje": "Registro eliminado"})

@app.route('/exportar_excel', methods=['GET'])
def exportar_excel():
    cursor.execute("SELECT fecha, nombre_comercial, ingrediente_activo, dosis, lote, costo, mano_obra, cultivo, etapa, observaciones, recetado_por FROM registros ORDER BY fecha DESC")
    rows = cursor.fetchall()
    df = pd.DataFrame(rows, columns=["Fecha", "Nombre Comercial", "Ingrediente Activo", "Dosis", "Lote", "Costo", "Mano de Obra", "Cultivo", "Etapa", "Observaciones", "Recetado por"])
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Registros')
    output.seek(0)
    return send_file(output, mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', as_attachment=True, download_name='registros_agricola.xlsx')

if __name__ == "__main__":
    app.run()
