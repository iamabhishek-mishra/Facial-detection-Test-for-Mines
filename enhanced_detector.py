import cv2
import numpy as np
from datetime import datetime
from collections import deque

class EnhancedSleepinessDetector:
    def __init__(self):
        # Load cascades
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        self.eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')
        self.smile_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_smile.xml')
        
        # Sleepiness tracking
        self.ear_history = deque(maxlen=30)
        self.blink_counter = 0
        self.blink_history = deque(maxlen=60)
        self.yawn_counter = 0
        self.head_pose_history = deque(maxlen=20)
        self.eye_closure_duration = 0
        self.slow_blink_count = 0
        
        # Thresholds
        self.EAR_THRESHOLD = 0.21
        self.CONSECUTIVE_FRAMES = 3
        self.YAWN_THRESHOLD = 0.6
        self.SLOW_BLINK_THRESHOLD = 10  # frames
        
        # State tracking
        self.consecutive_closed = 0
        self.is_drowsy = False
        self.last_blink_time = datetime.now()
        
        # Enhanced fatigue indicators
        self.fatigue_score = 0
        self.micro_sleep_detected = False
        
        # Detailed states with more granularity
        self.states = {
            'alert': {'score': 100, 'color': (0, 255, 0), 'message': 'Alert and Focused'},
            'normal': {'score': 80, 'color': (0, 200, 200), 'message': 'Normal State'},
            'slightly_tired': {'score': 60, 'color': (0, 165, 255), 'message': 'Slightly Tired'},
            'tired': {'score': 40, 'color': (0, 100, 255), 'message': 'Tired - Take a Break'},
            'very_tired': {'score': 20, 'color': (0, 50, 200), 'message': 'Very Tired - Rest Needed'},
            'drowsy': {'score': 10, 'color': (0, 0, 255), 'message': 'DROWSY - Stop Activity!'},
            'microsleep': {'score': 0, 'color': (0, 0, 150), 'message': 'MICROSLEEP DETECTED!'}
        }
    
    def calculate_ear(self, eye):
        """Calculate Eye Aspect Ratio"""
        if len(eye) < 6:
            return 0.25
        
        # Vertical distances
        A = np.linalg.norm(np.array([eye[1][0], eye[1][1]]) - np.array([eye[5][0], eye[5][1]]))
        B = np.linalg.norm(np.array([eye[2][0], eye[2][1]]) - np.array([eye[4][0], eye[4][1]]))
        
        # Horizontal distance
        C = np.linalg.norm(np.array([eye[0][0], eye[0][1]]) - np.array([eye[3][0], eye[3][1]]))
        
        if C == 0:
            return 0.25
        
        ear = (A + B) / (2.0 * C)
        return ear
    
    def detect_eyes(self, face_roi):
        """Detect eyes and calculate EAR"""
        gray_face = cv2.cvtColor(face_roi, cv2.COLOR_BGR2GRAY)
        eyes = self.eye_cascade.detectMultiScale(gray_face, 1.1, 5, minSize=(20, 20))
        
        if len(eyes) >= 2:
            # Sort eyes by x coordinate (left to right)
            eyes = sorted(eyes, key=lambda x: x[0])
            
            # Calculate EAR for both eyes
            left_eye = eyes[0]
            right_eye = eyes[1]
            
            # Create eye points (simplified)
            left_points = self.get_eye_points(left_eye)
            right_points = self.get_eye_points(right_eye)
            
            left_ear = self.calculate_ear(left_points)
            right_ear = self.calculate_ear(right_points)
            
            avg_ear = (left_ear + right_ear) / 2.0
            
            return avg_ear, len(eyes), True
        
        return 0.15, 0, False

    def get_eye_points(self, eye):
        """Get simplified eye points for EAR calculation"""
        x, y, w, h = eye
        points = [
            (x, y + h//2),           # Left corner
            (x + w//4, y),           # Top left
            (x + w//2, y),           # Top center
            (x + 3*w//4, y),         # Top right
            (x + w, y + h//2),       # Right corner
            (x + w//2, y + h)        # Bottom center
        ]
        return points
    
    def detect_yawn(self, face_roi):
        """Detect yawning"""
        gray_face = cv2.cvtColor(face_roi, cv2.COLOR_BGR2GRAY)
        
        # Look for mouth opening (using smile cascade inverted)
        mouth_region = gray_face[gray_face.shape[0]//2:, :]
        
        # Calculate mouth aspect ratio
        height, width = mouth_region.shape
        mouth_area = np.sum(mouth_region < 100) / (height * width)
        
        is_yawning = mouth_area > 0.15
        
        if is_yawning:
            self.yawn_counter += 1
        
        return is_yawning, mouth_area
    
    def detect_head_pose(self, face):
        """Detect head tilting (drowsiness indicator)"""
        x, y, w, h = face
        
        # Calculate aspect ratio
        aspect_ratio = w / h if h > 0 else 1.0
        
        # Head tilting if aspect ratio is unusual
        is_tilted = aspect_ratio < 0.7 or aspect_ratio > 1.3
        
        self.head_pose_history.append(aspect_ratio)
        
        return is_tilted, aspect_ratio
    
    def calculate_blink_rate(self):
        """Calculate blinks per minute"""
        if len(self.blink_history) == 0:
            return 0
        
        recent_blinks = sum(self.blink_history)
        blinks_per_minute = recent_blinks * (60 / len(self.blink_history))
        
        return blinks_per_minute
    
    def analyze_sleepiness(self, ear, eyes_detected, is_yawning, is_tilted, blink_rate):
        """Comprehensive sleepiness analysis with enhanced fatigue detection"""
        score = 100
        indicators = []
        
        # Track eye closure duration
        if ear < 0.15:
            self.eye_closure_duration += 1
        else:
            if self.eye_closure_duration > self.SLOW_BLINK_THRESHOLD:
                self.slow_blink_count += 1
                indicators.append("Slow blink detected (fatigue sign)")
            self.eye_closure_duration = 0
        
        # Microsleep detection (eyes closed > 2 seconds)
        if self.eye_closure_duration > 60:  # ~2 seconds at 30fps
            self.micro_sleep_detected = True
            indicators.append("MICROSLEEP EPISODE")
            score = 0
        
        # EAR analysis with more granularity
        if ear < 0.12:
            score -= 50
            indicators.append("Eyes nearly closed (critical)")
        elif ear < 0.15:
            score -= 40
            indicators.append("Eyes nearly closed")
        elif ear < 0.18:
            score -= 30
            indicators.append("Very droopy eyes")
        elif ear < 0.21:
            score -= 20
            indicators.append("Droopy eyes")
        elif ear < 0.23:
            score -= 10
            indicators.append("Slightly droopy eyes")
        
        # Blink rate analysis with more detail
        if blink_rate > 35:
            score -= 20
            indicators.append("Excessive blinking (stress/fatigue)")
        elif blink_rate > 30:
            score -= 15
            indicators.append("High blink rate")
        elif blink_rate < 8:
            score -= 15
            indicators.append("Very low blink rate (staring/fatigue)")
        elif blink_rate < 10:
            score -= 10
            indicators.append("Reduced blinking")
        
        # Slow blink analysis
        if self.slow_blink_count > 3:
            score -= 15
            indicators.append("Multiple slow blinks (fatigue)")
        
        # Yawning with frequency tracking
        if is_yawning:
            score -= 20
            indicators.append("Yawning detected")
            if self.yawn_counter > 5:
                score -= 10
                indicators.append("Frequent yawning (high fatigue)")
        
        # Head pose analysis
        if is_tilted:
            score -= 15
            indicators.append("Head tilting (loss of focus)")
        
        # Eyes not detected (closed or looking away)
        if not eyes_detected:
            score -= 25
            indicators.append("Eyes closed/not visible")
        
        # Calculate fatigue score trend
        self.fatigue_score = max(0, score)
        
        # Determine state with enhanced granularity
        if self.micro_sleep_detected:
            state = 'microsleep'
            self.micro_sleep_detected = False  # Reset
        elif score >= 90:
            state = 'alert'
        elif score >= 70:
            state = 'normal'
        elif score >= 55:
            state = 'slightly_tired'
        elif score >= 35:
            state = 'tired'
        elif score >= 15:
            state = 'very_tired'
        elif score >= 5:
            state = 'drowsy'
        else:
            state = 'microsleep'
        
        return state, max(0, score), indicators
    
    def analyze_frame(self, frame):
        """Main analysis function"""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)
        
        if len(faces) == 0:
            return None
        
        # Get largest face
        face = max(faces, key=lambda f: f[2] * f[3])
        x, y, w, h = face
        face_roi = frame[y:y+h, x:x+w]
        
        # Detect eyes and calculate EAR
        ear, num_eyes, eyes_detected = self.detect_eyes(face_roi)
        self.ear_history.append(ear)
        
        # Detect blinks
        if ear < self.EAR_THRESHOLD:
            self.consecutive_closed += 1
        else:
            if self.consecutive_closed >= self.CONSECUTIVE_FRAMES:
                self.blink_counter += 1
                self.blink_history.append(1)
            else:
                self.blink_history.append(0)
            self.consecutive_closed = 0
        
        # Detect yawning
        is_yawning, mouth_area = self.detect_yawn(face_roi)
        
        # Detect head pose
        is_tilted, head_ratio = self.detect_head_pose(face)
        
        # Calculate blink rate
        blink_rate = self.calculate_blink_rate()
        
        # Analyze sleepiness
        state, score, indicators = self.analyze_sleepiness(
            ear, eyes_detected, is_yawning, is_tilted, blink_rate
        )
        
        # Calculate average EAR
        avg_ear = np.mean(list(self.ear_history)) if len(self.ear_history) > 0 else ear
        
        return {
            'face': face,
            'ear': ear,
            'avg_ear': avg_ear,
            'eyes_detected': eyes_detected,
            'num_eyes': num_eyes,
            'is_yawning': is_yawning,
            'mouth_area': mouth_area,
            'is_tilted': is_tilted,
            'head_ratio': head_ratio,
            'blink_count': self.blink_counter,
            'blink_rate': blink_rate,
            'state': state,
            'score': score,
            'indicators': indicators,
            'state_info': self.states[state],
            'timestamp': datetime.now().isoformat()
        }
