from flask import Flask
from app.config import Config
from app.services import mail_service

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Initialize mail
    mail_service.init_mail(app)
    
    # Import and register all blueprints
    from app.routes import main_routes, form_routes, view_routes, mail_routes, export_routes, edit_routes, auth_routes, delete_routes
    
    app.register_blueprint(main_routes.bp)
    app.register_blueprint(form_routes.bp)
    app.register_blueprint(view_routes.bp)
    app.register_blueprint(mail_routes.bp)
    app.register_blueprint(export_routes.bp)
    app.register_blueprint(edit_routes.bp)
    app.register_blueprint(auth_routes.bp)
    app.register_blueprint(delete_routes.bp)
    
    @app.route('/test')
    def test():
        return "✅ Flask app is running!"
    
    return app