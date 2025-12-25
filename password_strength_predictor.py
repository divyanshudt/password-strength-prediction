"""
Password Strength Prediction using Machine Learning
Complete Python Backend with Multiple Algorithms

Required Libraries:
pip install pandas numpy scikit-learn flask flask-cors xgboost
"""

import pandas as pd
import numpy as np
import re
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.naive_bayes import GaussianNB
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.preprocessing import StandardScaler
import pickle
import warnings
warnings.filterwarnings('ignore')

# =====================================================
# PART 1: FEATURE ENGINEERING
# =====================================================

class PasswordFeatureExtractor:
    
    @staticmethod
    def extract_features(password):
        features = {}
        
        # Basic length features
        features['length'] = len(password)
        
        # Character type counts
        features['lowercase_count'] = sum(1 for c in password if c.islower())
        features['uppercase_count'] = sum(1 for c in password if c.isupper())
        features['digit_count'] = sum(1 for c in password if c.isdigit())
        features['special_count'] = sum(1 for c in password if not c.isalnum())
        
        # Character type presence (binary)
        features['has_lowercase'] = int(any(c.islower() for c in password))
        features['has_uppercase'] = int(any(c.isupper() for c in password))
        features['has_digit'] = int(any(c.isdigit() for c in password))
        features['has_special'] = int(any(not c.isalnum() for c in password))
        
        # Character diversity
        features['unique_chars'] = len(set(password))
        features['char_diversity'] = len(set(password)) / len(password) if len(password) > 0 else 0
        
        # Character type variety
        features['char_type_count'] = sum([
            features['has_lowercase'],
            features['has_uppercase'],
            features['has_digit'],
            features['has_special']
        ])
        
        # Entropy calculation
        features['entropy'] = PasswordFeatureExtractor.calculate_entropy(password)
        
        # Pattern detection
        features['has_consecutive_chars'] = int(PasswordFeatureExtractor.has_consecutive_chars(password))
        features['has_sequential_chars'] = int(PasswordFeatureExtractor.has_sequential_chars(password))
        features['has_repeated_chars'] = int(PasswordFeatureExtractor.has_repeated_chars(password))
        
        # Common patterns
        features['has_common_pattern'] = int(PasswordFeatureExtractor.has_common_pattern(password))
        features['has_keyboard_pattern'] = int(PasswordFeatureExtractor.has_keyboard_pattern(password))
        
        # Positional features
        features['starts_with_upper'] = int(password[0].isupper() if password else 0)
        features['ends_with_digit'] = int(password[-1].isdigit() if password else 0)
        features['ends_with_special'] = int(not password[-1].isalnum() if password else 0)
        
        # Ratio features
        total = len(password) if len(password) > 0 else 1
        features['lowercase_ratio'] = features['lowercase_count'] / total
        features['uppercase_ratio'] = features['uppercase_count'] / total
        features['digit_ratio'] = features['digit_count'] / total
        features['special_ratio'] = features['special_count'] / total
        
        return features
    
    @staticmethod
    def calculate_entropy(password):
        """Calculate Shannon entropy of password"""
        if not password:
            return 0
        
        freq = {}
        for char in password:
            freq[char] = freq.get(char, 0) + 1
        
        entropy = 0
        for count in freq.values():
            p = count / len(password)
            entropy -= p * np.log2(p)
        
        return entropy
    
    @staticmethod
    def has_consecutive_chars(password):
        """Check for 3+ consecutive identical characters"""
        return bool(re.search(r'(.)\1{2,}', password))
    
    @staticmethod
    def has_sequential_chars(password):
        """Check for sequential characters (abc, 123, etc.)"""
        sequences = ['abc', 'bcd', 'cde', 'def', 'efg', 'fgh', 'ghi', 'hij', 'ijk',
                    'jkl', 'klm', 'lmn', 'mno', 'nop', 'opq', 'pqr', 'qrs', 'rst',
                    'stu', 'tuv', 'uvw', 'vwx', 'wxy', 'xyz', '012', '123', '234',
                    '345', '456', '567', '678', '789']
        
        pwd_lower = password.lower()
        return any(seq in pwd_lower or seq[::-1] in pwd_lower for seq in sequences)
    
    @staticmethod
    def has_repeated_chars(password):
        """Check for repeated character patterns"""
        if len(password) < 4:
            return False
        
        for i in range(len(password) - 3):
            pattern = password[i:i+2]
            if pattern in password[i+2:]:
                return True
        return False
    
    @staticmethod
    def has_common_pattern(password):
        """Check for common password patterns"""
        common_patterns = [
            'password', 'pass', '123456', '12345678', 'qwerty', 'abc123',
            'monkey', 'letmein', 'welcome', 'admin', 'login', 'master',
            'hello', 'dragon', 'princess', 'sunshine', 'iloveyou'
        ]
        pwd_lower = password.lower()
        return any(pattern in pwd_lower for pattern in common_patterns)
    
    @staticmethod
    def has_keyboard_pattern(password):
        """Check for keyboard patterns"""
        keyboard_patterns = [
            'qwerty', 'asdfgh', 'zxcvbn', 'qwertyuiop', 'asdfghjkl',
            'zxcvbnm', '!@#$%^', '!@#$%^&*()'
        ]
        pwd_lower = password.lower()
        return any(pattern in pwd_lower for pattern in keyboard_patterns)


