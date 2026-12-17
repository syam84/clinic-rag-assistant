from core.security import hash_password, verify_password

def test_hash_password():
    password = "mysecretpassword"
    hashed_password = hash_password(password)

    assert hashed_password != password
    assert verify_password(password, hashed_password)

def test_wrong_password_fails_verification():
    hashed_password = hash_password("mysecretpassword")

    assert verify_password("wrongpassword", hashed_password) is False


def test_same_password_generates_different_hashes():
    password = "mysecretpassword"

    hash1 = hash_password(password)
    hash2 = hash_password(password)

    assert hash1 != hash2
    assert verify_password(password, hash1)
    assert verify_password(password, hash2)
