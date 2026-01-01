# ussd.py
class USSDCommands:
    # Orange Money (d'après les images)
    ORANGE = {
        'transfer': {
            'code': '*410*{numero}*{montant}*{code}#',
            'description': 'Transfert Orange Money'
        },
        'subscribe_call': {
            'code': '*412*1#',
            'description': 'Souscription forfait appel'
        },
        'subscribe_internet': {
            'code': '*412*2#',
            'description': 'Souscription forfait internet'
        },
        'check_balance': {
            'code': '*414*{code}#',
            'description': 'Consulter solde'
        },
        'change_code': {
            'code': '*416*{ancien_code}*{nouveau_code}*{nouveau_code}#',
            'description': 'Changer code secret'
        },
        'quick_transfer': {
            'code': '#161*{numero}*1#',
            'description': 'Transfert direct'
        },
        'subscribe_combo': {
            'code': '#161*{numero}*2#',
            'description': 'Souscription forfait combo'
        }
    }

    # MTN Mobile Money (exemple)
    MTN = {
        'transfer': {
            'code': '*126*{numero}*{montant}#',
            'description': 'Transfert MTN Mobile Money'
        }
    }

    @classmethod
    def get_code(cls, operator, command, **params):
        """Génère le code USSD avec les paramètres"""
        operator_codes = getattr(cls, operator.upper(), None)
        if not operator_codes or command not in operator_codes:
            raise ValueError(f"Commande {command} non trouvée pour {operator}")
        
        code_template = operator_codes[command]['code']
        return code_template.format(**params)