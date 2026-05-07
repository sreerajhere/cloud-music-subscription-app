import boto3

# Connecting to DynamoDB in the us-east-1 region
dynamodb = boto3.client('dynamodb', region_name='us-east-1')


# =====================================================
# Music Table
# This table stores all song information from the dataset
# artist = partition key
# title_year = sort key to avoid duplicate song names
# =====================================================

try:
    dynamodb.create_table(
        TableName='music',

        KeySchema=[
            {
                'AttributeName': 'artist',
                'KeyType': 'HASH'
            },
            {
                'AttributeName': 'title_year',
                'KeyType': 'RANGE'
            }
        ],

        AttributeDefinitions=[
            {
                'AttributeName': 'artist',
                'AttributeType': 'S'
            },
            {
                'AttributeName': 'title_year',
                'AttributeType': 'S'
            },
            {
                'AttributeName': 'album',
                'AttributeType': 'S'
            },
            {
                'AttributeName': 'year',
                'AttributeType': 'S'
            }
        ],

        BillingMode='PAY_PER_REQUEST',

        # Global secondary index added for album and year searches
        GlobalSecondaryIndexes=[
            {
                'IndexName': 'album-year-index',

                'KeySchema': [
                    {
                        'AttributeName': 'album',
                        'KeyType': 'HASH'
                    },
                    {
                        'AttributeName': 'year',
                        'KeyType': 'RANGE'
                    }
                ],

                'Projection': {
                    'ProjectionType': 'ALL'
                }
            }
        ]
    )

    print("Music table created successfully.")

except dynamodb.exceptions.ResourceInUseException:
    print("Music table already exists.")


# =====================================================
# Login Table
# Stores user login and registration details
# =====================================================

try:
    dynamodb.create_table(
        TableName='login',

        KeySchema=[
            {
                'AttributeName': 'email',
                'KeyType': 'HASH'
            }
        ],

        AttributeDefinitions=[
            {
                'AttributeName': 'email',
                'AttributeType': 'S'
            }
        ],

        BillingMode='PAY_PER_REQUEST'
    )

    print("Login table created successfully.")

except dynamodb.exceptions.ResourceInUseException:
    print("Login table already exists.")


# =====================================================
# Subscriptions Table
# Keeps track of songs subscribed by each user
# =====================================================

try:
    dynamodb.create_table(
        TableName='subscriptions',

        KeySchema=[
            {
                'AttributeName': 'user_email',
                'KeyType': 'HASH'
            },
            {
                'AttributeName': 'song_id',
                'KeyType': 'RANGE'
            }
        ],

        AttributeDefinitions=[
            {
                'AttributeName': 'user_email',
                'AttributeType': 'S'
            },
            {
                'AttributeName': 'song_id',
                'AttributeType': 'S'
            }
        ],

        BillingMode='PAY_PER_REQUEST'
    )

    print("Subscriptions table created successfully.")

except dynamodb.exceptions.ResourceInUseException:
    print("Subscriptions table already exists.")