import json
import boto3
import uuid

# Connecting to DynamoDB in the same AWS region used for the assignment
dynamodb = boto3.resource('dynamodb', region_name='us-east-1')

# This is the table where all songs from the JSON file will be stored
music_table = dynamodb.Table('music')

# Reading the provided song dataset
with open('data/2026a2_songs.json', 'r', encoding='utf-8') as file:
    data = json.load(file)

songs = data['songs']

count = 0

for song in songs:
    # Each song gets its own ID so repeated titles do not overwrite each other
    song_id = str(uuid.uuid4())

    # Used as the DynamoDB sort key together with artist
    title_year = f"{song['title']}_{song['year']}"

    music_table.put_item(
        Item={
            'song_id': song_id,
            'artist': song['artist'],
            'title_year': title_year,
            'title': song['title'],
            'year': str(song['year']),
            'album': song['album'],
            'image_url': song['img_url']
        }
    )

    count += 1

print(f"{count} songs inserted into the music table.")