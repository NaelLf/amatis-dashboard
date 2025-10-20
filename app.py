from __future__ import annotations

import json
import os
import uuid
import threading
import shutil
from datetime import datetime
from typing import Any, Dict, List

from flask import Flask, redirect, render_template_string, request, url_for, flash, send_file, abort


APP_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(APP_DIR, "data")
DATA_FILE = os.path.join(DATA_DIR, "orders.json")

os.makedirs(DATA_DIR, exist_ok=True)

_file_lock = threading.Lock()


def _read_data() -> Dict[str, Any]:
    if not os.path.exists(DATA_FILE):
        return {"clients": []}
    with _file_lock:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return {"clients": []}


def _write_data(data: Dict[str, Any]) -> None:
    tmp_path = DATA_FILE + ".tmp"
    with _file_lock:
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        os.replace(tmp_path, DATA_FILE)


def _find_client(clients: List[Dict[str, Any]], client_id: str) -> Dict[str, Any] | None:
    for c in clients:
        if c.get("id") == client_id:
            return c
    return None


app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "dev-secret")


BASE_TEMPLATE = """
<!doctype html>
<html lang="fr">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Amatis Dashboard</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.0/font/bootstrap-icons.css" rel="stylesheet">
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Poppins:wght@400;500;600;700&display=swap" rel="stylesheet">
    <link href="/static/css/theme.css" rel="stylesheet">
    <link href="https://unpkg.com/aos@2.3.4/dist/aos.css" rel="stylesheet" />
    <script src="https://cdn.jsdelivr.net/npm/chart.js" defer></script>
    <script src="https://unpkg.com/aos@2.3.4/dist/aos.js" defer></script>
  </head>
  <body>
    <nav class="navbar navbar-expand-lg navbar-dark bg-dark mb-4">
      <div class="container-fluid">
        <a class="navbar-brand d-flex align-items-center gap-2" href="{{ url_for('index') }}">
          <img src="/static/img/logo.svg" alt="Amatis" style="height:28px;width:auto;display:block;" onerror="this.style.display='none'; this.nextElementSibling.style.display='inline-block'">
          <span style="display:none">Amatis Dashboard</span>
        </a>
        <div class="navbar-nav ms-auto">
          <a class="nav-link" href="{{ url_for('index') }}">
            <i class="bi bi-house"></i> Accueil
          </a>
          <a class="nav-link" href="{{ url_for('stats') }}">
            <i class="bi bi-graph-up"></i> Statistiques
          </a>
        </div>
      </div>
    </nav>
    <main class="container">
      {% with messages = get_flashed_messages() %}
        {% if messages %}
          <div class="alert alert-info">{{ messages[0] }}</div>
        {% endif %}
      {% endwith %}
      {% block content %}{% endblock %}
    </main>
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"></script>
    <script>
      document.addEventListener('DOMContentLoaded', function() {
        if (window.AOS) { AOS.init({ duration: 600, once: true, offset: 60 }); }
        // Count-up animation
        document.querySelectorAll('[data-countup]')?.forEach(function(el){
          const target = parseFloat(el.getAttribute('data-countup') || '0');
          const isCurrency = el.getAttribute('data-currency') === 'true';
          let current = 0;
          const steps = 30;
          const step = target / steps;
          const formatter = new Intl.NumberFormat('fr-FR');
          const interval = setInterval(() => {
            current += step;
            if (current >= target) { current = target; clearInterval(interval); }
            el.textContent = (isCurrency ? formatter.format(current.toFixed(0)) + '€' : formatter.format(current.toFixed(0)));
          }, 20);
        });
      });
    </script>
  </body>
</html>
"""


