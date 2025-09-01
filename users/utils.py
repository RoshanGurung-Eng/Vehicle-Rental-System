from django.contrib.auth.hashers import make_password
from users.models import UserDetails
from rest_framework.exceptions import ValidationError

def create_user(username, email, password):
   
    if not username:
        raise ValidationError("Username is required.") 

   
    if not email:
        raise ValidationError("Email is required.") 


    hashed_password = make_password(password)  

    # checking if user already exists
    if UserDetails.objects.filter(email=email).exists():
        raise ValidationError("Email is already taken.")  

    # user details
    user_details, created = UserDetails.objects.get_or_create(
        username=username,
        email=email,
        defaults={'password': hashed_password}  
    )

    return user_details