from rest_framework import viewsets, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Transaction, Package, Operator
from .serializers import TransactionSerializer, PackageSerializer
from django.conf import settings
import firebase_admin
from .utils import send_ussd
from .services import MobileAppSyncService
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
import json
from firebase_admin import credentials, db
#Initialisation Firebase
if not firebase_admin._apps:
    cred = credentials.Certificate(settings.FIREBASE_SERVICE_ACCOUNT)
    firebase_admin.initialize_app(cred, {
        'databaseURL': settings.FIREBASE_CONFIG['databaseURL']
    })
from rest_framework import viewsets

class PackageViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Package.objects.all()
    serializer_class = PackageSerializer
    filterset_fields = ['operator', 'package_type']

    def list(self, request, *args, **kwargs):
        print("=== PackageViewSet LIST appelé ===")
        print("Query params :", request.query_params)

        try:
            queryset = self.filter_queryset(self.get_queryset())
            print("Nombre de packages trouvés :", queryset.count())

            serializer = self.get_serializer(queryset, many=True)
            print("Serialization terminée")

            return Response(serializer.data)

        except Exception as e:
            print("❌ Erreur dans PackageViewSet.list :", str(e))
            return Response(
                {'error': str(e)},
                status=500
            )
    def retrieve(self, request, *args, **kwargs):
            pk = kwargs.get('pk')

            # Nettoyage défensif
            pk = str(pk).strip()

            if not pk.isdigit():
                return Response(
                    {"error": "ID de package invalide"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            instance = self.get_queryset().filter(pk=pk).first()
            if not instance:
                return Response(
                    {"error": "Package non trouvé"},
                    status=status.HTTP_404_NOT_FOUND
                )

            serializer = self.get_serializer(instance)
            return Response(serializer.data)


# Modifier votre classe TransactionViewSet existante:
class TransactionViewSet(viewsets.ModelViewSet):
    serializer_class = TransactionSerializer
    permission_classes = [IsAuthenticated]
    queryset = Transaction.objects.all()

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.sync_service = MobileAppSyncService()  # Ajouter cette ligne

    def get_queryset(self):
        return Transaction.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        package_id = self.request.data.get('package')
        operator_name = self.request.data.get('operator')
        device_id = self.request.data.get('device_id')  # Nouveau: ID de l'appareil
        connection_type = self.request.data.get('connection_type', 'direct')  # Nouveau

        # Récupérer package et operator (votre code existant)
        try:
            package = Package.objects.get(id=package_id)
        except Package.DoesNotExist:
            raise TransactionSerializer.ValidationError("Package non trouvé.")

        try:
            operator = Operator.objects.get(name__iexact=operator_name)
        except Operator.DoesNotExist:
            operator = None

        transaction = serializer.save(
            user=self.request.user,
            package=package,
            operator=operator,
            amount=package.amount,
            transaction_type='subscription',
            status='pending',
        )

        # NOUVEAU: Logique de souscription selon le type de connexion
        if connection_type == 'offline' or not device_id:
            # Cas où l'appareil n'est pas connecté - mettre en queue
            package_data = {
                'package_id': package.id,
                'package_name': package.name,
                'ussd_code': package.ussd_code,
                'amount': float(package.amount),
                'device_id': device_id,
                'transaction_id': transaction.id
            }
            
            try:
                queue_id = self.sync_service.queue_subscription_request(
                    user_id=self.request.user.id,
                    package_data=package_data
                )
                
                transaction.firebase_ref = f"subscription_queue/{queue_id}"
                transaction.status = 'queued'
                transaction.save()
                
                # Mettre à jour Firebase avec le statut en queue
                ref = db.reference(f'transactions/{transaction.id}')
                ref.set({
                    'status': 'queued',
                    'amount': float(transaction.amount),
                    'created_at': transaction.created_at.isoformat(),
                    'queue_id': queue_id,
                    'connection_type': 'offline'
                })
                
            except Exception as e:
                transaction.status = 'failed'
                transaction.save()
                raise TransactionSerializer.ValidationError(f"Erreur lors de la mise en queue: {e}")
        else:
            # Cas normal - exécution directe (votre code existant)
            ussd_sent = False
            send_result = None
            if package.ussd_code:
                send_result = self.send_ussd(package.ussd_code)
                ussd_sent = send_result.get('success', False)

            # Mettre à jour Firebase (votre code existant)
            ref = db.reference(f'transactions/{transaction.id}')
            ref.set({
                'status': transaction.status,
                'amount': float(transaction.amount),
                'created_at': transaction.created_at.isoformat(),
                'ussd_code': package.ussd_code,
                'ussd_sent': ussd_sent,
                'ussd_result': send_result if send_result else {},
                'connection_type': 'direct'
            })

    def send_ussd(self, code):
        # Votre méthode existante
        return {"success": True, "code_sent": code}

    @action(detail=False, methods=['get'])
    def queued_requests(self, request):
        '''Nouvelle action pour récupérer les demandes en attente'''
        try:
            queued = self.sync_service.get_user_queued_requests(request.user.id)
            return Response(queued, status=status.HTTP_200_OK)
        except Exception as e:
            return Response(
                {'error': str(e)}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    @action(detail=False, methods=['post'])
    def process_queue(self, request):
        '''Nouvelle action pour traiter les demandes en attente'''
        try:
            self.sync_service.process_queued_requests()
            return Response(
                {'message': 'Demandes traitées avec succès'}, 
                status=status.HTTP_200_OK
            )
        except Exception as e:
            return Response(
                {'error': str(e)}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    # Votre méthode cancel existante reste inchangée
    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        # Votre code existant...
        pass
# class TransactionViewSet(viewsets.ModelViewSet):
#     serializer_class = TransactionSerializer
#     permission_classes = [IsAuthenticated]
#     queryset = Transaction.objects.all()

#     def get_queryset(self):
#         # Affiche uniquement les transactions de l'utilisateur connecté
#         return Transaction.objects.filter(user=self.request.user)

#     # def perform_create(self, serializer):
#     #     transaction = serializer.save(user=self.request.user)
#     #     # Sauvegarde dans Firebase Realtime Database
#     #     ref = db.reference(f'transactions/{transaction.id}')
#     #     ref.set({
#     #         'status': transaction.status,
#     #         'amount': float(transaction.amount),
#     #         'created_at': transaction.created_at.isoformat()
#     #     })
#     def send_ussd(code):
#         # Ici la logique pour exécuter le code USSD via ADB
#         # Par ex: os.system(f'adb shell service call ... {code}')
#         return {"success": True, "code_sent": code}

#     def perform_create(self, serializer):
#         package_id = self.request.data.get('package')
#         operator_name = self.request.data.get('operator')

#         # Récupérer package et operator
#         try:
#             package = Package.objects.get(id=package_id)
#         except Package.DoesNotExist:
#             raise PackageSerializer.ValidationError("Package non trouvé.")

#         try:
#             operator = Operator.objects.get(name__iexact=operator_name)
#         except Operator.DoesNotExist:
#             operator = None  # optionnel, ou raise erreur

#         transaction = serializer.save(
#             user=self.request.user,
#             package=package,
#             operator=operator,
#             amount=package.amount,
#             transaction_type='subscription',
#             status='pending',
#         )

#         ussd_sent = False
#         send_result = None
#         if package.ussd_code:
#             send_result = send_ussd(package.ussd_code)
#             ussd_sent = send_result['success']

#         # Mettre à jour Firebase
#         ref = db.reference(f'transactions/{transaction.id}')
#         ref.set({
#             'status': transaction.status,
#             'amount': float(transaction.amount),
#             'created_at': transaction.created_at.isoformat(),
#             'ussd_code': package.ussd_code,
#             'ussd_sent': ussd_sent,
#             'ussd_result': send_result if send_result else {}
#         })

#         @action(detail=True, methods=['post'])
#         def cancel(self, request, pk=None):
#             try:
#                 transaction = self.get_object()

#                 if transaction.status == 'canceled':
#                     return Response({'detail': 'Transaction already canceled.'}, status=status.HTTP_400_BAD_REQUEST)

#                 transaction.status = 'canceled'
#                 transaction.save()

#                 # Mise à jour dans Firebase
#                 ref = db.reference(f'transactions/{transaction.id}')
#                 ref.update({'status': 'canceled'})

#                 return Response({'detail': 'Transaction canceled successfully.'}, status=status.HTTP_200_OK)

#             except Transaction.DoesNotExist:
#                 return Response({'detail': 'Transaction not found.'}, status=status.HTTP_404_NOT_FOUND)

