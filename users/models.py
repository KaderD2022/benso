from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    phone_number = models.CharField(max_length=20, unique=True)
    balance = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    firebase_uid = models.CharField(max_length=128, unique=True)
    
    
    # Pour la vérification OTP
    otp = models.CharField(max_length=6, blank=True, null=True)
    otp_expiry = models.DateTimeField(blank=True, null=True)
    
    # Ajoutez cette méthode pour l'authentification par phone_number
    USERNAME_FIELD = 'phone_number'
    REQUIRED_FIELDS = ['username']
    
    def __str__(self):
        return self.phone_number
    
    class Meta:
        verbose_name = "Utilisateur"
        verbose_name_plural = "Utilisateurs"

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    id_verified = models.BooleanField(default=False)
    transaction_pin = models.CharField(max_length=4)
    
    def __str__(self):
        return f"Profil de {self.user.username}"