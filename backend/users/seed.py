from django.contrib.auth import get_user_model
from django.db import transaction

User = get_user_model()


@transaction.atomic
def seed_users():

    users = [
        {
            "username": "rahul.sharma",
            "email": "rahul.sharma@example.com",
            "first_name": "Rahul",
            "last_name": "Sharma",
            "phone_number": "9876543210",
            "city": "Pune",
            "password": "Rahul@123",
        },
        {
            "username": "priya.patil",
            "email": "priya.patil@example.com",
            "first_name": "Priya",
            "last_name": "Patil",
            "phone_number": "8765432109",
            "city": "Mumbai",
            "password": "Priya@123",
        },
        {
            "username": "amit.deshmukh",
            "email": "amit.deshmukh@example.com",
            "first_name": "Amit",
            "last_name": "Deshmukh",
            "phone_number": "7654321098",
            "city": "Nashik",
            "password": "Amit@123",
        },
        {
            "username": "neha.kulkarni",
            "email": "neha.kulkarni@example.com",
            "first_name": "Neha",
            "last_name": "Kulkarni",
            "phone_number": "9123456780",
            "city": "Nagpur",
            "password": "Neha@123",
        },
        {
            "username": "rohan.joshi",
            "email": "rohan.joshi@example.com",
            "first_name": "Rohan",
            "last_name": "Joshi",
            "phone_number": "6789012345",
            "city": "Bengaluru",
            "password": "Rohan@123",
        },
    ]

    for data in users:

        if User.objects.filter(username=data["username"]).exists():
            print(f"User {data['username']} already exists. Skipping.")
            continue

        password = data.pop("password")

        user = User.objects.create_user(
            **data,
            password=password
        )

        print(f"Created user: {user.username}")

    print("User seeding completed.")
