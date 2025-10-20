## Amatis Dashboard (Flask + JSON)

Dashboard minimal pour enregistrer des clients et leurs commandes dans des fichiers JSON.

### Prérequis
- Python 3.10+

### Installation rapide
```bash
cd amatis
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Ouvrir: `http://localhost:5000`

### Configuration (optionnelle)
- `FLASK_SECRET_KEY`: clé secrète Flask (défaut: "dev-secret")
- `PORT`: port d’écoute (défaut: 5000)

### Données
- Chemin: `amatis/data/orders.json`
- Création automatique si absent. Format:
```json
{
  "clients": [
    {
      "id": "...",
      "name": "Nom client",
      "company": "Société (optionnel)",
      "created_at": "ISO8601",
      "orders": [
        {
          "id": "...",
          "machine": "...",
          "year": 2025,
          "amount": 1234.56,
          "notes": "...",
          "created_at": "ISO8601"
        }
      ]
    }
  ]
}
```

### Utilisation
- Page d’accueil: liste des clients, bouton pour en ajouter.
- Détail client: ajout de commandes, tableau + total.

### Déploiement minimal
- VM légère (1 vCPU / 512 Mo suffisent pour tests).
- Installer Python + dépendances, définir `FLASK_SECRET_KEY`, lancer `python app.py` ou via systemd.


