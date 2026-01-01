# tasks.py
from celery import shared_task
from django.conf import settings
import requests
from .models import Transaction
import time
import logging
from celery import shared_task
from .services import MobileAppSyncService
logger = logging.getLogger(__name__)
@shared_task
def process_subscription_queue():
    '''Tâche Celery pour traiter périodiquement la queue'''
    sync_service = MobileAppSyncService()
    sync_service.process_queued_requests()
    return "Queue processed successfully"

@shared_task
def send_delayed_notification(device_id, title, body, delay_minutes=5):
    '''Envoie une notification après un délai'''
    import time
    time.sleep(delay_minutes * 60)
    
    sync_service = MobileAppSyncService()
    sync_service.send_push_notification(device_id, title, body)
    return f"Notification sent to {device_id}"
# @shared_task(bind=True)
# def process_ussd_subscription(self, transaction_id):
#     transaction = Transaction.objects.get(id=transaction_id)
    
#     try:
#         # Simuler l'envoi USSD (remplacez par votre logique réelle)
#         logger.info(f"Processing USSD subscription for transaction {transaction_id}")
        
#         # Mettre à jour le statut dans Django
#         transaction.status = 'processing'
#         transaction.save()
        
#         # Mettre à jour Firebase
#         update_firebase_transaction(transaction)
        
#         # Simuler le délai USSD
#         time.sleep(5)
        
#         # Simuler une réponse réussie
#         transaction.status = 'completed'
#         transaction.save()
        
#         # Mettre à jour le solde utilisateur
#         transaction.user.balance -= transaction.amount
#         transaction.user.save()
        
#         # Mettre à jour Firebase
#         update_firebase_transaction(transaction)
#         update_firebase_user_balance(transaction.user)
        
#         logger.info(f"USSD subscription completed for transaction {transaction_id}")
        
#     except Exception as e:
#         logger.error(f"Error processing USSD subscription: {str(e)}")
#         transaction.status = 'failed'
#         transaction.save()
#         update_firebase_transaction(transaction)
#         raise self.retry(exc=e, countdown=60)

# def update_firebase_transaction(transaction):
#     firebase_ref = transaction.firebase_ref
#     data = {
#         'status': transaction.status,
#         'updatedAt': transaction.updated_at.isoformat()
#     }
#     requests.patch(
#         f"{settings.FIREBASE_DB_URL}/{firebase_ref}.json",
#         json=data,
#         params={'auth': settings.FIREBASE_DB_SECRET}
#     )

# def update_firebase_user_balance(user):
#     data = {
#         'balance': float(user.balance),
#         'lastUpdated': time.time() * 1000  # Timestamp en millisecondes
#     }
#     requests.patch(
#         f"{settings.FIREBASE_DB_URL}/users/{user.firebase_uid}.json",
#         json=data,
#         params={'auth': settings.FIREBASE_DB_SECRET}
#     )