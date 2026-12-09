class User:
    def __init__(self, name, email, password, role="Member", phone="", skills=""):
        self.name = name
        self.email = email
        self.password = password
        self.role = role
        self.phone = phone
        self.skills = skills
