import json
import os
import boto3
from boto3.dynamodb.conditions import Attr

REGION = os.environ.get("AWS_REGION", "us-east-1")
BUCKET_NAME = os.environ.get("S3_BUCKET", "sreeraj-cloud-music-2026-31")

dynamodb = boto3.resource("dynamodb", region_name=REGION)

music_table = dynamodb.Table("music")
login_table = dynamodb.Table("login")
subscriptions_table = dynamodb.Table("subscriptions")

s3_client = boto3.client("s3", region_name=REGION)


def response(status_code, body):
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Headers": "Content-Type",
            "Access-Control-Allow-Methods": "GET,POST,DELETE,OPTIONS"
        },
        "body": json.dumps(body)
    }


def get_body(event):
    if not event.get("body"):
        return {}

    try:
        return json.loads(event["body"])
    except Exception:
        return {}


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


def lambda_handler(event, context):
    method = event.get("httpMethod", "")
    path = event.get("path", "")

    if method == "OPTIONS":
        return response(200, {"message": "CORS check passed"})

    if path == "/" and method == "GET":
        return response(200, {"message": "Cloud Music Lambda API is running"})

    if path == "/register" and method == "POST":
        data = get_body(event)

        email = data.get("email")
        user_name = data.get("user_name")
        password = data.get("password")

        existing_user = login_table.get_item(Key={"email": email})

        if "Item" in existing_user:
            return response(400, {"message": "The email already exists"})

        login_table.put_item(
            Item={
                "email": email,
                "user_name": user_name,
                "password": password
            }
        )

        return response(200, {"message": "Registration successful"})

    if path == "/login" and method == "POST":
        data = get_body(event)

        email = data.get("email")
        password = data.get("password")

        user_response = login_table.get_item(Key={"email": email})

        if "Item" not in user_response:
            return response(401, {"message": "email or password is invalid"})

        user = user_response["Item"]

        if user["password"] != password:
            return response(401, {"message": "email or password is invalid"})

        return response(200, {
            "message": "Login successful",
            "user_name": user["user_name"]
        })

    if path == "/search" and method == "GET":
        params = event.get("queryStringParameters") or {}

        title = params.get("title", "").strip()
        year = params.get("year", "").strip()
        artist = params.get("artist", "").strip()
        album = params.get("album", "").strip()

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
            return response(200, [])

        scan_response = music_table.scan(FilterExpression=filter_expression)
        songs = scan_response.get("Items", [])

        for song in songs:
            song["image_url"] = get_image_url(song)

        return response(200, songs)

    if path == "/subscribe" and method == "POST":
        data = get_body(event)

        user_email = data.get("user_email")
        song_id = data.get("song_id")

        song_response = music_table.scan(
            FilterExpression=Attr("song_id").eq(song_id)
        )

        songs = song_response.get("Items", [])

        if not songs:
            return response(404, {"message": "Song not found"})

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

        return response(200, {"message": "Subscription added"})

    if path.startswith("/subscriptions/") and method == "GET":
        email = path.replace("/subscriptions/", "")

        sub_response = subscriptions_table.scan(
            FilterExpression=Attr("user_email").eq(email)
        )

        songs = sub_response.get("Items", [])

        for song in songs:
            song["image_url"] = get_image_url(song)

        return response(200, songs)

    if path == "/unsubscribe" and method == "DELETE":
        data = get_body(event)

        user_email = data.get("user_email")
        song_id = data.get("song_id")

        subscriptions_table.delete_item(
            Key={
                "user_email": user_email,
                "song_id": song_id
            }
        )

        return response(200, {"message": "Subscription removed"})

    return response(404, {"message": "Route not found"})