@app.route("/")
def index():
    data = _read_data()
    clients = data.get("clients", [])
    # Calculer les statistiques
    total_clients = len(clients)
    total_orders = sum(len(c.get('orders', [])) for c in clients)
    total_revenue = sum(sum(o.get('amount', 0) for o in c.get('orders', [])) for c in clients)
    
    content = """
    <div class="d-flex justify-content-between align-items-center mb-4">
      <h3><i class="bi bi-people-fill"></i> Clients</h3>
      <a class="btn btn-primary" href="{{ url_for('add_client') }}">
        <i class="bi bi-plus-circle"></i> Ajouter un client
      </a>
    </div>
    
    <!-- Statistiques -->
    <div class="row mb-4">
      <div class="col-md-4">
        <div class="card bg-primary text-white">
          <div class="card-body">
            <div class="d-flex justify-content-between">
              <div>
                <h4>{{ total_clients }}</h4>
                <p class="mb-0">Clients</p>
              </div>
              <i class="bi bi-people-fill fs-1"></i>
            </div>
          </div>
        </div>
      </div>
      <div class="col-md-4">
        <div class="card bg-success text-white">
          <div class="card-body">
            <div class="d-flex justify-content-between">
              <div>
                <h4>{{ total_orders }}</h4>
                <p class="mb-0">Commandes</p>
              </div>
              <i class="bi bi-cart-check fs-1"></i>
            </div>
          </div>
        </div>
      </div>
      <div class="col-md-4">
        <div class="card bg-warning text-white">
          <div class="card-body">
            <div class="d-flex justify-content-between">
              <div>
                <h4>{{ '%.0f'|format(total_revenue) }}€</h4>
                <p class="mb-0">Chiffre d'affaires</p>
              </div>
              <i class="bi bi-currency-euro fs-1"></i>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <!-- Barre de recherche -->
    <div class="mb-3">
      <div class="input-group">
        <span class="input-group-text"><i class="bi bi-search"></i></span>
        <input type="text" class="form-control" id="searchInput" placeholder="Rechercher un client...">
      </div>
    </div>
    
    {% if clients %}
      <div class="list-group" id="clientsList">
      {% for c in clients %}
        <a class="list-group-item list-group-item-action client-item" href="{{ url_for('client_detail', client_id=c.id) }}">
          <div class="d-flex w-100 justify-content-between">
            <h5 class="mb-1">{{ c.name }}</h5>
            <small class="badge bg-primary">{{ (c.orders | length) }} commande(s)</small>
          </div>
          <p class="mb-1 text-muted">{{ c.company or 'Particulier' }}</p>
          <small class="text-success">
            <i class="bi bi-currency-euro"></i> {{ '%.2f'|format(c.orders | sum(attribute='amount')) }}€
          </small>
        </a>
      {% endfor %}
      </div>
    {% else %}
      <div class="alert alert-secondary">Aucun client pour le moment.</div>
    {% endif %}
    
    <script>
    // Fonction de recherche
    document.getElementById('searchInput').addEventListener('keyup', function() {
      const searchTerm = this.value.toLowerCase();
      const clientItems = document.querySelectorAll('.client-item');
      
      clientItems.forEach(function(item) {
        const clientName = item.querySelector('h5').textContent.toLowerCase();
        const clientCompany = item.querySelector('p').textContent.toLowerCase();
        
        if (clientName.includes(searchTerm) || clientCompany.includes(searchTerm)) {
          item.style.display = 'block';
        } else {
          item.style.display = 'none';
        }
      });
    });
    </script>
    """
    
    tmpl = BASE_TEMPLATE.replace("{% block content %}{% endblock %}", content)
    return render_template_string(tmpl, clients=clients, total_clients=total_clients, total_orders=total_orders, total_revenue=total_revenue)


@app.route("/clients/new", methods=["GET", "POST"])
def add_client():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        company = request.form.get("company", "").strip()
        if not name:
            flash("Le nom est obligatoire.")
        else:
            data = _read_data()
            new_client = {
                "id": uuid.uuid4().hex,
                "name": name,
                "company": company,
                "created_at": datetime.utcnow().isoformat(),
                "orders": [],
            }
            data.setdefault("clients", []).append(new_client)
            _write_data(data)
            flash("Client ajouté avec succès.")
            return redirect(url_for("index"))

    content = """
    <h3>Ajouter un client</h3>
    <form method="post" class="mt-3" autocomplete="off">
      <div class="mb-3">
        <label class="form-label">Nom</label>
        <input class="form-control" name="name" required>
      </div>
      <div class="mb-3">
        <label class="form-label">Société (optionnel)</label>
        <input class="form-control" name="company">
      </div>
      <div class="d-flex gap-2">
        <button class="btn btn-primary" type="submit">Enregistrer</button>
        <a class="btn btn-secondary" href="{{ url_for('index') }}">Annuler</a>
      </div>
    </form>
    """
    
    tmpl = BASE_TEMPLATE.replace("{% block content %}{% endblock %}", content)
    return render_template_string(tmpl)


