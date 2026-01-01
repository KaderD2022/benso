# from rest_framework import generics, permissions, status
# from rest_framework.response import Response
# from django.contrib.auth.models import User
# from rest_framework.authtoken.models import Token
# from rest_framework.views import APIView
# from .models import User
# from .serializers import (
#     UserSerializer, 
#     PhoneLoginSerializer,
#     EmailLoginSerializer,
#     PinSerializer
# )
# import firebase_admin


# class UserCreateView(generics.CreateAPIView):
#     queryset = User.objects.all()
#     serializer_class = UserSerializer
#     permission_classes = [permissions.AllowAny]

#     def create(self, request, *args, **kwargs):
#         serializer = self.get_serializer(data=request.data)
#         try:
#             serializer.is_valid(raise_exception=True)
            
#             # Créez l'utilisateur sans le sauvegarder encore
#             user = User(
#                 username=serializer.validated_data['username'],
#                 phone_number=serializer.validated_data['phone_number'],
#                 email=serializer.validated_data.get('email', '')
#             )
#             user.set_password(serializer.validated_data['password'])
#             user.save()  # Sauvegarde maintenant
            
#             # Créez le token
#             token, created = Token.objects.get_or_create(user=user)
            
#             return Response({
#                 'user': UserSerializer(user).data,
#                 'token': token.key
#             }, status=status.HTTP_201_CREATED)
            
#         except Exception as e:
#             print(f"Erreur lors de la création: {str(e)}")
#             return Response(
#                 {'error': str(e)},
#                 status=status.HTTP_400_BAD_REQUEST
#             )


# class PhoneLoginView(APIView):
#     serializer_class = PhoneLoginSerializer
    
#     def post(self, request, *args, **kwargs):
#         serializer = self.get_serializer(data=request.data)
#         serializer.is_valid(raise_exception=True)
        
#         user = serializer.validated_data
#         token, created = Token.objects.get_or_create(user=user)
        
#         return Response({
#             'token': token.key,
#             'user': UserSerializer(user).data,
#             'requires_pin': not user.has_usable_password()
#         })
#     def get_serializer(self, *args, **kwargs):
#         return PhoneLoginSerializer(*args, **kwargs)
    
# class EmailLoginView(APIView):
#     serializer_class = EmailLoginSerializer
    
#     def post(self, request, *args, **kwargs):
#         serializer = EmailLoginSerializer(data=request.data)
#         serializer.is_valid(raise_exception=True)
        
#         user = serializer.validated_data
#         token, created = Token.objects.get_or_create(user=user)
        
#         return Response({
#             'token': token.key,
#             'user': UserSerializer(user).data,
#             'requires_pin': not user.has_usable_password()
#         })

# # class SetupPinView(APIView):
# #     permission_classes = [permissions.IsAuthenticated]
    
# #     def post(self, request, *args, **kwargs):
# #         serializer = PinSerializer(data=request.data)
# #         serializer.is_valid(raise_exception=True)
        
# #         # Enregistrement du PIN (dans la base de données ou Firebase)
# #         request.user.set_password(serializer.validated_data['pin'])
# #         request.user.save()
        
# #         return Response({
# #             'status': 'PIN configuré avec succès',
# #             'user': UserSerializer(request.user).data
# #         })
# class SetupPinView(APIView):
#     permission_classes = [permissions.IsAuthenticated]
    
#     def post(self, request, *args, **kwargs):
#         print("Headers:", request.headers)  # Vérifiez le token
#         print("User:", request.user)  # Vérifiez l'utilisateur
#         print("Data:", request.data)  # Vérifiez les données reçues
#         serializer = PinSerializer(data=request.data)
#         serializer.is_valid(raise_exception=True)
        
#         request.user.set_password(serializer.validated_data['pin'])
#         request.user.save()
        
#         return Response({
#             'status': 'success',
#             'message': 'PIN configuré avec succès',
#             'user': UserSerializer(request.user).data
#         }, status=status.HTTP_200_OK)
# class VerifyPinView(APIView):
#     permission_classes = [permissions.IsAuthenticated]
    
#     def post(self, request, *args, **kwargs):
#         serializer = PinSerializer(data=request.data)
#         serializer.is_valid(raise_exception=True)
        
#         if not request.user.check_password(serializer.validated_data['pin']):
#             return Response(
#                 {'error': 'PIN incorrect'}, 
#                 status=status.HTTP_400_BAD_REQUEST
#             )
            
