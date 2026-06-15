from database.crud import (

    create_user,

    authenticate_user

)

create_user(

    "admin",

    "admin123"

)

user = authenticate_user(

    "admin",

    "admin123"

)

print(user.username)