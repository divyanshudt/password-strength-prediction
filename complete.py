

import sys
import argparse
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
import warnings
warnings.filterwarnings('ignore')

try:
    from password_strength_predictor import (
        PasswordStrengthPredictor, 
        PasswordFeatureExtractor,
        prepare_dataset
    )
    from dataset_loader import PasswordDatasetLoader, DatasetAnalyzer
except ImportError:
    print("ERROR: Required modules not found!")
    print("Make sure password_strength_predictor.py and dataset_loader.py are in the same directory")
    sys.exit(1)


class IntegratedPasswordSystem:
    """Complete integrated password strength prediction system"""
    
    def __init__(self, data_dir='datasets', model_file='password_models.pkl'):
        self.data_dir = data_dir
        self.model_file = model_file
        self.loader = PasswordDatasetLoader(data_dir=data_dir)
        self.predictor = None
        self.dataset = None
        
    def download_and_prepare_datasets(self):
        """Download and prepare all datasets"""
        print("\n" + "="*70)
        print("STEP 1: DOWNLOADING AND PREPARING DATASETS")
        print("="*70)
        
        
        self.dataset = self.loader.create_comprehensive_dataset(
            use_rockyou=True,
            use_common=True,
            use_kaggle=True,
            use_custom=True,              
            custom_filename='data.csv',
            generate_strong=True,
            balance=True
        )
        
        if not self.dataset:
            print("\nERROR: Failed to create dataset!")
            return False
        
        
        analyzer = DatasetAnalyzer()
        analyzer.analyze_dataset(self.dataset)
        
       
        dataset_file = self.loader.save_dataset(self.dataset, 'password_dataset.csv')
        
        print(f"\nDataset prepared successfully!")
        print(f"Saved to: {dataset_file}")
        print(f"Total samples: {len(self.dataset)}")
        
        return True
    
    def load_existing_dataset(self, filename='password_dataset.csv'):
        print(f"\nLoading existing dataset: {filename}")
        self.dataset = self.loader.load_saved_dataset(filename)
        
        if not self.dataset:
            print(f"ERROR: Could not load dataset from {filename}")
            return False
        
        print(f"Loaded {len(self.dataset)} samples")
        return True
    
    def train_models(self):
        print("\n" + "="*70)
        print("STEP 2: TRAINING MACHINE LEARNING MODELS")
        print("="*70)
        
        if not self.dataset:
            print("\nNo dataset available. Loading from file...")
            if not self.load_existing_dataset():
                print("ERROR: No dataset available for training!")
                return False
        
        
        print("\nExtracting features from passwords...")
        X, y, feature_names = prepare_dataset(self.dataset)
        print(f"Extracted {len(feature_names)} features from {len(X)} samples")
        
    
        print("\nSplitting data into train/test sets...")
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        print(f"Training samples: {len(X_train)}")
        print(f"Testing samples: {len(X_test)}")
        
        
        print("\nTraining models with multiple algorithms...")
        self.predictor = PasswordStrengthPredictor()
        self.predictor.feature_names = feature_names
        
        results = self.predictor.train_models(X_train, y_train, X_test, y_test)
        
        
        print(f"\nSaving models to {self.model_file}...")
        self.predictor.save_models(self.model_file)
        
        print("\nTraining complete!")
        print(f"Best model: {self.predictor.best_model_name}")
        print(f"Models saved to: {self.model_file}")
        
        return True
    
    def test_predictions(self):
        """Test the trained models"""
        print("\n" + "="*70)
        print("STEP 3: TESTING PREDICTIONS")
        print("="*70)
        
        if not self.predictor:
            print("\nLoading trained models...")
            self.predictor = PasswordStrengthPredictor()
            try:
                self.predictor.load_models(self.model_file)
            except:
                print(f"ERROR: Could not load models from {self.model_file}")
                print("Please train the models first using --train")
                return False
        test_passwords = [
            '12345',
            'password',
            'Password1',
            'P@ssw0rd',
            'MyP@ssw0rd123',
            'xK9$mP2#vL8@nQ5!Yx',
            'admin',
            'Tr0ub4dor&3',
            'correcthorsebatterystaple',
            'aB3#xY9$pQ2!mK8'
        ]
        
        strength_map = {
            0: 'Very Weak',
            1: 'Weak',
            2: 'Moderate',
            3: 'Strong',
            4: 'Very Strong'
        }
        
        print("\nTesting sample passwords:\n")
        print("-" * 70)
        
        for pwd in test_passwords:
            result = self.predictor.predict(pwd)
            
            print(f"\nPassword: {pwd}")
            print(f"Length: {len(pwd)}")
            print(f"Ensemble Prediction: {strength_map[result['ensemble']]}")
            print(f"Best Model ({self.predictor.best_model_name}): {strength_map[result['best_model']]}")
            print(f"All Predictions:")
            for model_name, pred in result['predictions'].items():
                print(f"  • {model_name:20} → {strength_map[pred]}")
            print("-" * 70)
        
        print("\n✓ Testing complete!")
        
        return True
    
    def start_api_server(self, host='0.0.0.0', port=5000):
        """Start the Flask API server"""
        print("\n" + "="*70)
        print("STEP 4: STARTING API SERVER")
        print("="*70)
        
        if not self.predictor:
            print("\nLoading trained models...")
            self.predictor = PasswordStrengthPredictor()
            try:
                self.predictor.load_models(self.model_file)
                print("Models loaded successfully")
            except:
                print(f"ERROR: Could not load models from {self.model_file}")
                print("Please train the models first using --train")
                return False
        from password_strength_predictor import app, predictor as global_predictor
        
        try:
            from flask_cors import CORS
            CORS(app)  
            print("CORS enabled for the API.")
        except ImportError:
            print("WARNING: flask_cors not installed. CORS errors may occur.")
            print("To fix: pip install flask-cors")
    

        
        
        import password_strength_predictor
        password_strength_predictor.predictor = self.predictor
        
        print(f"\nAPI server starting on http://{host}:{port}")
        print("\nAvailable endpoints:")
        print(f"POST http://{host}:{port}/predict - Predict password strength")
        print(f"POST http://{host}:{port}/train - Retrain models")
        print(f"GET  http://{host}:{port}/health - Health check")
        
        print("\nExample usage:")
        print(f"  curl -X POST http://{host}:{port}/predict \\")
        print(f"       -H 'Content-Type: application/json' \\")
        print(f"       -d '{{\"password\":\"MyP@ssw0rd\"}}'")
        
        print("\n" + "="*70)
        print("Press Ctrl+C to stop the server")
        print("="*70 + "\n")
        
        
        app.run(debug=False, host=host, port=port)
        
        return True
    
    def run_complete_pipeline(self):
        print("\n" + "="*70)
        print("COMPLETE PASSWORD STRENGTH PREDICTION SYSTEM")
        print("="*70)
        
        
        print("\nStarting complete pipeline...")
        if not self.download_and_prepare_datasets():
            print("\n✗ Failed to prepare datasets")
            return False
        
        
        if not self.train_models():
            print("\n✗ Failed to train models")
            return False
        
       
        if not self.test_predictions():
            print("\n✗ Failed to test predictions")
            return False
        
        print("\n" + "="*70)
        print("ALL STEPS COMPLETED SUCCESSFULLY!")
        print("="*70)
        
        start_api = input("\nDo you want to start the API server? (y/n): ").lower()
        if start_api == 'y':
            self.start_api_server()
        else:
            print("\n✓ System ready! You can start the API server later using:")
            print("  python complete.py --api")
        
        return True


