from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.views import View
from django.views.generic import ListView, CreateView, TemplateView, DetailView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import reverse_lazy
from django.db.models import Sum
from django.utils import timezone
from .models import Client, Project, Expense, Income, ExpenseCategory, Trainer
from datetime import timedelta, date
import json
import pandas as pd
import io

class AdminRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_authenticated and self.request.user.is_admin()

class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'finance/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user

        # ── Totals ────────────────────────────────────────────────
        total_income = Income.objects.aggregate(total=Sum('amount'))['total'] or 0
        total_expense = Expense.objects.aggregate(total=Sum('amount'))['total'] or 0
        profit_loss = total_income - total_expense

        context['total_income'] = total_income
        context['total_expense'] = total_expense
        context['profit_loss'] = profit_loss

        # ── Day-by-day chart (last 30 days) ───────────────────────
        today = timezone.localdate()
        days_30 = [today - timedelta(days=i) for i in range(29, -1, -1)]

        # Aggregate expenses per day (date is already a DateField)
        exp_qs = (
            Expense.objects
            .filter(date__gte=days_30[0])
            .values('date')
            .annotate(total=Sum('amount'))
        )
        exp_by_day = {e['date']: float(e['total']) for e in exp_qs}

        # Aggregate income per day
        inc_qs = (
            Income.objects
            .filter(date__gte=days_30[0])
            .values('date')
            .annotate(total=Sum('amount'))
        )
        inc_by_day = {i['date']: float(i['total']) for i in inc_qs}

        labels = [d.strftime('%d %b') for d in days_30]
        daily_expenses = [exp_by_day.get(d, 0) for d in days_30]
        daily_income = [inc_by_day.get(d, 0) for d in days_30]

        context['chart_data'] = json.dumps({
            'labels': labels,
            'expenses': daily_expenses,
            'income': daily_income,
        })

        # Today's totals for the "Today" summary card
        context['today_expense'] = exp_by_day.get(today, 0)
        context['today_income'] = inc_by_day.get(today, 0)

        # ── Admin-only context ─────────────────────────────────────
        if user.is_admin():
            context['clients_count'] = Client.objects.count()
            context['projects_count'] = Project.objects.count()
            context['recent_projects'] = Project.objects.all().order_by('-id')[:5]

        context['recent_expenses'] = Expense.objects.select_related('category').order_by('-date', '-id')[:8]
        return context


# Client Views
class ClientListView(AdminRequiredMixin, ListView):
    model = Client
    template_name = 'finance/client_list.html'
    context_object_name = 'clients'

class ClientCreateView(AdminRequiredMixin, CreateView):
    model = Client
    fields = ['name', 'email', 'phone', 'address']
    template_name = 'finance/client_form.html'
    success_url = reverse_lazy('client_list')

# Project Views
class ProjectListView(LoginRequiredMixin, ListView):
    model = Project
    template_name = 'finance/project_list.html'
    context_object_name = 'projects'

    def get_queryset(self):
        if self.request.user.is_admin():
            return Project.objects.all()
        # Accountants can see projects but maybe restricted details? 
        # Requirement says "No client access" for accountant.
        return Project.objects.all() 

class ProjectCreateView(AdminRequiredMixin, CreateView):
    model = Project
    fields = ['client', 'name', 'budget', 'status', 'start_date', 'end_date']
    template_name = 'finance/project_form.html'
    success_url = reverse_lazy('project_list')

# Expense Views
class ExpenseListView(LoginRequiredMixin, ListView):
    model = Expense
    template_name = 'finance/expense_list.html'
    context_object_name = 'expenses'

class ExpenseCreateView(LoginRequiredMixin, CreateView):
    model = Expense
    fields = ['category', 'project', 'trainer', 'title', 'amount', 'date', 'target_type', 'description', 'invoice_file']
    template_name = 'finance/expense_form.html'
    success_url = reverse_lazy('expense_list')

    def form_valid(self, form):
        form.instance.added_by = self.request.user
        # According to flow: If it's a trainer-related expense from a non-admin, it should be pending
        if not self.request.user.is_admin():
            form.instance.status = 'pending'
        else:
            form.instance.status = 'approved'
        return super().form_valid(form)

class ExpenseApprovalView(AdminRequiredMixin, DetailView):
    model = Expense
    
    def get(self, request, *args, **kwargs):
        expense = self.get_object()
        status = self.kwargs.get('status')
        if status in ['approved', 'denied']:
            expense.status = status
            expense.save()
        return redirect('expense_list')

# Trainer Management
class TrainerListView(LoginRequiredMixin, ListView):
    model = Trainer
    template_name = 'finance/trainer_list.html'
    context_object_name = 'trainers'

class TrainerCreateView(AdminRequiredMixin, CreateView):
    model = Trainer
    fields = ['name', 'email', 'phone', 'specialty']
    template_name = 'finance/trainer_form.html'
    success_url = reverse_lazy('trainer_list')

# Category Management
class IncomeListView(LoginRequiredMixin, ListView):
    model = Income
    template_name = 'finance/income_list.html'
    context_object_name = 'incomes'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # For Accountant, we hide client info in the template
        return context

class IncomeCreateView(AdminRequiredMixin, CreateView):
    model = Income
    fields = ['project', 'amount', 'date', 'description', 'received_from_client']
    template_name = 'finance/income_form.html'
    success_url = reverse_lazy('income_list')

# Report View
class ReportView(LoginRequiredMixin, TemplateView):
    template_name = 'finance/reports.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Category wise expenses
        cat_expenses = ExpenseCategory.objects.annotate(total=Sum('expense__amount')).order_by('name')
        
        labels = [c.name for c in cat_expenses]
        values = [float(c.total or 0) for c in cat_expenses]

        context['category_expenses'] = cat_expenses
        context['cat_labels_json'] = json.dumps(labels)
        context['cat_values_json'] = json.dumps(values)
        return context

class ExportReportView(LoginRequiredMixin, View):
    def get(self, request):
        # Data preparation
        expenses = Expense.objects.all().values('date', 'title', 'category__name', 'project__name', 'trainer__name', 'amount', 'status')
        income = Income.objects.all().values('date', 'project__name', 'amount', 'description')

        # Convert to DataFrames
        df_expenses = pd.DataFrame(list(expenses))
        df_income = pd.DataFrame(list(income))

        # Create output buffer
        output = io.BytesIO()
        
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df_expenses.to_excel(writer, sheet_name='Expenses', index=False)
            df_income.to_excel(writer, sheet_name='Income', index=False)

        output.seek(0)
        
        response = HttpResponse(
            output.read(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = f'attachment; filename=Finance_Report_{date.today()}.xlsx'
        return response

# Category Management
class ExpenseCategoryListView(AdminRequiredMixin, ListView):
    model = ExpenseCategory
    template_name = 'finance/category_list.html'
    context_object_name = 'categories'

class ExpenseCategoryCreateView(AdminRequiredMixin, CreateView):
    model = ExpenseCategory
    fields = ['name', 'description']
    template_name = 'finance/category_form.html'
    success_url = reverse_lazy('category_list')
