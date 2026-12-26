# CardioEdge - Optimized ECG Detection Configuration
# Selected from 27 optimization experiments

SAMPLE_RATE = 360

MIN_THRESHOLD = 400
MAX_THRESHOLD = 1200
THRESHOLD_MULTIPLIER = 3.0

REFRACTORY_SAMPLES = 72

# Validation results across five MIT-BIH records
VALIDATION_F1 = 98.681
VALIDATION_SENSITIVITY = 98.815
VALIDATION_PRECISION = 98.547
