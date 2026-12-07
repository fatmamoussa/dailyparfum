# Daily Perfume — boutique Django

## Lancer en local
```bash
python -m venv venv && source venv/bin/activate     # Windows : venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed              # 8 parfums d'exemple (optionnel)
python manage.py createsuperuser   # compte pour l'administration
python manage.py runserver
```
- Boutique : http://127.0.0.1:8000/
- Administration (stock, prix, commandes) : http://127.0.0.1:8000/admin/

## Fonctions
- Catalogue avec filtres (univers, famille olfactive, prix), recherche et tri
- Questionnaire « Trouver mon parfum » (recommandation par règles)
- Panier en session, frais de livraison 7 DT (offerts dès 250 DT)
- Commande avec paiement à la livraison ; le stock est vérifié puis décrémenté dans une transaction
- Admin : stock, prix et « nouveauté » modifiables directement dans la liste ; suivi des commandes par statut

## À personnaliser
- `config/settings.py` : `WHATSAPP_NUMBER`, `SHIPPING_FEE`, `FREE_SHIPPING_FROM`
- Photos : ajoutez une image à chaque parfum depuis l'admin (sinon le flacon du logo s'affiche)
- Tests : `python manage.py test`

## Avant la mise en ligne
Définir les variables d'environnement `SECRET_KEY`, `DEBUG=0` et `ALLOWED_HOSTS`, puis `python manage.py collectstatic`.
