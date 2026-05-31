from flask import Flask, render_template, request
import requests
import base64
import os

app = Flask(__name__)

# ========================
# ROBOFLOW CONFIG
# ========================
API_KEY = os.environ.get("ROBOFLOW_API_KEY", "e2NyTHmkMZFiSehNc1BV")
MODEL_ID = "kataract-object-detection-vjtwk/1"

# ========================
# ROUTE
# ========================
@app.route("/", methods=["GET", "POST"])
def index():

    prediction = None
    confidence = None

    if request.method == "POST":

        file = request.files.get("image")

        if file:

            try:
                # ========================
                # CONVERT IMAGE TO BASE64
                # ========================
                image_base64 = base64.b64encode(
                    file.read()
                ).decode("utf-8")

                # ========================
                # SEND TO ROBOFLOW
                # ========================
                url = (
                    f"https://serverless.roboflow.com/"
                    f"{MODEL_ID}"
                    f"?api_key={API_KEY}"
                )

                response = requests.post(
                    url,
                    data=image_base64,
                    headers={
                        "Content-Type": "application/x-www-form-urlencoded"
                    },
                    timeout=30
                )

                result = response.json()

                print("ROBOFLOW RESPONSE:", result)

                if result.get("status") == 401:
                    prediction = "API Key tidak valid"
                    confidence = "-"
                    return render_template(
                        "index.html",
                        prediction=prediction,
                        confidence=confidence
                    )

                predictions = result.get("predictions", [])

                # ========================
                # OBJECT DETECTED
                # ========================
                if len(predictions) > 0:

                    best_pred = max(
                        predictions,
                        key=lambda x: x["confidence"]
                    )

                    label = best_pred["class"]
                    conf = best_pred["confidence"]

                    if label.lower() == "cataract":
                        prediction = "Katarak"
                    elif label.lower() == "normal":
                        prediction = "Normal"
                    else:
                        prediction = label

                    confidence = round(conf * 100, 2)

                # ========================
                # NO OBJECT DETECTED
                # ========================
                else:
                    prediction = "Normal"
                    confidence = 0

            except Exception as e:
                prediction = "Error"
                confidence = "-"
                print("ERROR:", e)

    return render_template(
        "index.html",
        prediction=prediction,
        confidence=confidence
    )


# ========================
# LOCAL RUN ONLY
# ========================
if __name__ == "__main__":
    app.run(debug=True)