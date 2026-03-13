from flask import Flask, redirect, render_template, request, flash
from flask_mail import Mail, Message
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

# ==================== INITIALISATION ====================
app = Flask(__name__)
app.secret_key = 'votre_cle_secrete_ici'

# Configuration de la base de données SQLite
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///gaviscon.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Configuration du serveur SMTP (Exemple pour Gmail)
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'votre-email@gmail.com'
app.config['MAIL_PASSWORD'] = 'votre-mot-de-passe-application'

# Initialisation des extensions
db = SQLAlchemy(app)
mail = Mail(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# ==================== MENUS ====================
MENUS = [
    {"name": "Accueil", "url": "/"},
    {"name": "Services IT", "url": "/services"},
    {"name": "Infrastructure Réseaux", "url": "/reseaux"},
    {"name": "Cybersécurité", "url": "/securite"},
    {"name": "Audit & Conseil", "url": "/audit"},
    {"name": "Contact", "url": "/contact"}
]

# ==================== MODÈLES ====================
class User(UserMixin):
    def __init__(self, id):
        self.id = id

class ContactDemande(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    sujet = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    date_envoi = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<ContactDemande {self.nom}>'

# ==================== GESTIONNAIRE DE LOGIN ====================
@login_manager.user_loader
def load_user(user_id):
    return User(user_id)

# ==================== ROUTES PUBLIQUES ====================
@app.route('/')
def home():
    return render_template('pages/index.html', title="Bienvenue chez Gaviscon Technologie", menus=MENUS)

@app.route('/services')
def services():
    return render_template('pages/services.html', title="Nos Services Informatiques", menus=MENUS)

@app.route('/reseaux')
def reseaux():
    return render_template('pages/reseaux.html', title="Expertise Réseaux & Télécoms", menus=MENUS)

@app.route('/securite')
def securite():
    return render_template('pages/securite.html', title="Cybersécurité Avancée", menus=MENUS)

@app.route('/audit')
def audit():
    return render_template('pages/audit.html', title="Audit & Conseil", menus=MENUS)

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        nom = request.form.get('nom')
        email_client = request.form.get('email')
        sujet = request.form.get('sujet')
        message_corps = request.form.get('message')

        # Sauvegarde dans la base de données
        nouveau_message = ContactDemande(
            nom=nom,
            email=email_client,
            sujet=sujet,
            message=message_corps
        )
        db.session.add(nouveau_message)
        db.session.commit()

        # Création de l'e-mail
        msg = Message(subject=f"Nouveau Contact: {sujet}",
                      sender=app.config['MAIL_USERNAME'],
                      recipients=['votre-email-pro@gaviscontechnologie.com'],
                      body=f"De: {nom} <{email_client}>\n\nMessage:\n{message_corps}")
        
        try:
            mail.send(msg)
            flash("Votre message a été envoyé avec succès !", "success")
        except Exception as e:
            flash(f"Erreur lors de l'envoi : {str(e)}", "danger")

    return render_template('pages/contact.html', title="Contactez-nous", menus=MENUS)

# ==================== ROUTES AUTHENTIFICATION ====================
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        # Remplacez 'admin' et 'secret123' par vos propres identifiants
        if username == 'admin' and password == 'votre_mot_de_passe_robuste':
            user = User(id=1)
            login_user(user)
            return redirect('/admin/dashboard')
        else:
            flash("Identifiants incorrects", "danger")
    return render_template('pages/login.html', menus=MENUS)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect('/')

# ==================== ROUTES ADMIN ====================
@app.route('/admin/dashboard')
@login_required
def dashboard():
    messages = ContactDemande.query.order_by(ContactDemande.date_envoi.desc()).all()
    return render_template('pages/dashboard.html', messages=messages, menus=MENUS)

# ==================== MAIN ====================
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)