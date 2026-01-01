from django.db import models
from users.models import User
from django.contrib.auth import get_user_model

User = get_user_model()

class Operator(models.Model):
    name = models.CharField(max_length=50)
    code = models.CharField(max_length=10)
    
    def __str__(self):
        return self.name

class Package(models.Model):
    PACKAGE_TYPES = [
        ('internet', 'Internet'),
        ('appels', 'Appels'),
        ('mixte', 'Mixte')
    ]
    operator = models.ForeignKey(Operator, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    package_type = models.CharField(max_length=20, choices=PACKAGE_TYPES)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    ussd_code = models.CharField(max_length=50)
    # ... autres champs ...
    
    def __str__(self):
        return f"{self.name} ({self.get_package_type_display()})"

class Transaction(models.Model):
    STATUS_CHOICES = [
        ('pending', 'En attente'),
        ('completed', 'Terminé'),
        ('failed', 'Échoué')
    ]
    
    TYPE_CHOICES = [
        ('subscription', 'Abonnement'),
        ('transfer', 'Transfert'),
        ('deposit', 'Dépôt')
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    transaction_type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    operator = models.ForeignKey(Operator, on_delete=models.SET_NULL, null=True, blank=True)
    package = models.ForeignKey(Package, on_delete=models.SET_NULL, null=True, blank=True)
    recipient_number = models.CharField(max_length=20, null=True, blank=True)
    firebase_ref = models.CharField(max_length=200)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.get_transaction_type_display()} - {self.amount}"