# =====================================================
# PART 2: DATA PREPARATION
# =====================================================

def create_sample_dataset():
    """
    Create a sample dataset for training
    In production, you would load this from the datasets mentioned
    """
    
    # Sample passwords with strength labels
    # 0: Very Weak, 1: Weak, 2: Moderate, 3: Strong, 4: Very Strong
    sample_data = [
        # Very Weak (0)
        ('123456', 0), ('password', 0), ('123456789', 0), ('12345', 0),
        ('111111', 0), ('qwerty', 0), ('abc123', 0), ('password123', 0),
        ('admin', 0), ('letmein', 0), ('welcome', 0), ('monkey', 0),
        
        # Weak (1)
        ('Password1', 1), ('Welcome1', 1), ('Qwerty123', 1), ('Admin123', 1),
        ('Hello123', 1), ('Master1', 1), ('Login123', 1), ('Dragon1', 1),
        ('Princess1', 1), ('Sunshine1', 1), ('Football1', 1), ('Shadow1', 1),
        
        # Moderate (2)
        ('MyPassword1', 2), ('Welcome@2023', 2), ('Admin#123', 2), ('Hello$World', 2),
        ('Tiger@123', 2), ('Summer#2023', 2), ('Winter$123', 2), ('Spring@2023', 2),
        ('Autumn#123', 2), ('Monday$123', 2), ('Friday@2023', 2), ('Sunday#123', 2),
        
        # Strong (3)
        ('MyP@ssw0rd!', 3), ('Tr0ub4dor&3', 3), ('C0mpl3x!Pass', 3), ('S3cur3#2023', 3),
        ('P@ssw0rd!23', 3), ('H3ll0#W0rld', 3), ('M@st3r!234', 3), ('Str0ng#Pass!', 3),
        ('S@f3ty!2023', 3), ('Pr!v@cy123', 3), ('S3cur!ty#99', 3), ('T!g3r@2023', 3),
        
        # Very Strong (4)
        ('xK9$mP2#vL8@nQ5', 4), ('Tr0ub4dor&3!Xy7', 4), ('p@$$w0Rd!2023#Xy', 4),
        ('aB3#xY9$pQ2!mK8', 4), ('zX9#kL2$vM5!nB8', 4), ('qW3#eR9$tY5!uI8', 4),
        ('mN7#bV4$cX9!zL2', 4), ('jK8#lM3$nB6!pQ9', 4), ('fD5#gH8$jK3!lM7', 4),
        ('rT6#yU2$iO9!pL4', 4), ('wE3#rT8$yU5!iO2', 4), ('sD7#fG4$hJ9!kL6', 4),
    ]
    
    # Expand dataset with variations
    expanded_data = []
    for pwd, strength in sample_data:
        expanded_data.append((pwd, strength))
        # Add some variations
        if strength > 0:
            expanded_data.append((pwd + '!', min(strength + 1, 4)))
            expanded_data.append((pwd.lower(), max(strength - 1, 0)))
    
    return expanded_data


def prepare_dataset(password_data):
    """
    Prepare dataset for training
    
    Args:
        password_data: List of tuples (password, strength_label)
    
    Returns:
        X: Feature matrix
        y: Target labels
        feature_names: List of feature names
    """
    extractor = PasswordFeatureExtractor()
    
    X = []
    y = []
    
    for password, strength in password_data:
        features = extractor.extract_features(password)
        X.append(list(features.values()))
        y.append(strength)
    
    feature_names = list(extractor.extract_features("dummy").keys())
    
    return np.array(X), np.array(y), feature_names


# =====================================================
# PART 3: MODEL TRAINING WITH MULTIPLE ALGORITHMS
# =====================================================

