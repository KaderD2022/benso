# Créer un nouveau fichier: votre_app/services.py

# votre_app/services.py
import firebase_admin
from firebase_admin import credentials, firestore
import requests
from django.conf import settings
import logging



import json

logger = logging.getLogger(__name__)

class MobileAppSyncService:
    """Service de synchronisation pour app mobile - Version native Firebase"""
    
    def __init__(self):
        # Initialiser Firebase Admin SDK
        if not firebase_admin._apps:
            cred = credentials.Certificate(settings.FIREBASE_SERVICE_ACCOUNT)
            firebase_admin.initialize_app(cred, {
                'databaseURL': settings.FIREBASE_CONFIG['databaseURL']
            })
        
        self.firebase_client = firestore.client()
    
    def queue_subscription_request(self, user_id, package_data):
        """Met en file d'attente la demande de souscription"""
        try:
            request_data = {
                'user_id': user_id,
                'package_data': package_data,
                'status': 'queued',
                'created_at': firestore.SERVER_TIMESTAMP,
                'device_id': package_data.get('device_id'),
                'retry_count': 0
            }
            
            # Ajouter à la queue Firebase
            doc_ref = self.firebase_client.collection('subscription_queue').add(request_data)
            logger.info(f"Demande ajoutée à la queue: {doc_ref[1].id}")
            
            return doc_ref[1].id
            
        except Exception as e:
            logger.error(f"Erreur lors de l'ajout à la queue: {e}")
            raise
    
    def process_queued_requests(self):
        """Traite les demandes en attente quand le mobile se connecte"""
        try:
            queued_requests = self.firebase_client.collection('subscription_queue')\
                .where('status', '==', 'queued')\
                .stream()
            
            for doc in queued_requests:
                request_data = doc.to_dict()
                
                # Envoyer notification push avec Firebase Admin SDK
                self.send_push_notification_native(
                    device_token=request_data['device_id'],
                    title="Souscription en attente",
                    body="Connectez-vous pour traiter votre souscription",
                    data={
                        'type': 'subscription_request',
                        'request_id': doc.id,
                        'package_data': request_data['package_data']
                    }
                )
                
                logger.info(f"Notification envoyée pour la demande: {doc.id}")
                
        except Exception as e:
            logger.error(f"Erreur lors du traitement des demandes: {e}")
    
    def send_push_notification_native(self, device_token, title, body, data=None):
        """Envoie une notification push avec Firebase Admin SDK natif"""
        try:
            if not device_token:
                logger.warning("Device token manquant pour la notification")
                return None
            
            # Créer le message
            message = messaging.Message(
                notification=messaging.Notification(
                    title=title,
                    body=body
                ),
                data=data or {},
                token=device_token
            )
            
            # Envoyer la notification
            response = messaging.send(message)
            logger.info(f"Notification envoyée avec succès: {response}")
            return response
            
        except Exception as e:
            logger.error(f"Erreur lors de l'envoi de notification: {e}")
            return None
    
    def send_push_notification_http(self, device_token, title, body, data=None):
        """Alternative : Envoie une notification via HTTP direct"""
        try:
            if not device_token:
                logger.warning("Device token manquant pour la notification")
                return None
            
            # URL Firebase FCM
            url = "https://fcm.googleapis.com/fcm/send"
            
            # Headers
            headers = {
                'Authorization': f'key={settings.FCM_SERVER_KEY}',
                'Content-Type': 'application/json'
            }
            
            # Payload
            payload = {
                'to': device_token,
                'notification': {
                    'title': title,
                    'body': body
                },
                'data': data or {}
            }
            
            # Envoyer la requête
            response = requests.post(url, headers=headers, json=payload)
            
            if response.status_code == 200:
                logger.info(f"Notification HTTP envoyée avec succès")
                return response.json()
            else:
                logger.error(f"Erreur HTTP: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Erreur lors de l'envoi HTTP: {e}")
            return None
    
    def update_request_status(self, request_id, status, result_data=None):
        """Met à jour le statut d'une demande"""
        try:
            doc_ref = self.firebase_client.collection('subscription_queue').document(request_id)
            update_data = {
                'status': status,
                'updated_at': firestore.SERVER_TIMESTAMP
            }
            
            if result_data:
                update_data['result'] = result_data
            
            doc_ref.update(update_data)
            logger.info(f"Statut mis à jour pour {request_id}: {status}")
            
        except Exception as e:
            logger.error(f"Erreur lors de la mise à jour du statut: {e}")
    
    def get_user_queued_requests(self, user_id):
        """Récupère les demandes en attente d'un utilisateur"""
        try:
            requests = self.firebase_client.collection('subscription_queue')\
                .where('user_id', '==', user_id)\
                .where('status', '==', 'queued')\
                .stream()
            
            return [{'id': doc.id, **doc.to_dict()} for doc in requests]
            
        except Exception as e:
            logger.error(f"Erreur lors de la récupération des demandes: {e}")
            return []
