import os
from pymongo import MongoClient
from pymongo.errors import CollectionInvalid, OperationFailure


MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
DB_NAME = os.getenv("MONGO_DB_NAME", "plant_nursery")


def create_collection_with_validator(db, name, validator):
    if name in db.list_collection_names():
        try:
            db.command("collMod", name, validator=validator)
            print(f"Updated validator: {name}")
        except OperationFailure:
            print(f"Collection exists (validator unchanged): {name}")
        return db[name]

    try:
        db.create_collection(name, validator=validator)
        print(f"Created collection: {name}")
    except CollectionInvalid:
        print(f"Collection already exists: {name}")
    return db[name]


def main():
    client = MongoClient(MONGO_URI)
    db = client[DB_NAME]

    user_registration_validator = {
        "$jsonSchema": {
            "bsonType": "object",
            "required": [
                "name",
                "username",
                "contact",
                "email",
                "city",
                "taluka",
                "district",
                "password_hash",
                "created_at",
            ],
            "properties": {
                "name": {"bsonType": "string"},
                "username": {"bsonType": "string"},
                "contact": {"bsonType": "string"},
                "email": {"bsonType": "string"},
                "city": {"bsonType": "string"},
                "taluka": {"bsonType": "string"},
                "district": {"bsonType": "string"},
                "password_hash": {"bsonType": "string"},
                "created_at": {"bsonType": "date"},
            },
        }
    }

    user_login_validator = {
        "$jsonSchema": {
            "bsonType": "object",
            "required": ["username", "password_hash", "created_at"],
            "properties": {
                "username": {"bsonType": "string"},
                "password_hash": {"bsonType": "string"},
                "created_at": {"bsonType": "date"},
            },
        }
    }

    order_validator = {
        "$jsonSchema": {
            "bsonType": "object",
            "required": [
                "username",
                "customer_name",
                "contact",
                "email",
                "plant_id",
                "plant_name",
                "unit_price",
                "quantity",
                "total_price",
                "address",
                "status",
                "created_at",
            ],
            "properties": {
                "username": {"bsonType": "string"},
                "customer_name": {"bsonType": "string"},
                "contact": {"bsonType": "string"},
                "email": {"bsonType": "string"},
                "plant_id": {"bsonType": "string"},
                "plant_name": {"bsonType": "string"},
                "unit_price": {"bsonType": ["int", "long", "double", "decimal"]},
                "quantity": {"bsonType": ["int", "long"]},
                "total_price": {"bsonType": ["int", "long", "double", "decimal"]},
                "address": {"bsonType": "string"},
                "status": {"bsonType": "string"},
                "created_at": {"bsonType": "date"},
            },
        }
    }

    plants_validator = {
        "$jsonSchema": {
            "bsonType": "object",
            "required": ["plant_id", "name", "description", "price", "active"],
            "properties": {
                "plant_id": {"bsonType": "string"},
                "name": {"bsonType": "string"},
                "description": {"bsonType": "string"},
                "price": {"bsonType": ["int", "long", "double", "decimal"]},
                "active": {"bsonType": "bool"},
            },
        }
    }

    admin_users_validator = {
        "$jsonSchema": {
            "bsonType": "object",
            "required": ["username", "password", "role", "created_at"],
            "properties": {
                "username": {"bsonType": "string"},
                "password": {"bsonType": "string"},
                "role": {"bsonType": "string"},
                "created_at": {"bsonType": "date"},
            },
        }
    }

    user_registration = create_collection_with_validator(
        db, "user_registration", user_registration_validator
    )
    user_login = create_collection_with_validator(db, "user_login", user_login_validator)
    order = create_collection_with_validator(db, "order", order_validator)
    plants = create_collection_with_validator(db, "plants", plants_validator)
    admin_users = create_collection_with_validator(
        db, "admin_users", admin_users_validator
    )

    user_registration.create_index("username", unique=True, name="uq_user_registration_username")
    user_registration.create_index("email", unique=True, name="uq_user_registration_email")
    user_login.create_index("username", unique=True, name="uq_user_login_username")
    order.create_index("username", name="idx_order_username")
    order.create_index("plant_id", name="idx_order_plant_id")
    order.create_index("created_at", name="idx_order_created_at")
    plants.create_index("plant_id", unique=True, name="uq_plants_plant_id")
    plants.create_index("name", unique=True, name="uq_plants_name")
    admin_users.create_index("username", unique=True, name="uq_admin_users_username")

    print(f"\nDatabase initialized successfully: {DB_NAME}")
    print("Collections ready:")
    print("- user_registration")
    print("- user_login")
    print("- order")
    print("- plants")
    print("- admin_users")


if __name__ == "__main__":
    main()
