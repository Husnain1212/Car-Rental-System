from carrental.user import ROLE_ADMIN, ROLE_CUSTOMER, User


class Accounts:
    """Creates and checks the login accounts."""

    def __init__(self, handler):
        """Load all accounts from users.csv."""
        self.handler = handler
        self.users = handler.load_users()

    def has_users(self):
        """Return True if at least one account exists."""
        return bool(self.users)

    def find_user(self, username):
        """Return the account with this username, or None."""
        username = username.strip().lower()
        for user in self.users:
            if user.username == username:
                return user
        return None

    def add_user(self, username, full_name, role, password):
        """Create an account of any role and save it."""
        if self.find_user(username):
            raise ValueError("This username is already taken.")
        user = User.create(username, full_name, role, password)
        self.users.append(user)
        self.handler.save_users(self.users)
        return user

    def create_admin(self, username, full_name, password):
        """Create an administrator account."""
        return self.add_user(username, full_name, ROLE_ADMIN, password)

    def register_customer(self, username, full_name, password):
        """Create a customer account."""
        return self.add_user(username, full_name, ROLE_CUSTOMER, password)

    def authenticate(self, username, password):
        """Return the user if the login is correct, else raise an error."""
        user = self.find_user(username)
        if user is None or not user.verify_password(password):
            raise ValueError("Wrong username or password.")
        return user
