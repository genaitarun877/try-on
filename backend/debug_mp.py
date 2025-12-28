import sys
print(f"Python Version: {sys.version}")
try:
    import mediapipe as mp
    print(f"MediaPipe File: {mp.__file__}")
    print(f"Has solutions? {hasattr(mp, 'solutions')}")
    if hasattr(mp, 'solutions'):
        print("mp.solutions available")
    else:
        print("mp.solutions MISSING. layout of mp:")
        print(dir(mp))
except ImportError as e:
    print(f"ImportError: {e}")
except Exception as e:
    print(f"Error: {e}")
