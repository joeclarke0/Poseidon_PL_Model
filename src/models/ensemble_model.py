"""
Ensemble Model for Premier League Prediction
Combines multiple algorithms for improved prediction accuracy
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
import logging
import joblib
import os
from datetime import datetime

from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.preprocessing import StandardScaler
import xgboost as xgb
import lightgbm as lgb

class PremierLeagueEnsemble:
    def __init__(self, config: Dict = None):
        self.logger = logging.getLogger(__name__)
        self.config = config or {}
        
        # Initialize models
        self.models = {}
        self.scalers = {}
        self.feature_importance = {}
        self.model_performance = {}
        
        # Ensemble weights
        self.ensemble_weights = {
            'xgboost': 0.4,
            'lightgbm': 0.4,
            'random_forest': 0.2
        }
        
    def prepare_data(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.Series]:
        """Prepare data for training"""
        # Remove non-numeric columns and target
        feature_columns = df.select_dtypes(include=[np.number]).columns
        feature_columns = [col for col in feature_columns if col != 'target']
        
        X = df[feature_columns]
        y = df['target']
        
        # Handle missing values
        X = X.fillna(0)
        
        return X, y
    
    def train_models(self, df: pd.DataFrame, test_size: float = 0.2, random_state: int = 42):
        """Train all ensemble models"""
        self.logger.info("Training ensemble models")
        
        # Prepare data
        X, y = self.prepare_data(df)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state, stratify=y
        )
        
        # Train XGBoost
        self._train_xgboost(X_train, y_train, X_test, y_test)
        
        # Train LightGBM
        self._train_lightgbm(X_train, y_train, X_test, y_test)
        
        # Train Random Forest
        self._train_random_forest(X_train, y_train, X_test, y_test)
        
        # Train Logistic Regression
        self._train_logistic_regression(X_train, y_train, X_test, y_test)
        
        # Calculate ensemble performance
        self._calculate_ensemble_performance(X_test, y_test)
        
        self.logger.info("All models trained successfully")
    
    def _train_xgboost(self, X_train: pd.DataFrame, y_train: pd.Series, 
                       X_test: pd.DataFrame, y_test: pd.Series):
        """Train XGBoost model"""
        self.logger.info("Training XGBoost model")
        
        # XGBoost parameters
        params = {
            'max_depth': 6,
            'learning_rate': 0.1,
            'n_estimators': 100,
            'subsample': 0.8,
            'colsample_bytree': 0.8,
            'random_state': 42,
            'eval_metric': 'mlogloss'
        }
        
        # Train model
        model = xgb.XGBClassifier(**params)
        model.fit(X_train, y_train)
        
        # Evaluate
        y_pred = model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        
        # Store results
        self.models['xgboost'] = model
        self.model_performance['xgboost'] = {
            'accuracy': accuracy,
            'predictions': y_pred,
            'probabilities': model.predict_proba(X_test)
        }
        self.feature_importance['xgboost'] = model.feature_importances_
        
        self.logger.info(f"XGBoost accuracy: {accuracy:.4f}")
    
    def _train_lightgbm(self, X_train: pd.DataFrame, y_train: pd.Series,
                        X_test: pd.DataFrame, y_test: pd.Series):
        """Train LightGBM model"""
        self.logger.info("Training LightGBM model")
        
        # LightGBM parameters
        params = {
            'num_leaves': 31,
            'learning_rate': 0.1,
            'n_estimators': 100,
            'feature_fraction': 0.8,
            'random_state': 42,
            'objective': 'multiclass',
            'num_class': 3
        }
        
        # Train model
        model = lgb.LGBMClassifier(**params)
        model.fit(X_train, y_train)
        
        # Evaluate
        y_pred = model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        
        # Store results
        self.models['lightgbm'] = model
        self.model_performance['lightgbm'] = {
            'accuracy': accuracy,
            'predictions': y_pred,
            'probabilities': model.predict_proba(X_test)
        }
        self.feature_importance['lightgbm'] = model.feature_importances_
        
        self.logger.info(f"LightGBM accuracy: {accuracy:.4f}")
    
    def _train_random_forest(self, X_train: pd.DataFrame, y_train: pd.Series,
                            X_test: pd.DataFrame, y_test: pd.Series):
        """Train Random Forest model"""
        self.logger.info("Training Random Forest model")
        
        # Random Forest parameters
        params = {
            'n_estimators': 100,
            'max_depth': 10,
            'min_samples_split': 5,
            'min_samples_leaf': 2,
            'random_state': 42
        }
        
        # Train model
        model = RandomForestClassifier(**params)
        model.fit(X_train, y_train)
        
        # Evaluate
        y_pred = model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        
        # Store results
        self.models['random_forest'] = model
        self.model_performance['random_forest'] = {
            'accuracy': accuracy,
            'predictions': y_pred,
            'probabilities': model.predict_proba(X_test)
        }
        self.feature_importance['random_forest'] = model.feature_importances_
        
        self.logger.info(f"Random Forest accuracy: {accuracy:.4f}")
    
    def _train_logistic_regression(self, X_train: pd.DataFrame, y_train: pd.Series,
                                  X_test: pd.DataFrame, y_test: pd.Series):
        """Train Logistic Regression model"""
        self.logger.info("Training Logistic Regression model")
        
        # Scale features for logistic regression
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        
        # Train model
        model = LogisticRegression(random_state=42, max_iter=1000)
        model.fit(X_train_scaled, y_train)
        
        # Evaluate
        y_pred = model.predict(X_test_scaled)
        accuracy = accuracy_score(y_test, y_pred)
        
        # Store results
        self.models['logistic_regression'] = model
        self.scalers['logistic_regression'] = scaler
        self.model_performance['logistic_regression'] = {
            'accuracy': accuracy,
            'predictions': y_pred,
            'probabilities': model.predict_proba(X_test_scaled)
        }
        
        self.logger.info(f"Logistic Regression accuracy: {accuracy:.4f}")
    
    def _calculate_ensemble_performance(self, X_test: pd.DataFrame, y_test: pd.Series):
        """Calculate ensemble performance"""
        self.logger.info("Calculating ensemble performance")
        
        # Get predictions from all models
        predictions = {}
        probabilities = {}
        
        for name, model in self.models.items():
            if name == 'logistic_regression':
                X_scaled = self.scalers[name].transform(X_test)
                predictions[name] = model.predict(X_scaled)
                probabilities[name] = model.predict_proba(X_scaled)
            else:
                predictions[name] = model.predict(X_test)
                probabilities[name] = model.predict_proba(X_test)
        
        # Weighted ensemble prediction
        ensemble_probs = np.zeros((len(X_test), 3))
        
        for name, weight in self.ensemble_weights.items():
            if name in probabilities:
                ensemble_probs += weight * probabilities[name]
        
        ensemble_pred = np.argmax(ensemble_probs, axis=1)
        ensemble_accuracy = accuracy_score(y_test, ensemble_pred)
        
        self.model_performance['ensemble'] = {
            'accuracy': ensemble_accuracy,
            'predictions': ensemble_pred,
            'probabilities': ensemble_probs
        }
        
        self.logger.info(f"Ensemble accuracy: {ensemble_accuracy:.4f}")
    
    def predict(self, X: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        """Make ensemble predictions"""
        ensemble_probs = np.zeros((len(X), 3))
        
        for name, model in self.models.items():
            weight = self.ensemble_weights.get(name, 0.25)
            
            if name == 'logistic_regression':
                X_scaled = self.scalers[name].transform(X)
                probs = model.predict_proba(X_scaled)
            else:
                probs = model.predict_proba(X)
            
            ensemble_probs += weight * probs
        
        predictions = np.argmax(ensemble_probs, axis=1)
        confidence = np.max(ensemble_probs, axis=1)
        
        return predictions, confidence
    
    def get_feature_importance(self, feature_names: List[str]) -> pd.DataFrame:
        """Get feature importance from all models"""
        importance_data = []
        
        for model_name, importance in self.feature_importance.items():
            for i, feature in enumerate(feature_names):
                importance_data.append({
                    'model': model_name,
                    'feature': feature,
                    'importance': importance[i]
                })
        
        df = pd.DataFrame(importance_data)
        return df.sort_values('importance', ascending=False)
    
    def save_models(self, output_dir: str = "data/models"):
        """Save trained models"""
        os.makedirs(output_dir, exist_ok=True)
        
        # Save models
        for name, model in self.models.items():
            model_path = os.path.join(output_dir, f"{name}_model.pkl")
            joblib.dump(model, model_path)
            self.logger.info(f"Saved {name} model to {model_path}")
        
        # Save scalers
        for name, scaler in self.scalers.items():
            scaler_path = os.path.join(output_dir, f"{name}_scaler.pkl")
            joblib.dump(scaler, scaler_path)
            self.logger.info(f"Saved {name} scaler to {scaler_path}")
        
        # Save performance metrics
        performance_path = os.path.join(output_dir, "model_performance.json")
        with open(performance_path, 'w') as f:
            # Convert numpy arrays to lists for JSON serialization
            performance_dict = {}
            for name, metrics in self.model_performance.items():
                performance_dict[name] = {
                    'accuracy': float(metrics['accuracy']),
                    'predictions': metrics['predictions'].tolist(),
                    'probabilities': metrics['probabilities'].tolist()
                }
            json.dump(performance_dict, f)
        
        self.logger.info(f"Saved performance metrics to {performance_path}")
    
    def load_models(self, model_dir: str = "data/models"):
        """Load trained models"""
        model_files = {
            'xgboost': 'xgboost_model.pkl',
            'lightgbm': 'lightgbm_model.pkl',
            'random_forest': 'random_forest_model.pkl',
            'logistic_regression': 'logistic_regression_model.pkl'
        }
        
        scaler_files = {
            'logistic_regression': 'logistic_regression_scaler.pkl'
        }
        
        # Load models
        for name, filename in model_files.items():
            model_path = os.path.join(model_dir, filename)
            if os.path.exists(model_path):
                self.models[name] = joblib.load(model_path)
                self.logger.info(f"Loaded {name} model from {model_path}")
        
        # Load scalers
        for name, filename in scaler_files.items():
            scaler_path = os.path.join(model_dir, filename)
            if os.path.exists(scaler_path):
                self.scalers[name] = joblib.load(scaler_path)
                self.logger.info(f"Loaded {name} scaler from {scaler_path}")
    
    def get_performance_summary(self) -> pd.DataFrame:
        """Get performance summary of all models"""
        summary_data = []
        
        for name, metrics in self.model_performance.items():
            summary_data.append({
                'model': name,
                'accuracy': metrics['accuracy']
            })
        
        return pd.DataFrame(summary_data).sort_values('accuracy', ascending=False)

if __name__ == "__main__":
    # Example usage
    ensemble = PremierLeagueEnsemble()
    
    # Load features
    features_df = pd.read_csv("data/processed/features.csv")
    
    # Train models
    ensemble.train_models(features_df)
    
    # Save models
    ensemble.save_models()
    
    # Print performance summary
    print("Model Performance Summary:")
    print(ensemble.get_performance_summary()) 