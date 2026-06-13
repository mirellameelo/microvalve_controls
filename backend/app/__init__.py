from flask import Flask
from flask_cors import CORS
from .blueprints.visualization.routes import visualization
from .blueprints.control.routes import control
from .blueprints.ephys.routes import ephys  # Import the ephys blueprint

def create_app():
    app = Flask(__name__)
    CORS(app)
    
    app.register_blueprint(visualization, url_prefix='/visualization')
    app.register_blueprint(control, url_prefix='/control')
    app.register_blueprint(ephys, url_prefix='/ephys')  # Register the ephys blueprint
    
    return app