class PasswordStrengthPredictor:
    """Train and use multiple ML models for password strength prediction"""
    
    def __init__(self):
        self.models = {}
        self.scaler = StandardScaler()
        self.feature_names = None
        self.best_model_name = None
        
    def train_models(self, X_train, y_train, X_test, y_test):
        """Train multiple ML models and compare performance"""
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Define models
        models = {
            'Random Forest': RandomForestClassifier(n_estimators=100, max_depth=10, random_state=42),
            'Gradient Boosting': GradientBoostingClassifier(n_estimators=100, max_depth=5, random_state=42),
            'Logistic Regression': LogisticRegression(max_iter=1000, random_state=42),
            'SVM': SVC(kernel='rbf', probability=True, random_state=42),
            'Naive Bayes': GaussianNB(),
            'Decision Tree': DecisionTreeClassifier(max_depth=10, random_state=42)
        }
        
        results = {}
        
        print("Training and evaluating models...\n")
        print("-" * 70)
        
        for name, model in models.items():
            # Train model
            if name in ['SVM', 'Logistic Regression', 'Naive Bayes']:
                model.fit(X_train_scaled, y_train)
                y_pred = model.predict(X_test_scaled)
            else:
                model.fit(X_train, y_train)
                y_pred = model.predict(X_test)
            
            # Calculate accuracy
            accuracy = accuracy_score(y_test, y_pred)
            
            # Store model and results
            self.models[name] = model
            results[name] = {
                'accuracy': accuracy,
                'predictions': y_pred
            }
            
            print(f"{name}:")
            print(f"  Accuracy: {accuracy:.4f}")
            print(f"  Classification Report:")
            print(classification_report(y_test, y_pred, zero_division=0))
            print("-" * 70)
        
        # Find best model
        self.best_model_name = max(results, key=lambda x: results[x]['accuracy'])
        print(f"\nBest Model: {self.best_model_name} with accuracy: {results[self.best_model_name]['accuracy']:.4f}")
        
        return results
    
    def predict(self, password):
        """Predict password strength using all models"""
        extractor = PasswordFeatureExtractor()
        features = extractor.extract_features(password)
        X = np.array([list(features.values())])
        
        predictions = {}
        probabilities = {}
        
        for name, model in self.models.items():
            if name in ['SVM', 'Logistic Regression', 'Naive Bayes']:
                X_scaled = self.scaler.transform(X)
                pred = model.predict(X_scaled)[0]
                if hasattr(model, 'predict_proba'):
                    prob = model.predict_proba(X_scaled)[0]
                else:
                    prob = None
            else:
                pred = model.predict(X)[0]
                if hasattr(model, 'predict_proba'):
                    prob = model.predict_proba(X)[0]
                else:
                    prob = None
            
            predictions[name] = pred
            probabilities[name] = prob
        
        # Ensemble prediction (voting)
        ensemble_pred = max(set(predictions.values()), key=list(predictions.values()).count)
        
        return {
            'predictions': predictions,
            'probabilities': probabilities,
            'ensemble': ensemble_pred,
            'best_model': predictions[self.best_model_name],
            'features': features
        }
    
    def save_models(self, filepath='password_models.pkl'):
        """Save trained models to file"""
        model_data = {
            'models': self.models,
            'scaler': self.scaler,
            'feature_names': self.feature_names,
            'best_model_name': self.best_model_name
        }
        with open(filepath, 'wb') as f:
            pickle.dump(model_data, f)
        print(f"Models saved to {filepath}")
    
    def load_models(self, filepath='password_models.pkl'):
        """Load trained models from file"""
        with open(filepath, 'rb') as f:
            model_data = pickle.load(f)
        
        self.models = model_data['models']
        self.scaler = model_data['scaler']
        self.feature_names = model_data['feature_names']
        self.best_model_name = model_data['best_model_name']
        print(f"Models loaded from {filepath}")


# =====================================================
# PART 4: FLASK API FOR INTEGRATION
# =====================================================

from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# Global predictor instance
predictor = None

@app.route('/train', methods=['POST'])
def train_model():
    """Endpoint to train the model"""
    global predictor
    
    try:
        # Create sample dataset
        password_data = create_sample_dataset()
        
        # Prepare dataset
        X, y, feature_names = prepare_dataset(password_data)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        # Train models
        predictor = PasswordStrengthPredictor()
        predictor.feature_names = feature_names
        results = predictor.train_models(X_train, y_train, X_test, y_test)
        
        # Save models
        predictor.save_models()
        
        return jsonify({
            'status': 'success',
            'message': 'Models trained successfully',
            'results': {name: {'accuracy': res['accuracy']} for name, res in results.items()},
            'best_model': predictor.best_model_name
        })
    
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/predict', methods=['POST'])
def predict_password():
    """Endpoint to predict password strength"""
    global predictor
    
    if predictor is None:
        try:
            predictor = PasswordStrengthPredictor()
            predictor.load_models()
        except:
            return jsonify({
                'status': 'error',
                'message': 'Model not trained. Please train the model first.'
            }), 400
    
    try:
        data = request.get_json()
        password = data.get('password', '')
        
        if not password:
            return jsonify({'status': 'error', 'message': 'Password is required'}), 400
        
        # Get prediction
        result = predictor.predict(password)
        
        # Map strength levels
        strength_map = {
            0: 'Very Weak',
            1: 'Weak',
            2: 'Moderate',
            3: 'Strong',
            4: 'Very Strong'
        }
        
        response = {
            'status': 'success',
            'password_length': len(password),
            'strength': strength_map[result['ensemble']],
            'strength_level': int(result['ensemble']),
            'predictions': {
                name: strength_map[pred] for name, pred in result['predictions'].items()
            },
            'best_model_prediction': strength_map[result['best_model']],
            'features': result['features']
        }
        
        return jsonify(response)
    
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'model_loaded': predictor is not None})

