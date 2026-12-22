from django.contrib.auth.forms import UserCreationForm
from .models import User


class StudentSignUpForm(UserCreationForm):
    class Meta:
        model = User
        fields = (
            'username',
            'first_name',
            'last_name',
            'email',
            'password1',
            'password2',
        )

    def save(self, commit=True):
        user = super().save(commit=False)

        # Public signup users will always be students
        user.role = 'student'

        if commit:
            user.save()

        return user
    