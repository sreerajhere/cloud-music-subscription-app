import json
import boto3
import requests
from io import BytesIO

# Connecting to the S3 bucket used for storing album images
s3 = boto3.client('s3', region_name='us-east-1')

bucket_name = 'sreeraj-cloud-music-2026-31'

# Opening the song dataset
with open('data/2026a2_songs.json', 'r', encoding='utf-8') as file:
    data = json.load(file)

songs = data['songs']

uploaded = 0

for song in songs:
    try:
        image_url = song['img_url']

        # Extracting the image file name from the URL
        image_name = image_url.split("/")[-1]

        # Downloading the image
        response = requests.get(image_url)

        # Uploading image into the S3 bucket
        s3.upload_fileobj(
            BytesIO(response.content),
            bucket_name,
            image_name,
            ExtraArgs={'ContentType': 'image/jpeg'}
        )

        uploaded += 1
        print(f"Uploaded: {image_name}")

    except Exception as e:
        print(f"Upload failed: {e}")

print(f"\n{uploaded} images uploaded successfully.")