@app.route("/clients/<client_id>")
def client_detail(client_id: str):
    data = _read_data()
    client = _find_client(data.get("clients", []), client_id)
    if not client:
        flash("Client introuvable.")
        return redirect(url_for("index"))

    orders = client.get("orders", [])
    total_amount = sum((o.get("amount") or 0) for o in orders)

    content = """
    <div class="d-flex justify-content-between align-items-center mb-4">
      <div>
        <h3><i class="bi bi-person-circle"></i> {{ client.name }}</h3>
        <div class="text-muted"><i class="bi bi-building"></i> {{ client.company or 'Particulier' }}</div>
        <small class="text-success">
          <i class="bi bi-currency-euro"></i> {{ '%.2f'|format(total_amount) }}€ total
        </small>
      </div>
      <a class="btn btn-outline-secondary" href="{{ url_for('index') }}">
        <i class="bi bi-arrow-left"></i> Retour
      </a>
    </div>

    <div class="card mb-4">
      <div class="card-body">
        <h5 class="card-title"><i class="bi bi-plus-circle"></i> Nouvelle commande</h5>
        <form method="post" action="{{ url_for('add_order', client_id=client.id) }}" class="row g-3" autocomplete="off">
          <div class="col-md-4">
            <label class="form-label">Machine</label>
            <input class="form-control" name="machine" required>
          </div>
          <div class="col-md-4">
            <label class="form-label">Année</label>
            <input class="form-control" type="number" name="year" min="2000" max="2100" value="{{ now_year }}" required>
          </div>
          <div class="col-md-4">
            <label class="form-label">Montant (€)</label>
            <input class="form-control" type="number" step="0.01" name="amount" required>
          </div>
          <div class="col-12">
            <label class="form-label">Notes (optionnel)</label>
            <input class="form-control" name="notes">
          </div>
          <div class="col-12">
            <button class="btn btn-primary" type="submit">Ajouter</button>
          </div>
        </form>
      </div>
    </div>

    <h5><i class="bi bi-list-ul"></i> Commandes ({{ orders | length }})</h5>
    {% if orders %}
      <div class="table-responsive">
      <table class="table table-striped">
        <thead>
          <tr>
            <th>#</th>
            <th>Machine</th>
            <th>Année</th>
            <th>Montant (€)</th>
            <th>Notes</th>
          </tr>
        </thead>
        <tbody>
          {% for o in orders %}
          <tr>
            <td>{{ loop.index }}</td>
            <td>{{ o.machine }}</td>
            <td>{{ o.year }}</td>
            <td>{{ '%.2f'|format(o.amount) }}</td>
            <td>{{ o.notes or '' }}</td>
          </tr>
          {% endfor %}
        </tbody>
        <tfoot>
          <tr>
            <th colspan="3" class="text-end">Total</th>
            <th>{{ '%.2f'|format(total_amount) }}</th>
            <th></th>
          </tr>
        </tfoot>
      </table>
      </div>
    {% else %}
      <div class="alert alert-secondary">Aucune commande pour l'instant.</div>
    {% endif %}
    """
    
    tmpl = BASE_TEMPLATE.replace("{% block content %}{% endblock %}", content)
    return render_template_string(
        tmpl,
        client=client,
        orders=orders,
        total_amount=total_amount,
        now_year=datetime.utcnow().year,
    )


