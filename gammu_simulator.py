# gammu_simulator.py
import random
import time

class GammuSimulator:
    def send_ussd(self, code):
        """Simule l'envoi d'une commande USSD"""
        print(f"Simulation USSD: Envoi du code {code}")
        time.sleep(2)  # Simule le temps de réponse
        
        # Réponses simulées pour différents codes
        responses = {
            "*123#": "Solde: 5000 FCFA",
            "*124#": "Forfait 1GB active",
            "*125#": "Transfert de 1000 FCFA reussi"
        }
        
        return {
            'success': random.random() > 0.2,  # 80% de succès
            'response': responses.get(code, "Commande executee"),
            'error': None if random.random() > 0.2 else "Erreur reseau"
        }

# Exemple d'utilisation
if __name__ == "__main__":
    gammu = GammuSimulator()
    result = gammu.send_ussd("*123#")
    print("Resultat:", result)