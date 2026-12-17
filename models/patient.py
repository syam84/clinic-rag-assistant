class Patient:

    def __init__(self,  name, age, gender, phone, email=None):
        self.name = name
        self.age = age
        self.gender = gender
        self.phone = phone
        self.email = email

    def __str__(self):
       return ( 
            f" Name: {self.name} |"
            f" Phone: {self.phone} |"
            f" Email: {self.email}"
        )

    @property
    def name(self):
        return self._name
    @name.setter
    def name(self,value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Patient Name cannot be empty")
        self._name = value.strip()

    @property
    def age(self):
        return self._age

    @age.setter
    def age(self,value):
        if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
            raise ValueError('Age must be greater than zero')
        self._age = value

    @property
    def gender(self):
        return self._gender

    @gender.setter
    def gender(self,value):
        genders = ("Male", "Female", "Other")
        if(value != None and value not in genders):
            raise ValueError('Invalid Gender specified')
        self._gender = value

    @property
    def phone(self):
        return self._phone
    @phone.setter
    def phone(self,value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Patient Phone cannot be empty")
        self._phone =  value.strip()

    @property
    def email(self):
        return self._email

    @email.setter
    def email(self, value):
        if value is not None:
            if not isinstance(value, str) or "@" not in value:
                raise ValueError("Invalid email address")

        self._email = value