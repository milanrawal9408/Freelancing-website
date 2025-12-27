from .views import get_logged_in_user

def logged_in_user(request):
    return {
        "user": get_logged_in_user(request)
    }