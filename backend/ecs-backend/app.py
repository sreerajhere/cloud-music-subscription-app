from flask import Flask, request, jsonify
from flask_cors import CORS
import boto3
from boto3.dynamodb.conditions import Attr
from dotenv import load_dotenv
import os

load_dotenv()

app = Flask(__name__)
CORS(app)

REGION = os.getenv("AWS_REGION")
BUCKET_NAME = os.getenv("S3_BUCKET")

dynamodb = boto3.resource("dynamodb", region_name=REGION)

music_table = dynamodb.Table("music")
login_table = dynamodb.Table("login")
subscriptions_table = dynamodb.Table("subscriptions")

s3_client = boto3.client("s3", region_name=REGION)


def get_image_url(song):
    try:
        image_name = song["image_url"].split("/")[-1]

        return s3_client.generate_presigned_url(
            ClientMethod="get_object",
            Params={
                "Bucket": BUCKET_NAME,
                "Key": image_name
            },
            ExpiresIn=3600
        )
    except Exception:
        return ""


@app.route("/")
def home():
    return jsonify({"message": "Cloud Music API is running"})


@app.route("/register", methods=["POST"])
def register():
    data = request.json

    email = data.get("email")
    user_name = data.get("user_name")
    password = data.get("password")

    existing_user = login_table.get_item(Key={"email": email})

    if "Item" in existing_user:
        return jsonify({"message": "The email already exists"}), 400

    login_table.put_item(
        Item={
            "email": email,
            "user_name": user_name,
            "password": password
        }
    )

    return jsonify({"message": "Registration successful"})


@app.route("/login", methods=["POST"])
def login():
    data = request.json

    email = data.get("email")
    password = data.get("password")

    response = login_table.get_item(Key={"email": email})

    if "Item" not in response:
        return jsonify({"message": "email or password is invalid"}), 401

    user = response["Item"]

    if user["password"] != password:
        return jsonify({"message": "email or password is invalid"}), 401

    return jsonify({
        "message": "Login successful",
        "user_name": user["user_name"]
    })


@app.route("/search", methods=["GET"])
def search_music():
    title = request.args.get("title", "").strip()
    year = request.args.get("year", "").strip()
    artist = request.args.get("artist", "").strip()
    album = request.args.get("album", "").strip()

    filter_expression = None

    if title:
        filter_expression = Attr("title").contains(title)

    if year:
        condition = Attr("year").eq(year)
        filter_expression = condition if filter_expression is None else filter_expression & condition

    if artist:
        condition = Attr("artist").contains(artist)
        filter_expression = condition if filter_expression is None else filter_expression & condition

    if album:
        condition = Attr("album").contains(album)
        filter_expression = condition if filter_expression is None else filter_expression & condition

    if filter_expression is None:
        return jsonify([])

    response = music_table.scan(FilterExpression=filter_expression)
    songs = response.get("Items", [])

    for song in songs:
        song["image_url"] = get_image_url(song)

    return jsonify(songs)


@app.route("/subscribe", methods=["POST"])
def subscribe():
    data = request.json

    user_email = data.get("user_email")
    song_id = data.get("song_id")

    response = music_table.scan(
        FilterExpression=Attr("song_id").eq(song_id)
    )

    songs = response.get("Items", [])

    if not songs:
        return jsonify({"message": "Song not found"}), 404

    song = songs[0]

    subscriptions_table.put_item(
        Item={
            "user_email": user_email,
            "song_id": song["song_id"],
            "title": song["title"],
            "artist": song["artist"],
            "album": song["album"],
            "year": song["year"],
            "image_url": song["image_url"]
        }
    )

    return jsonify({"message": "Subscription added"})


@app.route("/subscriptions/<email>", methods=["GET"])
def get_subscriptions(email):
    response = subscriptions_table.scan(
        FilterExpression=Attr("user_email").eq(email)
    )

    songs = response.get("Items", [])

    for song in songs:
        song["image_url"] = get_image_url(song)

    return jsonify(songs)


@app.route("/unsubscribe", methods=["DELETE"])
def unsubscribe():
    data = request.json

    user_email = data.get("user_email")
    song_id = data.get("song_id")

    subscriptions_table.delete_item(
        Key={
            "user_email": user_email,
            "song_id": song_id
        }
    )

    return jsonify({"message": "Subscription removed"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)