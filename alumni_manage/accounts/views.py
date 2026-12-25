from django.contrib.auth import login
from django.shortcuts import redirect, render
from .forms import AlumniRegistrationForm


def register(request):
    if request.method == 'POST':
        form = AlumniRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            return redirect('directory_search')
    else:
        form = AlumniRegistrationForm()
    return render(request, 'accounts/register.html', {'form': form})
