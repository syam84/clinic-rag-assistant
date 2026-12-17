class User:
    def __init__(
        self,
        name: str,
        email: str,
        password: str,
        role: str
    ):
        self.name = name
        self.email = email
        self.password = password
        self.role = role