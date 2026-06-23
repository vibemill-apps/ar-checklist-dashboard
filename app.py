import os
from flask import Flask, render_template, request, redirect, url_for, jsonify
from datetime import datetime

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev")

# In-memory storage for items
items = []
next_id = 1

# Pre-populate with some example items (from the news context)
seeds = [
    {"id": 0, "title": "Pick up milk at the store entrance", "location": "Grocery Store Entrance", "done": False, "created_at": datetime.now().isoformat()},
    {"id": 1, "title": "Grab dumbbells from the gym rack", "location": "Gym - Free Weights Area", "done": False, "created_at": datetime.now().isoformat()},
    {"id": 2, "title": "Return library book by the front desk", "location": "Library Lobby", "done": False, "created_at": datetime.now().isoformat()},
    {"id": 3, "title": "Check mail at the dorm mailbox", "location": "Dorm Hallway", "done": True, "created_at": datetime.now().isoformat()},
]

for s in seeds:
    s["id"] = next_id
    next_id += 1
    items.append(s)

@app.route("/")
def index():
    # Optional filter by location
    location_filter = request.args.get("location", "")
    # Sort: undone first, then by id
    filtered = items
    if location_filter:
        filtered = [i for i in items if location_filter.lower() in i["location"].lower()]
    sorted_items = sorted(filtered, key=lambda x: (x["done"], -x["id"]))
    # Collect distinct locations for filter dropdown
    locations = sorted(set(i["location"] for i in items))
    return render_template("index.html", items=sorted_items, locations=locations, current_location=location_filter)

@app.route("/items", methods=["POST"])
def add_item():
    global next_id
    title = request.form.get("title", "").strip()
    location = request.form.get("location", "").strip()
    if title:
        new_item = {
            "id": next_id,
            "title": title,
            "location": location if location else "Unspecified",
            "done": False,
            "created_at": datetime.now().isoformat()
        }
        items.append(new_item)
        next_id += 1
    return redirect(url_for("index"))

@app.route("/items/<int:item_id>/delete", methods=["POST"])
def delete_item(item_id):
    global items
    items = [i for i in items if i["id"] != item_id]
    return redirect(url_for("index"))

@app.route("/items/<int:item_id>/toggle", methods=["POST"])
def toggle_item(item_id):
    for i in items:
        if i["id"] == item_id:
            i["done"] = not i["done"]
            break
    return redirect(url_for("index"))

@app.route("/items/<int:item_id>/edit", methods=["POST"])
def edit_item(item_id):
    title = request.form.get("title", "").strip()
    location = request.form.get("location", "").strip()
    for i in items:
        if i["id"] == item_id:
            if title:
                i["title"] = title
            if location:
                i["location"] = location
            break
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=True)
# fix later
