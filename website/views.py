from django.shortcuts import render , redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages


def home(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request , user)
            messages.success(request, "You're username/password not available")
            return redirect ('login')
        else:
            messages.success(request, "Server not available")
            return redirect ('home')
    else:
        return render(request, 'homelogin.html', {})


def login_user(request):
    return render(request, 'adminpanel.html', {})

    


   

def logout_user(request):
    logout(request)
    messages.success(request, 'go to home page')
    return redirect ('home')


   






