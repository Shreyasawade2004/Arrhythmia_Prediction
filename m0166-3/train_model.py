import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import seaborn as sns
import matplotlib.pyplot as plt
from xgboost import XGBClassifier
import joblib  # Add this import for saving the model
from filterpy.kalman import KalmanFilter
from filterpy.common import Q_discrete_white_noise

def apply_kalman_filter(data, dim_x=2, dim_z=1):
    # Initialize Kalman filter
    kf = KalmanFilter(dim_x=dim_x, dim_z=dim_z)
    
    # State transition matrix - Optimized for arrhythmia predictions
    kf.F = np.array([[1., 0.1],  # Minimal velocity influence
                     [0., 0.99]])  # High velocity persistence
    
    # Measurement function
    kf.H = np.array([[1., 0.]])
    
    # Covariance matrix - Tuned for prediction smoothing
    kf.P = np.array([[2., 0.],
                     [0., 2.]])
    
    # Process noise - Balanced for arrhythmia detection
    kf.Q = Q_discrete_white_noise(dim=2, dt=0.1, var=0.01)
    
    # Measurement noise - Optimized for prediction confidence
    kf.R = 0.1
    
    # Initialize state with first measurement if available
    if len(data) > 0:
        kf.x = np.array([[data[0]], [0.]])
    else:
        kf.x = np.array([[0.], [0.]])
    
    # Arrays to store results
    filtered_state = []
    predictions = []
    
    for measurement in data:
        # Predict
        kf.predict()
        predictions.append(kf.x[0, 0])
        
        # Update
        kf.update(measurement)
        
        # Ensure the state stays within probability bounds
        kf.x[0, 0] = np.clip(kf.x[0, 0], 0, 1)
        kf.x[1, 0] = np.clip(kf.x[1, 0], -0.3, 0.3)  # Limit rate of change
        filtered_state.append(kf.x[0, 0])
    
    return np.array(filtered_state), np.array(predictions)

# Load the dataset
data = pd.read_csv('arrhythmia_data.csv')

# Separate features and target
X = data.drop('output', axis=1)
y = data['output']

# Split the data into training and testing sets
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Create and train the Random Forest model
rf_model = RandomForestClassifier(n_estimators=100, random_state=42)
rf_model.fit(X_train, y_train)

# Save the trained Random Forest model
joblib.dump(rf_model, 'random_forest_model.pkl')  # Save the model to a file

# Make predictions
y_pred = rf_model.predict(X_test)

# Calculate accuracy
accuracy = accuracy_score(y_test, y_pred)
print("\nModel Accuracy:", accuracy)

# Print detailed classification report
print("\nClassification Report:")
print(classification_report(y_test, y_pred))

# Get feature importance
feature_importance = pd.DataFrame({
    'feature': X.columns,
    'importance': rf_model.feature_importances_
})
feature_importance = feature_importance.sort_values('importance', ascending=False)

# Plot feature importance
plt.figure(figsize=(10, 6))
sns.barplot(x='importance', y='feature', data=feature_importance.head(10))
plt.title('Top 10 Most Important Features')
plt.tight_layout()
plt.savefig('feature_importance.png')

# Print confusion matrix
print("\nConfusion Matrix:")
cm = confusion_matrix(y_test, y_pred)
print(cm)

# Plot confusion matrix
plt.figure(figsize=(8, 6))
sns.heatmap(cm, annot=True, fmt='d', cmap='Blues')
plt.title('Confusion Matrix')
plt.ylabel('True Label')
plt.xlabel('Predicted Label')
plt.savefig('confusion_matrix.png')

# Print the top 10 most important features
print("\nTop 10 Most Important Features:")
print(feature_importance.head(10))

# Create and train the XGBoost model
xgb_model = XGBClassifier(eval_metric='mlogloss')
xgb_model.fit(X_train, y_train)

# Make predictions with XGBoost
y_pred_xgb = xgb_model.predict(X_test)

# Calculate accuracy for XGBoost
accuracy_xgb = accuracy_score(y_test, y_pred_xgb)
print("\nXGBoost Model Accuracy:", accuracy_xgb)

# Print detailed classification report for XGBoost
print("\nXGBoost Classification Report:")
print(classification_report(y_test, y_pred_xgb))

# Define the parameter grid for Random Forest
param_grid_rf = {
    'n_estimators': [50, 100, 200],
    'max_depth': [None, 10, 20, 30],
    'min_samples_split': [2, 5, 10]
}

# Create a GridSearchCV object for Random Forest
grid_search_rf = GridSearchCV(estimator=rf_model, param_grid=param_grid_rf, 
                               cv=3, n_jobs=-1, verbose=2)
grid_search_rf.fit(X_train, y_train)

# Use the best estimator from grid search
best_rf_model = grid_search_rf.best_estimator_

# Make predictions with the best Random Forest model
y_pred_rf = best_rf_model.predict(X_test)

# Calculate accuracy for the best Random Forest model
accuracy_rf = accuracy_score(y_test, y_pred_rf)
print("\nBest Random Forest Model Accuracy:", accuracy_rf)

# Repeat similar steps for XGBoost if desired
param_grid_xgb = {
    'n_estimators': [50, 100, 200],
    'max_depth': [3, 5, 7],
    'learning_rate': [0.01, 0.1, 0.2]
}

# Create a GridSearchCV object for XGBoost
grid_search_xgb = GridSearchCV(estimator=xgb_model, param_grid=param_grid_xgb, 
                                cv=3, n_jobs=-1, verbose=2)
grid_search_xgb.fit(X_train, y_train)

# Use the best estimator from grid search
best_xgb_model = grid_search_xgb.best_estimator_

# Make predictions with the best XGBoost model
y_pred_xgb_best = best_xgb_model.predict(X_test)

# Calculate accuracy for the best XGBoost model
accuracy_xgb_best = accuracy_score(y_test, y_pred_xgb_best)
print("\nBest XGBoost Model Accuracy:", accuracy_xgb_best)

# Apply Kalman Filter to the arrhythmia predictions
probabilities = best_xgb_model.predict_proba(X_test)
positive_probs = probabilities[:, 1]  # Probability of arrhythmia

# Apply Kalman filter to smooth the predictions
filtered_state, predictions = apply_kalman_filter(positive_probs)

# Create time steps for visualization
time_steps = np.arange(len(positive_probs))

# Plot the Kalman filter results for arrhythmia predictions
plt.figure(figsize=(12, 6))
plt.plot(time_steps, positive_probs, 'b.', label='Original Predictions', alpha=0.5)
plt.plot(time_steps, filtered_state, 'r-', label='Filtered Predictions', linewidth=2)
plt.plot(time_steps, predictions, 'g--', label='Kalman Predictions', alpha=0.7)
plt.title('Kalman Filter Applied to Arrhythmia Predictions')
plt.xlabel('Time Step')
plt.ylabel('Probability of Arrhythmia')
plt.legend()
plt.grid(True)
plt.ylim(-0.1, 1.1)
plt.tight_layout()
plt.savefig('arrhythmia_predictions.png')
plt.close()

print("\nKalman filter visualization has been saved as 'arrhythmia_predictions.png'")