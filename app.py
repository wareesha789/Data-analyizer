from flask import Flask, render_template, request, send_from_directory
import pandas as pd
import os

app = Flask(__name__)
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.route("/", methods=["GET", "POST"])
def index():
    table = None
    stats = None
    download_url = None

    if request.method == "POST":
        file = request.files["file"]

        # Save uploaded file
        filepath = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(filepath)

        # Read file
        if file.filename.endswith(".csv"):
            df = pd.read_csv(filepath)
        else:
            df = pd.read_excel(filepath)

        # Data Cleaning
        df.drop_duplicates(inplace=True)
        df.fillna(method="ffill", inplace=True)

        # Preview & summary
        table = df.head(20).to_html(classes="table table-striped table-bordered table-hover")
        stats = df.describe().to_html(classes="table table-striped table-bordered table-hover")

        # Save cleaned file
        cleaned_file = f"cleaned_{file.filename}"
        cleaned_path = os.path.join(UPLOAD_FOLDER, cleaned_file)
        if file.filename.endswith(".csv"):
            df.to_csv(cleaned_path, index=False)
        else:
            df.to_excel(cleaned_path, index=False)

        # Provide download URL
        download_url = f"/download/{cleaned_file}"

    return render_template("index.html", table=table, stats=stats, download_url=download_url)

# Download route
@app.route("/download/<filename>")
def download_file(filename):
    file_path = os.path.join(UPLOAD_FOLDER, filename)
    if os.path.exists(file_path):
        return send_from_directory(UPLOAD_FOLDER, filename, as_attachment=True)
    else:
        return "File not found!", 404

if __name__ == "__main__":
    app.run(debug=True)
