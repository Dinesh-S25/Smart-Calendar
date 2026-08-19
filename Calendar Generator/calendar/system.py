from flask import Flask, render_template, request, jsonify
import sqlite3
app = Flask(__name__, template_folder="website", static_folder="design")
# ---------------- DATABASE ----------------
def init_db():
    conn = sqlite3.connect("events.db")
    cursor = conn.cursor()
    cursor.execute("""CREATE TABLE IF NOT EXISTS reminders (id INTEGER PRIMARY KEY AUTOINCREMENT, datetime TEXT NOT NULL, message TEXT NOT NULL)""")
    conn.commit()
    conn.close()
init_db()
# ---------------- HOME PAGE ----------------
@app.route("/")
def home():
    return render_template("frontend.html")
# ---------------- ADD REMINDER ----------------
@app.route("/add", methods=["POST"])
def add_reminder():
    data = request.get_json()
    print("Received:", data)  # DEBUG
    conn = sqlite3.connect("events.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO reminders (datetime, message) VALUES (?, ?)",(data["datetime"], data["message"]))
    conn.commit()
    conn.close()
    return jsonify({"status": "added"})
# ---------------- GET ALL REMINDERS ----------------
@app.route("/get")
def get_reminders():
    conn = sqlite3.connect("events.db")
    cursor = conn.cursor()
    cursor.execute("SELECT id, datetime, message FROM reminders")
    rows = cursor.fetchall()
    conn.close()
    reminders = []
    for r in rows:
        reminders.append({"id": r[0],"datetime": r[1],"message": r[2]})
    return jsonify(reminders)
# ---------------- GET REMINDERS BY MONTH ----------------
@app.route("/get_by_month")
def get_by_month():
    year = request.args.get("year")
    month = request.args.get("month")
    conn = sqlite3.connect("events.db")
    cursor = conn.cursor()
    cursor.execute("""SELECT id, datetime, message FROM reminders WHERE strftime('%Y', datetime) = ? AND strftime('%m', datetime) = ? """, (year, month))
    rows = cursor.fetchall()
    conn.close()
    reminders = []
    for r in rows:
        reminders.append({"id": r[0],"datetime": r[1],"message": r[2]})
    return jsonify(reminders)
# ---------------- DELETE REMINDER ----------------
@app.route("/delete/<int:id>", methods=["DELETE"])
def delete_reminder(id):
    conn = sqlite3.connect("events.db")
    cursor = conn.cursor()
    cursor.execute("DELETE FROM reminders WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    return jsonify({"status": "deleted"})
# ---------------- EDIT REMINDER ----------------
@app.route("/edit/<int:id>", methods=["PUT"])
def edit_reminder(id):
    data = request.json
    conn = sqlite3.connect("events.db")
    cursor = conn.cursor()
    cursor.execute("""UPDATE reminders SET datetime = ?, message = ? WHERE id = ? """, (data["datetime"], data["message"], id))
    conn.commit()
    conn.close()
    return jsonify({"status": "updated"})
# ---------------- RUN APP ----------------
if __name__ == "__main__":
    app.run(debug=True)