@app.route("/stats")
def stats():
    data = _read_data()
    clients = data.get("clients", [])
    
    # Grouper par année
    yearly_stats = {}
    for client in clients:
        for order in client.get("orders", []):
            year = order.get("year", 2025)
            if year not in yearly_stats:
                yearly_stats[year] = {
                    "clients": set(),
                    "orders": 0,
                    "revenue": 0
                }
            yearly_stats[year]["clients"].add(client["name"])
            yearly_stats[year]["orders"] += 1
            yearly_stats[year]["revenue"] += order.get("amount", 0)
    
    # Convertir les sets en listes pour le JSON
    for year in yearly_stats:
        yearly_stats[year]["clients"] = list(yearly_stats[year]["clients"])
        yearly_stats[year]["clients_count"] = len(yearly_stats[year]["clients"])
    
    
    content = """
    <div class="hero" data-aos="fade-up">
      <div class="d-flex justify-content-between align-items-center">
        <div>
          <h1 class="mb-1"><i class="bi bi-graph-up"></i> Statistiques par année</h1>
          <p>Suivez l'évolution du chiffre d'affaires, des commandes et des clients par année.</p>
        </div>
        <a class="btn btn-primary" href="{{ url_for('index') }}">
          <i class="bi bi-arrow-left"></i> Accueil
        </a>
      </div>
    </div>
    
    <!-- Graphique d'évolution simple -->
    <div class="row mb-5">
      <div class="col-12">
        <div class="card" data-aos="fade-up">
          <div class="card-header bg-primary text-white">
            <h5 class="mb-0"><i class="bi bi-graph-up"></i> Évolution du Chiffre d'Affaires par Année</h5>
          </div>
          <div class="card-body">
            <div class="chart-container" style="height: 300px; position: relative;">
              <div class="d-flex align-items-end justify-content-between h-100" style="padding: 20px 0;">
                {% set max_revenue = yearly_stats.values() | map(attribute='revenue') | max %}
                {% for year in yearly_stats.keys() | sort %}
                  {% set height_percent = (yearly_stats[year].revenue / max_revenue * 100) %}
                  <div class="d-flex flex-column align-items-center" style="flex: 1; margin: 0 5px;" data-aos="fade-up" data-aos-delay="{{ loop.index0 * 60 }}">
                    <a href="{{ url_for('year_detail', year=year) }}" class="text-decoration-none">
                      <div class="bg-primary text-white text-center p-2 rounded-top" style="height: {{ height_percent }}%; min-height: 20px; transition: all 0.3s ease; cursor: pointer;" onmouseover="this.style.backgroundColor='#0d6efd'" onmouseout="this.style.backgroundColor='#0d6efd'">
                        <small class="fw-bold">{{ '%.0f'|format(yearly_stats[year].revenue / 1000) }}k€</small>
                      </div>
                    </a>
                    <div class="text-center mt-2">
                      <a href="{{ url_for('year_detail', year=year) }}" class="text-decoration-none">
                        <strong class="text-primary">{{ year }}</strong>
                      </a>
                      <br>
                      <small class="text-muted">{{ yearly_stats[year].orders }} cmd</small>
                    </div>
                  </div>
                {% endfor %}
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <div class="row">
    {% for year in yearly_stats.keys() | sort %}
      <div class="col-md-6 col-lg-4 mb-4" data-aos="fade-up" data-aos-delay="{{ loop.index0 * 50 }}">
        <a href="{{ url_for('year_detail', year=year) }}" class="text-decoration-none">
          <div class="card h-100" style="cursor: pointer;">
            <div class="card-header bg-primary text-white">
              <h5 class="mb-0"><i class="bi bi-calendar"></i> {{ year }} <i class="bi bi-arrow-right float-end"></i></h5>
            </div>
            <div class="card-body">
              <div class="row text-center">
                <div class="col-4">
                  <h4 class="text-primary stat-number" data-countup="{{ yearly_stats[year].clients_count }}">0</h4>
                  <small>Clients</small>
                </div>
                <div class="col-4">
                  <h4 class="text-success stat-number" data-countup="{{ yearly_stats[year].orders }}">0</h4>
                  <small>Commandes</small>
                </div>
                <div class="col-4">
                  <h4 class="text-warning stat-number" data-countup="{{ '%.0f'|format(yearly_stats[year].revenue) }}" data-currency="true">0€</h4>
                  <small>CA</small>
                </div>
              </div>
            </div>
          </div>
        </a>
      </div>
    {% endfor %}
    </div>
    """
    
    tmpl = BASE_TEMPLATE.replace("{% block content %}{% endblock %}", content)
    return render_template_string(tmpl, yearly_stats=yearly_stats, clients=clients)


