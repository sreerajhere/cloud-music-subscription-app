import boto3

# Connecting to the login table
dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
login_table = dynamodb.Table('login')

student_id = "s4107873"
first_name = "Sreeraj"
last_name = "Raju"

for i in range(10):
    email = f"{student_id}{i}@student.rmit.edu.au"
    user_name = f"{first_name}{last_name}{i}"

    # Password pattern follows the assignment table
    password = ''.join(str((i + j) % 10) for j in range(6))

    login_table.put_item(
        Item={
            'email': email,
            'user_name': user_name,
            'password': password
        }
    )

print("10 login users inserted successfully.")