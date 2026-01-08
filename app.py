# from flask import Flask, render_template, request, jsonify, redirect, url_for
# import os
# from model import process_resume, answer_question   # functions in model.py

# app = Flask(__name__)

# # ----------------- Global storage -----------------
# resume_data = {}  # store extracted data after upload

# # ----------------- Routes -----------------
# @app.route('/')
# def home():
#     return render_template("index.html")

# @app.route('/about')
# def about():
#     return render_template("about.html")

# @app.route('/contact')
# def contact():
#     return render_template("contact.html")

# @app.route('/resumeqa')
# def resume_qa():
#     return render_template("resumeqa.html")

# # ----------------- Resume Upload + Processing -----------------
# @app.route('/upload', methods=['POST'])
# def upload_file():
#     global resume_data

#     if 'resume' not in request.files:
#         return jsonify({"error": "No file uploaded"}), 400

#     file = request.files['resume']
#     if file.filename == '':
#         return jsonify({"error": "Empty filename"}), 400

#     # Save file
#     filepath = os.path.join("uploads", file.filename)
#     os.makedirs("uploads", exist_ok=True)
#     file.save(filepath)

#     # Process with model.py
#     text, contacts, sections = process_resume(filepath)

#     # Store in memory for Q&A
#     resume_data = {
#         "text": text,
#         "contacts": contacts,
#         "sections": sections
#     }

#     # ✅ redirect back to resumeqa.html after success
#     return redirect(url_for("resume_qa"))

# # ----------------- Q&A -----------------
# @app.route('/ask', methods=['POST'])
# def ask_question():
#     global resume_data

#     if not resume_data:
#         return jsonify({"error": "No resume uploaded yet"}), 400

#     data = request.get_json()
#     question = data.get("question", "")

#     answer = answer_question(question, resume_data["contacts"], resume_data["sections"])

#     return jsonify({"answer": answer})

# # ----------------- Run App -----------------
# if __name__ == '__main__':
#     app.run(debug=True)

from flask import Flask, render_template, request, jsonify
import os
from model import process_resume, answer_question  # your model.py functions

app = Flask(__name__)

# ----------------- Global storage -----------------
resume_data = {}  # store extracted data after upload

# ----------------- Routes -----------------
@app.route('/')
def home():
    return render_template("index.html")

@app.route('/about')
def about():
    return render_template("about.html")

@app.route('/contact')
def contact():
    return render_template("contact.html")

@app.route('/resumeqa')
def resume_qa():
    return render_template("resumeqa.html")

# ----------------- Resume Upload + Processing -----------------
@app.route('/upload', methods=['POST'])
def upload_file():
    global resume_data

    if 'resume' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files['resume']
    if file.filename == '':
        return jsonify({"error": "Empty filename"}), 400

    # Save file
    os.makedirs("uploads", exist_ok=True)
    filepath = os.path.join("uploads", file.filename)
    file.save(filepath)

    # Process with model.py
    text, contacts, sections = process_resume(filepath)

    # Store in memory for Q&A
    resume_data = {
        "text": text,
        "contacts": contacts,
        "sections": sections
    }

    return jsonify({
        "message": "Resume processed successfully",
        "contacts": contacts,
        "sections": sections
    })

# ----------------- Q&A -----------------
@app.route('/ask', methods=['POST'])
def ask_question():
    global resume_data

    if not resume_data:
        return jsonify({"error": "No resume uploaded yet"}), 400

    data = request.json
    question = data.get("question", "")

    answer = answer_question(question, resume_data["contacts"], resume_data["sections"])
    return jsonify({"answer": answer})

# ----------------- Run App -----------------
if __name__ == '__main__':
    app.run(debug=True)
