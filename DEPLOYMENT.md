# 🚀 Déploiement Cloud - Dashboard Amatis

## Option 1 : Railway (Recommandé - Gratuit)

### Étape 1 : Créer un compte
1. Aller sur [railway.app](https://railway.app)
2. S'inscrire avec GitHub
3. Connecter son compte GitHub

### Étape 2 : Déployer
1. Cliquer sur "New Project"
2. Sélectionner "Deploy from GitHub repo"
3. Choisir ce repository
4. Railway détecte automatiquement Flask et lance le déploiement

### Étape 3 : Configuration
- **URL automatique** : `https://votre-projet.railway.app`
- **Variables d'environnement** (optionnel) :
  - `FLASK_ENV=production`
  - `PORT=3000`

---

## Option 2 : Heroku (Gratuit avec limitations)

### Étape 1 : Installer Heroku CLI
```bash
# macOS
brew install heroku/brew/heroku

# Ou télécharger depuis heroku.com
```

### Étape 2 : Déployer
```bash
# Se connecter
heroku login

# Créer l'app
heroku create amatis-dashboard

# Déployer
git add .
git commit -m "Deploy to Heroku"
git push heroku main

# Ouvrir
heroku open
```

---

## Option 3 : Vercel (Gratuit, très rapide)

### Étape 1 : Installer Vercel CLI
```bash
npm i -g vercel
```

### Étape 2 : Déployer
```bash
# Dans le dossier du projet
vercel

# Suivre les instructions
# URL : https://votre-projet.vercel.app
```

---

## 🔧 Configuration Post-Déploiement

### Variables d'environnement recommandées
```
FLASK_ENV=production
PORT=3000
```

### Vérification
1. ✅ Dashboard accessible via l'URL fournie
2. ✅ Données chargées (clients, commandes)
3. ✅ Statistiques fonctionnelles
4. ✅ Design responsive

---

## 📊 Monitoring

### Railway
- Dashboard intégré avec logs en temps réel
- Métriques de performance
- Redémarrage automatique

### Heroku
```bash
# Voir les logs
heroku logs --tail

# Redémarrer
heroku restart
```

### Vercel
- Dashboard Vercel avec analytics
- Logs en temps réel
- Déploiements automatiques

---

## 🆘 Dépannage

### Erreur "Module not found"
```bash
# Vérifier requirements.txt
pip install -r requirements.txt
```

### Erreur "Port already in use"
- Railway/Heroku/Vercel gèrent automatiquement le port
- Pas besoin de modifier le code

### Données manquantes
- Vérifier que `data/orders.json` est bien inclus
- Les fichiers Excel ne sont pas nécessaires en production

---

## 🎯 Recommandation

**Railway** est le plus simple :
- ✅ Gratuit
- ✅ Interface moderne
- ✅ Déploiement en 1 clic
- ✅ Monitoring intégré
- ✅ HTTPS automatique

**URL finale** : `https://votre-projet.railway.app`