@app.route('/', methods=['GET'])
def index():
    """Root endpoint with API information"""
    return jsonify({
        "message": "Welcome to the Password Strength Predictor API",
        "version": "1.0",
             "endpoints": {
                 "predict": {
                     "url": "/predict",
                     "method": "POST",
                     "description": "Predict password strength",
                     "example": "curl -X POST http://localhost:5000/predict -H 'Content-Type: application/json' -d '{\"password\":\"MyP@ssw0rd\"}'"
                 },
                 "train": {
                     "url": "/train",
                     "method": "POST",
                     "description": "Retrain models"
                 },
                 "health": {
                     "url": "/health",
                     "method": "GET",
                     "description": "Health check"
                 }
             }
         }), 200
     

# =====================================================
# PART 5: MAIN EXECUTION
# =====================================================

def main():
    """Main function to train and test the model"""
    
    print("=" * 70)
    print("PASSWORD STRENGTH PREDICTION USING MACHINE LEARNING")
    print("=" * 70)
    print()
    
    # Step 1: Create dataset
    print("Step 1: Creating sample dataset...")
    password_data = create_sample_dataset()
    print(f"Dataset created with {len(password_data)} samples\n")
    
    # Step 2: Prepare features
    print("Step 2: Extracting features...")
    X, y, feature_names = prepare_dataset(password_data)
    print(f"Extracted {len(feature_names)} features")
    print(f"Features: {', '.join(feature_names[:5])}...\n")
    
    # Step 3: Split data
    print("Step 3: Splitting data...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    print(f"Training samples: {len(X_train)}")
    print(f"Testing samples: {len(X_test)}\n")
    
    # Step 4: Train models
    print("Step 4: Training models with multiple algorithms...\n")
    predictor = PasswordStrengthPredictor()
    predictor.feature_names = feature_names
    results = predictor.train_models(X_train, y_train, X_test, y_test)
    
    # Step 5: Save models
    print("\nStep 5: Saving models...")
    predictor.save_models()
    
    # Step 6: Test predictions
    print("\nStep 6: Testing predictions on sample passwords...\n")
    print("=" * 70)
    
    test_passwords = [
        '12345',
        'password',
        'Password1',
        'MyP@ssw0rd',
        'xK9$mP2#vL8@nQ5'
    ]
    
    strength_map = {0: 'Very Weak', 1: 'Weak', 2: 'Moderate', 3: 'Strong', 4: 'Very Strong'}
    
    for pwd in test_passwords:
        result = predictor.predict(pwd)
        print(f"\nPassword: {pwd}")
        print(f"Length: {len(pwd)}")
        print(f"Ensemble Prediction: {strength_map[result['ensemble']]}")
        print(f"Best Model Prediction: {strength_map[result['best_model']]}")
        print(f"Individual Predictions:")
        for model_name, pred in result['predictions'].items():
            print(f"  - {model_name}: {strength_map[pred]}")
        print("-" * 70)
    
    print("\n" + "=" * 70)
    print("TRAINING COMPLETE!")
    print("=" * 70)
    print("\nTo start the Flask API server, run:")
    print("python password_strength_predictor.py --api")
    print("\nOr use the predictor programmatically:")
    print("predictor.predict('your_password_here')")


if __name__ == '__main__':
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == '--api':
        # Start Flask API
        print("Starting Flask API server...")
        print("Training model first...")
        
        # Train model on startup
        password_data = create_sample_dataset()
        X, y, feature_names = prepare_dataset(password_data)
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        predictor = PasswordStrengthPredictor()
        predictor.feature_names = feature_names
        predictor.train_models(X_train, y_train, X_test, y_test)
        predictor.save_models()
        
        print("\nAPI server starting on http://localhost:5000")
        print("\nAvailable endpoints:")
        print("  POST /predict - Predict password strength")
        print("  POST /train - Retrain models")
        print("  GET /health - Health check")
        print("\nExample usage:")
        print("curl -X POST http://localhost:5000/predict -H 'Content-Type: application/json' -d '{\"password\":\"MyP@ssw0rd\"}'")
        
        app.run(debug=True, host='0.0.0.0', port=5000)
    else:
        # Run training and testing
        main()