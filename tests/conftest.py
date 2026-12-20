from uuid import uuid4

import pytest
from pymongo import MongoClient

from app.database import setup


@pytest.fixture
def db():
    with MongoClient(
        "mongodb://127.0.0.1:27017", serverSelectionTimeoutMS=3000
    ) as client:
        name = "salesdb_test_" + uuid4().hex
        try:
            setup(client[name])
            yield client[name]
        finally:
            client.drop_database(name)