def main():
    """Main function with CLI"""
    parser = argparse.ArgumentParser(
        description='Complete Password Strength Prediction System'
    )
    
    parser.add_argument(
        '--download',
        action='store_true',
        help='Download and prepare datasets'
    )
    
    parser.add_argument(
        '--train',
        action='store_true',
        help='Train ML models'
    )
    
    parser.add_argument(
        '--test',
        action='store_true',
        help='Test predictions on sample passwords'
    )
    
    parser.add_argument(
        '--api',
        action='store_true',
        help='Start API server'
    )
    
    parser.add_argument(
        '--all',
        action='store_true',
        help='Run complete pipeline (download, train, test, api)'
    )
    
    parser.add_argument(
        '--dataset',
        type=str,
        default='password_dataset.csv',
        help='Dataset filename (default: password_dataset.csv)'
    )
    
    parser.add_argument(
        '--model',
        type=str,
        default='password_models.pkl',
        help='Model filename (default: password_models.pkl)'
    )
    
    parser.add_argument(
        '--port',
        type=int,
        default=5000,
        help='API server port (default: 5000)'
    )
    
    args = parser.parse_args()
    
  
    system = IntegratedPasswordSystem(
        data_dir='datasets',
        model_file=args.model
    )
    
    
    if args.all:
        system.run_complete_pipeline()
    
    else:
        executed = False
        
        if args.download:
            system.download_and_prepare_datasets()
            executed = True
        
        if args.train:
            system.train_models()
            executed = True
        
        if args.test:
            system.test_predictions()
            executed = True
        
        if args.api:
            system.start_api_server(port=args.port)
            executed = True
        
        if not executed:
            parser.print_help()
            print("\n" + "="*70)
            print("QUICK START")
            print("="*70)
            print("\n1. Run everything at once:")
            print("   python complete.py --all")
            print("\n2. Or step by step:")
            print("   python complete.py --download")
            print("   python complete.py --train")
            print("   python complete.py --test")
            print("   python complete.py --api")
            print("\n3. Just start the API (requires trained models):")
            print("   python complete.py --api")


if __name__ == '__main__':
    main()
