# from rest_framework import serializers
# from django.contrib.auth import authenticate
# from .models import User
# from rest_framework.authtoken.models import Token
# import pyrebase
# from django.conf import settings
# from django.contrib.auth import get_user_model
# from django.contrib.auth.hashers import make_password
# User = get_user_model()

# class UserSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = User
#         fields = ('username', 'phone_number', 'email', 'password')
#         extra_kwargs = {
#             'password': {'write_only': True},
#             'phone_number': {'required': True},
#             'username': {'required': True}
#         }

#     def create(self, validated_data):
#         user = User.objects.create_user(
#             username=validated_data['username'],
#             password=validated_data['password'],
#             email=validated_data.get('email', ''),
#             phone_number=validated_data['phone_number']
#         )
#         return user
    
    

# class PhoneLoginSerializer(serializers.Serializer):
#     phone_number = serializers.CharField(required=True)
#     otp = serializers.CharField(required=True)

#     def validate(self, data):
#         # Vérification basique pour accepter tout OTP "0000"
#         if data['otp'] != "0000":
#             raise serializers.ValidationError("Code OTP invalide")
        
#         try:
#             user = User.objects.get(phone_number=data['phone_number'])
#             return user
#         except User.DoesNotExist:
#             raise serializers.ValidationError("Utilisateur non trouvé")

# class EmailLoginSerializer(serializers.Serializer):
#     email = serializers.EmailField(required=True)
#     password = serializers.CharField(required=True, write_only=True)
    
#     def validate(self, data):
#         user = authenticate(email=data['email'], password=data['password'])
#         if user and user.is_active:
#             return user
#         raise serializers.ValidationError("Identifiants incorrects")

# class PinSerializer(serializers.Serializer):
#     pin = serializers.CharField(min_length=4, max_length=4, required=True)
    
#     def validate_pin(self, value):
#         if not value.isdigit():
#             raise serializers.ValidationError("Le PIN doit contenir uniquement des chiffres")
#         return valu


from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User
from rest_framework.authtoken.models import Token
from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import make_password

User = get_user_model()



class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('username', 'phone_number', 'email', 'password')
        extra_kwargs = {
            'password': {'write_only': True},
            'phone_number': {'required': True},
            'username': {'required': True}
        }

    def create(self, validated_data):
        print("=== UserSerializer CREATE appelé ===")
        print("Données validées :", validated_data)

        try:
            print("Création de l'utilisateur via create_user...")
            user = User.objects.create_user(
                username=validated_data['username'],
                password=validated_data['password'],
                email=validated_data.get('email', ''),
                phone_number=validated_data['phone_number']
            )

            print("Utilisateur créé :", user.id, user.username)
            return user

        except Exception as e:
            print("❌ Erreur dans UserSerializer.create :", str(e))
            raise serializers.ValidationError("Erreur lors de la création de l'utilisateur")

        

""" class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('username', 'phone_number', 'email', 'password')
        extra_kwargs = {
            'password': {'write_only': True},
            'phone_number': {'required': True},
            'username': {'required': True}
        }

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            password=validated_data['password'],
            email=validated_data.get('email', ''),
            phone_number=validated_data['phone_number']
        )
        return user """


class PhoneLoginSerializer(serializers.Serializer):
    phone_number = serializers.CharField(required=True)
    otp = serializers.CharField(required=True)

    def validate(self, data):
        print("=== Validation du PhoneLoginSerializer ===")
        print("Données à valider :", data)

        try:
            print("Vérification du code OTP...")
            if data.get('otp') != "0000":
                print("❌ OTP invalide :", data.get('otp'))
                raise serializers.ValidationError("Code OTP invalide")

            print("OTP valide")

            print("Recherche de l'utilisateur avec phone_number :", data.get('phone_number'))
            user = User.objects.get(phone_number=data.get('phone_number'))

            print("Utilisateur trouvé :", user.id, user.phone_number)
            return user

        except User.DoesNotExist:
            print("❌ Utilisateur non trouvé")
            raise serializers.ValidationError("Utilisateur non trouvé")

        except Exception as e:
            print("❌ Erreur inattendue dans le serializer :", str(e))
            raise serializers.ValidationError("Erreur lors de la validation")

        finally:
            print("=== Fin de la validation du PhoneLoginSerializer ===")


""" class PhoneLoginSerializer(serializers.Serializer):
    phone_number = serializers.CharField(required=True)
    otp = serializers.CharField(required=True)

    def validate(self, data):
        print("=== Validation du PhoneLoginSerializer ===")
        print("Données à valider :", data)
        # Vérification basique pour accepter tout OTP "0000"
        if data['otp'] != "0000":
            print("❌ OTP invalide :", data.get('otp'))
            raise serializers.ValidationError("Code OTP invalide")
        print("OTP valide")
        try:
            user = User.objects.get(phone_number=data['phone_number'])
            return user
        except User.DoesNotExist:
            raise serializers.ValidationError("Utilisateur non trouvé") """


class EmailLoginSerializer(serializers.Serializer):
    email = serializers.EmailField(required=True)
    password = serializers.CharField(required=True, write_only=True)

    def validate(self, data):
        user = authenticate(email=data['email'], password=data['password'])
        if user and user.is_active:
            return user
        raise serializers.ValidationError("Identifiants incorrects")


class PinSerializer(serializers.Serializer):
    pin = serializers.CharField(min_length=4, max_length=4, required=True)

    def validate_pin(self, value):
        if not value.isdigit():
            raise serializers.ValidationError("Le PIN doit contenir uniquement des chiffres")
        return value
