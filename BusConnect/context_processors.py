from .models import Signup

def user_context(request):
    user_obj = None
    if 'login' in request.session:
        try:
            user_obj = Signup.objects.get(email=request.session['login'])
        except Signup.DoesNotExist:
            pass
    return {
        'user_obj': user_obj
    }
