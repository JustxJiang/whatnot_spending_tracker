from flask import Flask, request, render_template, redirect, url_for  # saves memory
import sqlite3

app = Flask(__name__)

# creates database/table
def init_db(): 
    conn = sqlite3.connect("bids.db") # makes the file bids.db
    conn.execute("""
                       CREATE TABLE IF NOT EXISTS bids(
                       id INTEGER PRIMARY KEY AUTOINCREMENT, 
                       item TEXT, 
                       amount REAL)
                       """)  # easier to read (triple quote for multilines)
    
    conn.commit() # saves 
    conn.close() # close connection


# main page 
@app.route("/", methods=["GET"]) # reminder to self: GET = show data , POST = receive form data
def home(): 
    init_db() # makes sure theres database if none
    with sqlite3.connect("bids.db") as conn: 
        total = conn.execute("SELECT SUM(amount) FROM bids").fetchone()[0] or 0 # fetchone() returns total number or 0 if no bids 
   
    return render_template("home.html", total=total) 

@app.route("/details", methods=["GET", "POST"]) 
def details():
    init_db()

    # form
    if request.method =="POST": 
        item = request.form["item"]
        amount = float(request.form["amount"])

        # adds new bid
        with sqlite3.connect("bids.db") as conn: 
            conn.execute("INSERT INTO bids (item, amount) VALUES (?, ?)",
                               (item, amount))
            conn.commit()
        return redirect(url_for("details"))

    # get totals and list all bids 
    with sqlite3.connect("bids.db") as conn: 
        total = conn.execute("SELECT SUM(amount) FROM bids").fetchone()[0] or 0 # fetchone() returns total number or 0 if no bids 
        rows = conn.execute("SELECT id, item, amount FROM bids").fetchall() # gets all rows 

    return render_template("details.html", total=total, rows=rows)

@app.route("/delete/<int:bid_id>", methods = ["POST"])
def delete_bid(bid_id): 
    with sqlite3.connect("bids.db") as conn: 
        conn.execute("DELETE FROM bids WHERE id = ?", (bid_id,))
        conn.commit()
    return redirect(url_for("details"))

@app.route("/update/<int:bid_id>", methods=["POST"])
def update_bid(bid_id):
    item = request.form["item"]
    amount = float(request.form["amount"])
    with sqlite3.connect("bids.db") as conn:
        conn.execute("UPDATE bids SET item = ?, amount = ? WHERE id = ?", (item, amount, bid_id))
        conn.commit()
    return redirect(url_for("details"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080, debug=True)