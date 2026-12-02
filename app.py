# Importo las librerias necesarias
from flask import Flask, jsonify
from model.predecir import info_modelo, predecir

# Le dice a Flask donde esta el modelo.
app = Flask(__name__)

# Health comprueba que la API esta "viva" y devuelve la información del modelo.
@app.route("/health")
def health():
    return jsonify(info_modelo())

# Recibe fabricante, sectores reasignados y pendientes por la URL (int: solo acepta enteros),
# los mete en un diccionario con los nombres de variables del modelo y devuelve riesgo y decisión.
@app.route("/predict/<fabricante>/<int:reasignados>/<int:pendientes>")
def predict(fabricante, reasignados, pendientes):
    try: 
        return jsonify(predecir({"fabricante": fabricante, "smart_5_raw": reasignados, "smart_197_raw": pendientes}))
    except ValueError as error: # predecir() lanza ValueError si un valor no es válido (ej. un fabricante que no existe)
        return jsonify({"error":str(error)}), 400 # 400 =  El cliente mando algo mal.

# Arranca el servidor solo si ejecutamos python app.py directamente
if __name__ == "__main__": # NOTA -> en Render se arranca con gunicorn entonces este bloque se ignorara.
    app.run(debug = True) # Reinicia la app sola al guardar y muestra errores detallados.