@app.route("/year/<int:year>")
def year_detail(year):
    data = _read_data()
    clients = data.get("clients", [])
    
    # Filtrer les commandes de l'année
    year_orders = []
    year_clients = set()
    year_machines = set()
    total_revenue = 0
    
    for client in clients:
        for order in client.get("orders", []):
            if order.get("year") == year:
                year_orders.append({
                    'client': client,
                    'order': order
                })
                year_clients.add(client['name'])
                year_machines.add(order.get('machine', 'Inconnu'))
                total_revenue += order.get('amount', 0)
    
    # Trier par montant décroissant
    year_orders.sort(key=lambda x: x['order']['amount'], reverse=True)
    
    content = f"""
    <div class="d-flex justify-content-between align-items-center mb-4">
      <h3><i class="bi bi-calendar"></i> Détails de l'année {year}</h3>
      <a class="btn btn-outline-secondary" href="/stats">
        <i class="bi bi-arrow-left"></i> Retour aux statistiques
      </a>
    </div>
    
    <!-- Statistiques de l'année -->
    <div class="row mb-4">
      <div class="col-md-4">
        <div class="card bg-primary text-white">
          <div class="card-body text-center">
            <h4>{len(year_clients)}</h4>
            <p class="mb-0">Clients</p>
          </div>
        </div>
      </div>
      <div class="col-md-4">
        <div class="card bg-success text-white">
          <div class="card-body text-center">
            <h4>{len(year_orders)}</h4>
            <p class="mb-0">Commandes</p>
          </div>
        </div>
      </div>
      <div class="col-md-4">
        <div class="card bg-warning text-white">
          <div class="card-body text-center">
            <h4>{total_revenue:,.0f}€</h4>
            <p class="mb-0">Chiffre d'affaires</p>
          </div>
        </div>
      </div>
    </div>
    
    <!-- Top clients de l'année -->
    <div class="row mb-4">
      <div class="col-12">
        <div class="card">
          <div class="card-header">
            <h5><i class="bi bi-trophy"></i> Top clients {year}</h5>
          </div>
          <div class="card-body">
            <div class="table-responsive">
              <table class="table table-striped">
                <thead>
                  <tr>
                    <th>#</th>
                    <th>Client</th>
                    <th>Commandes</th>
                    <th>Chiffre d'affaires</th>
                    <th>Machine principale</th>
                  </tr>
                </thead>
                <tbody>
    """
    
    # Grouper par client pour le top
    client_stats = {}
    for item in year_orders:
        client_name = item['client']['name']
        if client_name not in client_stats:
            client_stats[client_name] = {
                'orders': 0,
                'revenue': 0,
                'machines': []
            }
        client_stats[client_name]['orders'] += 1
        client_stats[client_name]['revenue'] += item['order']['amount']
        client_stats[client_name]['machines'].append(item['order']['machine'])
    
    # Trier par chiffre d'affaires
    top_clients = sorted(client_stats.items(), key=lambda x: x[1]['revenue'], reverse=True)
    
    for i, (client_name, stats) in enumerate(top_clients[:10], 1):
        main_machine = max(set(stats['machines']), key=stats['machines'].count)
        content += f"""
                  <tr>
                    <td>{i}</td>
                    <td><strong>{client_name}</strong></td>
                    <td>{stats['orders']}</td>
                    <td class="text-success"><strong>{stats['revenue']:,.2f}€</strong></td>
                    <td>{main_machine}</td>
                  </tr>
        """
    
    content += """
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <!-- Toutes les commandes de l'année -->
    <div class="row">
      <div class="col-12">
        <div class="card">
          <div class="card-header">
            <h5><i class="bi bi-list-ul"></i> Toutes les commandes {{ year }}</h5>
          </div>
          <div class="card-body">
            <div class="table-responsive">
              <table class="table table-striped table-sm">
                <thead>
                  <tr>
                    <th>Client</th>
                    <th>Machine</th>
                    <th>Montant</th>
                    <th>Date</th>
                    <th>Notes</th>
                  </tr>
                </thead>
                <tbody>
    """
    
    for item in year_orders[:50]:  # Limiter à 50 pour la performance
        client = item['client']
        order = item['order']
        content += f"""
                  <tr>
                    <td>{client['name']}</td>
                    <td>{order['machine']}</td>
                    <td class="text-success">{order['amount']:,.2f}€</td>
                    <td>{order['created_at'][:10] if order['created_at'] else 'N/A'}</td>
                    <td>{order['notes'] or ''}</td>
                  </tr>
        """
    
    content += f"""
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </div>
    """
    
    tmpl = BASE_TEMPLATE.replace("{% block content %}{% endblock %}", content)
    return render_template_string(tmpl, year=year)


@app.route("/clients/<client_id>/orders", methods=["POST"])
def add_order(client_id: str):
    data = _read_data()
    client = _find_client(data.get("clients", []), client_id)
    if not client:
        flash("Client introuvable.")
        return redirect(url_for("index"))

    machine = request.form.get("machine", "").strip()
    year_str = request.form.get("year", "").strip()
    amount_str = request.form.get("amount", "").strip()
    notes = request.form.get("notes", "").strip()

    if not machine or not year_str or not amount_str:
        flash("Tous les champs obligatoires doivent être remplis.")
        return redirect(url_for("client_detail", client_id=client_id))

    try:
        year = int(year_str)
        amount = float(amount_str)
    except ValueError:
        flash("Année ou montant invalide.")
        return redirect(url_for("client_detail", client_id=client_id))

    new_order = {
        "id": uuid.uuid4().hex,
        "machine": machine,
        "year": year,
        "amount": amount,
        "notes": notes,
        "created_at": datetime.utcnow().isoformat(),
    }

    client.setdefault("orders", []).append(new_order)
    _write_data(data)
    flash("Commande ajoutée.")
    return redirect(url_for("client_detail", client_id=client_id))


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 3000))
    debug = os.environ.get("FLASK_ENV") != "production"
    app.run(host="0.0.0.0", port=port, debug=debug)




