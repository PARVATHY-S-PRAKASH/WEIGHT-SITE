from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import WeightEntry
from .forms import WeightEntryForm, DateRangeForm
import datetime
from django.core.paginator import Paginator

# Home page (shows user's weights)

@login_required
def home(request):
    weights = WeightEntry.objects.filter(user=request.user).order_by('-date')
    paginator = Paginator(weights, 5)  # 5 per page

    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'today/home.html', {'page_obj': page_obj})
# Signup page
def signup(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)  # auto login after signup
            return redirect('add_weight')  # ⬅ redirect to add weight
    else:
        form = UserCreationForm()
    return render(request, 'registration/signup.html', {'form': form})

# Add weight
@login_required
def add_weight(request):
    today = datetime.date.today()
    already_added = WeightEntry.objects.filter(user=request.user, date=today).exists()

    if already_added:
        messages.error(request, "You already added your weight for today.")
        return redirect('home')

    if request.method == 'POST':
        form = WeightEntryForm(request.POST)
        if form.is_valid():
            entry = form.save(commit=False)
            entry.user = request.user
            entry.date = today
            entry.save()
            messages.success(request, "Weight added successfully.")
            return redirect('home')
    else:
        form = WeightEntryForm()

    return render(request, 'today/add_weight.html', {'form': form})

# Edit weight
@login_required
def edit_weight(request, pk):
    weight = get_object_or_404(WeightEntry, pk=pk, user=request.user)
    if request.method == 'POST':
        form = WeightEntryForm(request.POST, instance=weight)
        if form.is_valid():
            form.save()
            messages.success(request, "Weight updated successfully.")
            return redirect('home')
    else:
        form = WeightEntryForm(instance=weight)
    return render(request, 'today/edit_weight.html', {'form': form})

# Delete weight

@login_required
def delete_weight(request, pk):
    weight = get_object_or_404(WeightEntry, pk=pk, user=request.user)
    if request.method == 'POST':
        weight.delete()
        messages.success(request, "Weight entry deleted.")
        return redirect('home')
    return render(request, 'today/delete_weight.html', {'weight': weight})


# Check weight loss between two dates

from .forms import WeightLossForm

@login_required
def weight_loss(request):
    result = None
    if request.method == 'POST':
        form = WeightLossForm(request.POST)
        if form.is_valid():
            start = form.cleaned_data['start_date']
            end = form.cleaned_data['end_date']
            user_weights = WeightEntry.objects.filter(user=request.user, date__range=(start, end)).order_by('date')

            if user_weights.exists():
                first = user_weights.first().weight
                last = user_weights.last().weight
                result = round(first - last, 2)
    else:
        form = WeightLossForm()
    
    return render(request, 'today/weight_loss.html', {'form': form, 'result': result})
