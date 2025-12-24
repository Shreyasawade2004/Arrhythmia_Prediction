from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, session
import pandas as pd
import numpy as np
import joblib
import os
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///arrhythmia.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize SQLAlchemy
db = SQLAlchemy(app)

# Initialize Login Manager
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page'
login_manager.login_message_category = 'info'

# Define User model
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password_hash = db.Column(db.String(128))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
        
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Load the trained model
model = joblib.load('random_forest_model.pkl')

# Get the feature names from the model
feature_names = model.feature_names_in_

# Landing page with information about arrhythmia
@app.route('/')
def landing():
    return render_template('landing.html')

# Login route
@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
        
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        remember = 'remember' in request.form
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            login_user(user, remember=remember)
            flash('Logged in successfully!', 'success')
            next_page = request.args.get('next')
            return redirect(next_page or url_for('dashboard'))
        else:
            flash('Invalid username or password', 'danger')
            
    return render_template('login.html')

# Register route
@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
        
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        if password != confirm_password:
            flash('Passwords do not match', 'danger')
            return render_template('register.html')
            
        existing_user = User.query.filter((User.username == username) | (User.email == email)).first()
        if existing_user:
            flash('Username or email already exists', 'danger')
            return render_template('register.html')
            
        new_user = User(username=username, email=email)
        new_user.set_password(password)
        
        db.session.add(new_user)
        db.session.commit()
        
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))
        
    return render_template('register.html')

# Logout route
@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out', 'info')
    return redirect(url_for('landing'))

# Dashboard (previously home)
@app.route('/dashboard')
@login_required
def dashboard():
    # Pass the feature names to the template
    return render_template('index.html', features=feature_names)

@app.route('/predict', methods=['POST'])
@login_required
def predict():
    if request.method == 'POST':
        try:
            # Get form data
            form_data = request.form.to_dict()
            
            # Create a DataFrame with the input features
            input_data = {}
            for feature in feature_names:
                input_data[feature] = [float(form_data.get(feature, 0))]
            
            input_df = pd.DataFrame(input_data)
            
            # Make prediction
            prediction = model.predict(input_df)[0]
            probability = model.predict_proba(input_df)[0]
            
            # Determine result
            result = "Arrhythmia Detected" if prediction == 1 else "No Arrhythmia Detected"
            
            # Get feature importance for this prediction
            importances = model.feature_importances_
            feature_importance = pd.DataFrame({
                'feature': feature_names,
                'importance': importances
            })
            feature_importance = feature_importance.sort_values('importance', ascending=False)
            top_features = feature_importance.head(5).to_dict('records')
            
            return render_template('result.html', 
                                  result=result, 
                                  prediction=int(prediction),
                                  probability=probability,
                                  top_features=top_features)
        
        except Exception as e:
            return render_template('index.html', 
                                  features=feature_names,
                                  error=f"Error in prediction: {str(e)}")

@app.route('/api/predict', methods=['POST'])
def api_predict():
    try:
        # Get JSON data
        data = request.get_json()
        
        # Create a DataFrame with the input features
        input_data = {}
        for feature in feature_names:
            input_data[feature] = [float(data.get(feature, 0))]
        
        input_df = pd.DataFrame(input_data)
        
        # Make prediction
        prediction = model.predict(input_df)[0]
        probability = model.predict_proba(input_df)[0].tolist()
        
        return jsonify({
            'prediction': int(prediction),
            'probability': probability,
            'result': "Arrhythmia Detected" if prediction == 1 else "No Arrhythmia Detected"
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 400

# Create database if it doesn't exist
'''@app.before_first_request
def create_tables():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True)  '''

if __name__ == '__main__':
    with app.app_context():
        db.create_all()

    app.run(debug=True)
