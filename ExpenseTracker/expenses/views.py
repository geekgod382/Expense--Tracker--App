from django.shortcuts import render, redirect
from .models import Expense, Budget
from .forms import ExpenseForm
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from datetime import datetime
from django.db.models import Sum
import json

# Create your views here.
@login_required
def home(request):
    expenses = Expense.objects.filter(user=request.user)
    total = sum(exp.amount for exp in expenses)

    category_data = expenses.values('category').annotate(total=Sum('amount'))

    categories = [entry['category'] for entry in category_data]
    totals = [entry['total'] for entry in category_data]

    # Calculate monthly total
    current_month = timezone.now().month
    current_year = timezone.now().year
    monthly_expenses = expenses.filter(date__month=current_month, date__year=current_year)
    monthly_total = sum(exp.amount for exp in monthly_expenses)

    # Budget info (simple per-user budget applied to current month)
    budget_amount = None
    budget_progress = None
    budget_remaining = None
    try:
        budget = Budget.objects.get(user=request.user)
        budget_amount = budget.amount
        if budget_amount and budget_amount > 0:
            budget_progress = min(int((monthly_total / budget_amount) * 100), 100)
            budget_remaining = budget_amount - monthly_total
    except Budget.DoesNotExist:
        budget_amount = None

    return render(request, 'expenses/home.html', {
        'expenses': expenses,
        'total': total,
        'monthly_total': monthly_total,
        'totals_json': json.dumps(totals),
        'categories_json': json.dumps(categories),
        'budget_amount': budget_amount,
        'budget_progress': budget_progress,
        'budget_remaining': budget_remaining,
    })

@login_required
def add_expense(request):
    if request.method == 'POST':
        form = ExpenseForm(request.POST)
        if form.is_valid():
            exp = form.save(commit=False)
            exp.user = request.user
            exp.save()
            return redirect('expense:home')
    else:
        form = ExpenseForm()
    return render(request, 'expenses/add_expense.html', {'form': form, 'is_edit': False})

@login_required
def logout(request):
    return render(request, 'expenses/logout.html')

@login_required
def delete(request, expense_id):
    try:
        expense = Expense.objects.get(id=expense_id, user=request.user)
        expense.delete()
        return redirect('expense:home')
    except Expense.DoesNotExist:
        return redirect('expense:home')


@login_required
def edit_expense(request, expense_id):
    try:
        expense = Expense.objects.get(id=expense_id, user=request.user)
    except Expense.DoesNotExist:
        return redirect('expense:home')

    if request.method == 'POST':
        form = ExpenseForm(request.POST, instance=expense)
        if form.is_valid():
            form.save()
            return redirect('expense:home')
    else:
        form = ExpenseForm(instance=expense)

    return render(request, 'expenses/add_expense.html', {'form': form, 'is_edit': True})


@login_required
def set_budget(request):
    if request.method == 'POST':
        raw_amount = request.POST.get('budget_amount')
        try:
            amount = int(raw_amount)
        except (TypeError, ValueError):
            amount = None

        if amount is not None and amount >= 0:
            budget, _ = Budget.objects.get_or_create(user=request.user)
            budget.amount = amount
            budget.save()

    return redirect('expense:home')
