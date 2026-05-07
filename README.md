# Cloud Music Subscription App

AWS cloud-based music subscription web application for Assessment 2.

## AWS Services Used

- Amazon S3 for artist image storage
- Amazon DynamoDB for login, music, and subscription data
- Amazon EC2 backend deployment
- Amazon ECS Fargate container deployment
- Amazon ECR for Docker image storage
- AWS Lambda and API Gateway for serverless backend

## Project Structure

- backend/ec2-backend: EC2 Flask backend
- backend/ecs-backend: ECS containerised Flask backend
- backend/lambda-backend: Lambda backend function
- frontend: HTML, CSS, and JavaScript frontend
- scripts: DynamoDB and S3 setup scripts
- data: song dataset
- screenshots: deployment and testing evidence
- report: final report
- worklog: group work log

## Main Features

- User login and registration
- Music search by title, artist, year, and album
- Subscribe to music
- Remove subscriptions
- Artist images loaded from S3
