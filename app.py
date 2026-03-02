from flask import Flask, request, jsonify, render_template
from pymongo import MongoClient
from datetime import datetime, timezone
from dotenv import load_dotenv
import os

load_dotenv()

app = Flask(__name__)

# Connect to MongoDB
client = MongoClient(os.getenv("MONGO_URI"))
db = client[os.getenv("DB_NAME")]
collection = db["events"]


# Home Page
@app.route("/")
def home():
    return render_template("index.html")


# Webhook Receiver
@app.route("/webhook", methods=["POST"])
def webhook():

    payload = request.json
    event_type = request.headers.get("X-GitHub-Event")
    now = datetime.now(timezone.utc)

    if event_type == "push":
        author = payload["pusher"]["name"]
        branch = payload["ref"].split("/")[-1]

        collection.insert_one({
            "type": "push",
            "author": author,
            "to_branch": branch,
            "timestamp": now
        })

    if event_type == "pull_request":
        action = payload["action"]
        author = payload["pull_request"]["user"]["login"]
        from_branch = payload["pull_request"]["head"]["ref"]
        to_branch = payload["pull_request"]["base"]["ref"]

        if action == "opened":
            collection.insert_one({
                "type": "pull_request",
                "author": author,
                "from_branch": from_branch,
                "to_branch": to_branch,
                "timestamp": now
            })

        if action == "closed" and payload["pull_request"]["merged"]:
            collection.insert_one({
                "type": "merge",
                "author": author,
                "from_branch": from_branch,
                "to_branch": to_branch,
                "timestamp": now
            })

    return "", 200


# Fetch Events (No duplicates)
@app.route("/events", methods=["GET"])
def events():

    since = request.args.get("since")
    query = {}

    if since:
        query["timestamp"] = {"$gt": datetime.fromisoformat(since)}

    data = collection.find(query).sort("timestamp", 1)

    result = []

    for item in data:
        result.append({
            "id": str(item["_id"]),
            "type": item["type"],
            "author": item["author"],
            "from_branch": item.get("from_branch"),
            "to_branch": item.get("to_branch"),
            "timestamp": item["timestamp"].isoformat()
        })

    return jsonify(result)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)