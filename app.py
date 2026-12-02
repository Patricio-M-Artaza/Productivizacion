from flask import Flask, jsonify
from model.predecir import info_modelo, predecir

app = Flask(__name__)

@app.route("/health")
def health():
    return jsonify(info_modelo())

@app.route("/predict/<fabricante>/<int:reasignados>/<int:pendientes>")
def predict(fabricante, reasignados, pendientes):
    try:
        return jsonify(predecir({"fabricante": fabricante, "smart_5_raw": reasignados, "smart_197_raw": pendientes}))
    except ValueError as error:
        return jsonify({"error":str(error)}), 400 

if __name__ == "__main__":
    app.run(debug = True)

