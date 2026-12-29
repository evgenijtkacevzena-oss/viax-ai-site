import unittest

from fastapi import HTTPException

from support_api import OWNER_ID, _identity, _ticket_access


class FakeResult:
    def __init__(self, row):
        self.row = row

    def fetchone(self):
        return self.row


class FakeConnection:
    def __init__(self, row):
        self.row = row

    def execute(self, query, params):
        return FakeResult(self.row)


class SupportAuthorizationTests(unittest.TestCase):
    def verify(self, token):
        if token == "invalid":
            raise HTTPException(status_code=401, detail="invalid")
        return int(token)

    def test_owner_identity_is_server_determined(self):
        self.assertEqual(_identity(str(OWNER_ID), self.verify), (OWNER_ID, True))

    def test_regular_user_identity(self):
        self.assertEqual(_identity("123456", self.verify), (123456, False))

    def test_invalid_telegram_data_is_rejected(self):
        with self.assertRaises(HTTPException) as raised:
            _identity("invalid", self.verify)
        self.assertEqual(raised.exception.status_code, 401)

    def test_user_can_open_own_ticket(self):
        row = {"id": 7, "user_id": 123456, "subject": "Help"}
        result = _ticket_access(FakeConnection(row), 7, 123456, False)
        self.assertEqual(result["id"], 7)

    def test_user_cannot_open_another_users_ticket(self):
        row = {"id": 7, "user_id": 999999, "subject": "Private"}
        with self.assertRaises(HTTPException) as raised:
            _ticket_access(FakeConnection(row), 7, 123456, False)
        self.assertEqual(raised.exception.status_code, 404)

    def test_owner_can_open_any_ticket(self):
        row = {"id": 7, "user_id": 999999, "subject": "Private"}
        result = _ticket_access(FakeConnection(row), 7, OWNER_ID, True)
        self.assertEqual(result["user_id"], 999999)


if __name__ == "__main__":
    unittest.main()
