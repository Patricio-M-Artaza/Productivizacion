# Importo las librerias necesarias
from flask import Flask, jsonify, request
from model.predecir import info_modelo, predecir

# Le dice a Flask donde esta el modelo.
app = Flask(__name__)

# Health comprueba que la API esta "viva" y devuelve la información del modelo.
@app.route("/health", methods=["GET"])
def health():
    return jsonify(info_modelo())

# Recibe fabricante, sectores reasignados y pendientes por la URL (int: solo acepta enteros),
# los mete en un diccionario con los nombres de variables del modelo y devuelve riesgo y decisión.
@app.route("/predict/<fabricante>/<int:reasignados>/<int:pendientes>", methods=["GET"])
def predict(fabricante, reasignados, pendientes):
    try: 
        return jsonify(predecir({"fabricante": fabricante, "smart_5_raw": reasignados, "smart_197_raw": pendientes}))
    except ValueError as error: # predecir() lanza ValueError si un valor no es válido (ej. un fabricante que no existe)
        return jsonify({"error":str(error)}), 400 # 400 =  El cliente mando algo mal.

# Recibe fabricante, sectores reasignados y pendientes mediante Query Parameters (GET).
# Los recoge de la URL utilizando request.args.get() y les asigna valores por defecto en caso de que no se envíen.
@app.route("/predict", methods=["GET"])
def predict_query():
    try:
        fabricante = request.args.get("fabricante","Seagate")
        reasignados = request.args.get("reasignados",0)
        pendientes = request.args.get("pendientes",0)

        # Mete los datos en un diccionario con los nombres de las variables del modelo y devuelve la predicción del riesgo del disco.
        return jsonify(predecir({"fabricante": fabricante,"smart_5_raw": reasignados,"smart_197_raw": pendientes}))

    except ValueError as error:
        return jsonify({"error": str(error)}), 400


# Recibe los datos del disco mediante un JSON en el body de la petición (POST).
# Los convierte en un diccionario de Python y los pasa directamente a la función predecir().
# @app.route("/predict", methods=["POST"])
# def predict_json():
#     try:
#         datos = request.get_json()
#         return jsonify(predecir(datos))

#     except ValueError as error:
#         return jsonify({"error": str(error)}), 400
@app.route("/predict", methods=["POST"])
def predict_json():
    try:
        # Comprobamos que la petición contiene JSON
        if not request.is_json:
            return jsonify({"error": "El contenido debe ser JSON"}), 400

        # Intentamos obtener los datos del JSON
        datos = request.get_json(silent=True)

        # Comprobamos que el JSON se ha podido interpretar
        if datos is None:
            return jsonify({"error": "El cuerpo debe contener un JSON válido"}), 400

        # Enviamos los datos al modelo y devolvemos la predicción
        return jsonify(predecir(datos))

    except ValueError as error:
        return jsonify({"error": str(error)}), 400


# Arranca el servidor solo si ejecutamos python app.py directamente
if __name__ == "__main__": # NOTA -> en Render se arranca con gunicorn entonces este bloque se ignorara.
    app.run(debug = True) # Reinicia la app sola al guardar y muestra errores detallados.