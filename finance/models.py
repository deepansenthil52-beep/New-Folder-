from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone

class User(AbstractUser):
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('accountant', 'Accountant'),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='admin')
    employee_id = models.CharField(max_length=20, unique=True, null=True, blank=True)

    def is_admin(self):
        return self.role == 'admin'

    def is_accountant(self):
        return self.role == 'accountant'

class Client(models.Model):
    name = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20)
    address = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class Project(models.Model):
    STATUS_CHOICES = (
        ('active', 'Active'),
        ('completed', 'Completed'),
        ('on_hold', 'On Hold'),
    )
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='projects')
    name = models.CharField(max_length=255)
    budget = models.DecimalField(max_digits=15, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    start_date = models.DateField(default=timezone.now)
    end_date = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"{self.name} ({self.client.name})"

class ExpenseCategory(models.Model):
    # Main Categories: Office, Employee, Trainer, Project, Other
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

class Trainer(models.Model):
    name = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20)
    specialty = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return self.name

class Expense(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending Approval'),
        ('approved', 'Approved'),
        ('denied', 'Denied'),
    )
    TARGET_CHOICES = (
        ('general', 'General / Office'),
        ('trainer', 'Trainer Related'),
        ('client_team', 'Client Team'),
    )
    category = models.ForeignKey(ExpenseCategory, on_delete=models.CASCADE)
    project = models.ForeignKey(Project, on_delete=models.SET_NULL, null=True, blank=True, related_name='expenses')
    trainer = models.ForeignKey(Trainer, on_delete=models.SET_NULL, null=True, blank=True, related_name='expenses')
    title = models.CharField(max_length=255)
    amount = models.DecimalField(max_digits=15, decimal_places=2)
    date = models.DateField(default=timezone.now)
    description = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='approved') # Defaults to approved for Admin, but can be pending
    target_type = models.CharField(max_length=20, choices=TARGET_CHOICES, default='general')
    added_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    invoice_file = models.FileField(upload_to='invoices/', null=True, blank=True)

    def __str__(self):
        return f"{self.title} - {self.amount} ({self.status})"

class Income(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='incomes')
    amount = models.DecimalField(max_digits=15, decimal_places=2)
    date = models.DateField(default=timezone.now)
    description = models.TextField(blank=True)
    received_from_client = models.BooleanField(default=True)

    def __str__(self):
        return f"Income: {self.amount} for {self.project.name}"
