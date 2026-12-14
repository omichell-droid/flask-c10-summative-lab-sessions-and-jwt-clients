#!/usr/bin/env python3
from random import choice, randint

from faker import Faker

from app import app
from config import db
from models import Note, User
from schemas import CATEGORIES

fake = Faker()
SEED_PASSWORD = "password123"

with app.app_context():
    print("Clearing old data...")
    Note.query.delete()
    User.query.delete()

    print("Creating users...")
    users = []
    for username in ["demo", "alice", "bob"]:
        user = User(username=username)
        user.password_hash = SEED_PASSWORD
        users.append(user)
    db.session.add_all(users)
    db.session.commit()

    print("Creating notes...")
    notes = [
        Note(
            title=fake.sentence(nb_words=4).rstrip("."),
            content=fake.paragraph(nb_sentences=3),
            category=choice(CATEGORIES),
            user_id=user.id,
        )
        for user in users
        for _ in range(randint(8, 15))
    ]
    db.session.add_all(notes)
    db.session.commit()

    print(f"Seeded {len(users)} users and {len(notes)} notes. Password for all: {SEED_PASSWORD}")
