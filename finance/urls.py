from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', views.DashboardView.as_view(), name='dashboard'),
    path('login/', auth_views.LoginView.as_view(template_name='finance/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
    
    # Client Management (Admin Only)
    path('clients/', views.ClientListView.as_view(), name='client_list'),
    path('clients/add/', views.ClientCreateView.as_view(), name='client_add'),
    
    # Project Management
    path('projects/', views.ProjectListView.as_view(), name='project_list'),
    path('projects/add/', views.ProjectCreateView.as_view(), name='project_add'),
    
    # Financials
    path('expenses/', views.ExpenseListView.as_view(), name='expense_list'),
    path('expenses/add/', views.ExpenseCreateView.as_view(), name='expense_add'),
    path('expenses/approve/<int:pk>/<str:status>/', views.ExpenseApprovalView.as_view(), name='expense_approve'),
    path('categories/', views.ExpenseCategoryListView.as_view(), name='category_list'),
    path('categories/add/', views.ExpenseCategoryCreateView.as_view(), name='category_add'),
    
    # Trainer Management
    path('trainers/', views.TrainerListView.as_view(), name='trainer_list'),
    path('trainers/add/', views.TrainerCreateView.as_view(), name='trainer_add'),
    
    path('income/', views.IncomeListView.as_view(), name='income_list'),
    path('income/add/', views.IncomeCreateView.as_view(), name='income_add'),
    
    # Reports
    path('reports/', views.ReportView.as_view(), name='reports'),
    path('reports/export/', views.ExportReportView.as_view(), name='export_report'),
]