#         return Response({
#             'status': 'PIN vérifié avec succès',
#             'user': UserSerializer(request.user).data
#         })

# class UserProfileView(generics.RetrieveUpdateAPIView):
#     serializer_class = UserSerializer
#     permission_classes = [permissions.IsAuthenticated]
    
#     def get_object(self):
#         return self.request.user4
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from rest_framework.views import APIView
from .models import User
from .serializers import (
    UserSerializer,
    PhoneLoginSerializer,
    EmailLoginSerializer,
    PinSerializer
)


class UserCreateView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        print("=== UserCreateView CREATE appelé ===")
        print("Données reçues :", request.data)

        try:
            print("Instanciation du serializer...")
            serializer = self.get_serializer(data=request.data)

            print("Validation du serializer...")
            serializer.is_valid(raise_exception=True)
            print("Serializer valide")

            print("Création de l'objet User (manuel)...")
            user = User(
                username=serializer.validated_data['username'],
                phone_number=serializer.validated_data['phone_number'],
                email=serializer.validated_data.get('email', '')
            )

            print("Définition du mot de passe...")
            user.set_password(serializer.validated_data['password'])

            print("Sauvegarde de l'utilisateur...")
            user.save()
            print("Utilisateur créé avec ID :", user.id)

            print("Création ou récupération du token...")
            token, created = Token.objects.get_or_create(user=user)
            print("Token :", token.key, "| Créé :", created)

            response_data = {
                'user': UserSerializer(user).data,
                'token': token.key
            }

            print("Réponse envoyée :", response_data)
            return Response(response_data, status=status.HTTP_201_CREATED)

        except Exception as e:
            print("❌ Erreur dans UserCreateView :", str(e))
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )




""" class UserCreateView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        try:
            serializer.is_valid(raise_exception=True)
            user = User(
                username=serializer.validated_data['username'],
                phone_number=serializer.validated_data['phone_number'],
                email=serializer.validated_data.get('email', '')
            )
            user.set_password(serializer.validated_data['password'])
            user.save()
            token, _ = Token.objects.get_or_create(user=user)

            return Response({
                'user': UserSerializer(user).data,
                'token': token.key
            }, status=status.HTTP_201_CREATED)

        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            ) """

class PhoneLoginView(APIView):
    serializer_class = PhoneLoginSerializer

    def post(self, request, *args, **kwargs):
        print("=== PhoneLoginView POST appelé ===")
        print("Données reçues :", request.data)
        try:
        
            print("Création du serializer...")
            serializer = self.get_serializer(data=request.data)
            print("Validation du serializer...")
            serializer.is_valid(raise_exception=True)
            print("Serializer valide, récupération de l'utilisateur...")
            user = serializer.validated_data
            print("Utilisateur trouvé :", user.id, user.phone_number)
            print("Récupération ou création du token...")
            token, _ = Token.objects.get_or_create(user=user)
            print("Token :", token.key, "| Créé :", token.created)
            print("Réponse envoyée :", user.id, user.phone_number, token.key)
            return Response({
                'token': token.key,
                'user': UserSerializer(user).data,
                'requires_pin': not user.has_usable_password()
            })
        except Exception as e:
            print("❌ Erreur dans PhoneLoginView :", str(e))
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            ) 

    def get_serializer(self, *args, **kwargs):
        return PhoneLoginSerializer(*args, **kwargs)

class EmailLoginView(APIView):
    serializer_class = EmailLoginSerializer

    def post(self, request, *args, **kwargs):
        serializer = EmailLoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data
        token, _ = Token.objects.get_or_create(user=user)

        return Response({
            'token': token.key,
            'user': UserSerializer(user).data,
            'requires_pin': not user.has_usable_password()
        })

class SetupPinView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        serializer = PinSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        request.user.set_password(serializer.validated_data['pin'])
        request.user.save()

        return Response({
            'status': 'success',
            'message': 'PIN configuré avec succès',
            'user': UserSerializer(request.user).data
        }, status=status.HTTP_200_OK)

class VerifyPinView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        serializer = PinSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        if not request.user.check_password(serializer.validated_data['pin']):
            return Response(
                {'error': 'PIN incorrect'},
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response({
            'status': 'PIN vérifié avec succès',
            'user': UserSerializer(request.user).data
        })

class UserProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user
