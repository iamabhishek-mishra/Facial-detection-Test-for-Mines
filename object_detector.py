import cv2
import numpy as np
from datetime import datetime

class ObjectDetector:
    def __init__(self):
        """Initialize object detector with YOLO"""
        # YOLO class names
        self.classes = [
            'person', 'bicycle', 'car', 'motorcycle', 'airplane', 'bus', 'train', 'truck', 'boat',
            'traffic light', 'fire hydrant', 'stop sign', 'parking meter', 'bench', 'bird', 'cat',
            'dog', 'horse', 'sheep', 'cow', 'elephant', 'bear', 'zebra', 'giraffe', 'backpack',
            'umbrella', 'handbag', 'tie', 'suitcase', 'frisbee', 'skis', 'snowboard', 'sports ball',
            'kite', 'baseball bat', 'baseball glove', 'skateboard', 'surfboard', 'tennis racket',
            'bottle', 'wine glass', 'cup', 'fork', 'knife', 'spoon', 'bowl', 'banana', 'apple',
            'sandwich', 'orange', 'broccoli', 'carrot', 'hot dog', 'pizza', 'donut', 'cake',
            'chair', 'couch', 'potted plant', 'bed', 'dining table', 'toilet', 'tv', 'laptop',
            'mouse', 'remote', 'keyboard', 'cell phone', 'microwave', 'oven', 'toaster', 'sink',
            'refrigerator', 'book', 'clock', 'vase', 'scissors', 'teddy bear', 'hair drier',
            'toothbrush'
        ]
        
        # Clothing/appearance related items
        self.clothing_items = ['tie', 'backpack', 'handbag', 'suitcase', 'umbrella']
        
        # Work-related items
        self.work_items = ['laptop', 'keyboard', 'mouse', 'cell phone', 'book', 'cup']
        
        # Distraction items
        self.distraction_items = ['cell phone', 'tv', 'remote', 'sports ball']
        
        # Try to load YOLO (optional - will use simple detection if not available)
        self.use_yolo = False
        try:
            # Try to load YOLOv3-tiny (faster, smaller)
            self.net = cv2.dnn.readNet("yolov3-tiny.weights", "yolov3-tiny.cfg")
            self.use_yolo = True
            print("YOLO loaded successfully")
        except:
            print("YOLO not available - using simple object detection")
            self.net = None
        
        # Simple object detection using color and shape
        self.simple_detector = SimpleObjectDetector()
    
    def detect_objects(self, frame):
        """Detect objects in frame"""
        if self.use_yolo and self.net is not None:
            return self.detect_with_yolo(frame)
        else:
            return self.detect_simple(frame)
    
    def detect_with_yolo(self, frame):
        """Detect objects using YOLO"""
        height, width = frame.shape[:2]
        
        # Create blob
        blob = cv2.dnn.blobFromImage(frame, 1/255.0, (416, 416), swapRB=True, crop=False)
        self.net.setInput(blob)
        
        # Get output layer names
        layer_names = self.net.getLayerNames()
        output_layers = [layer_names[i - 1] for i in self.net.getUnconnectedOutLayers()]
        
        # Forward pass
        outputs = self.net.forward(output_layers)
        
        # Process detections
        detected_objects = []
        confidences = []
        boxes = []
        
        for output in outputs:
            for detection in output:
                scores = detection[5:]
                class_id = np.argmax(scores)
                confidence = scores[class_id]
                
                if confidence > 0.5:
                    # Get box coordinates
                    center_x = int(detection[0] * width)
                    center_y = int(detection[1] * height)
                    w = int(detection[2] * width)
                    h = int(detection[3] * height)
                    
                    x = int(center_x - w/2)
                    y = int(center_y - h/2)
                    
                    boxes.append([x, y, w, h])
                    confidences.append(float(confidence))
                    detected_objects.append(self.classes[class_id])
        
        # Non-maximum suppression
        indices = cv2.dnn.NMSBoxes(boxes, confidences, 0.5, 0.4)
        
        final_objects = []
        if len(indices) > 0:
            for i in indices.flatten():
                final_objects.append({
                    'object': detected_objects[i],
                    'confidence': confidences[i],
                    'box': boxes[i]
                })
        
        return self.analyze_detected_objects(final_objects)
    
    def detect_simple(self, frame):
        """Simple object detection without YOLO"""
        return self.simple_detector.detect(frame)
    
    def analyze_detected_objects(self, objects):
        """Analyze detected objects for appearance and context"""
        analysis = {
            'objects': objects,
            'has_person': False,
            'clothing_items': [],
            'work_items': [],
            'distraction_items': [],
            'professional_score': 50,
            'appearance_notes': []
        }
        
        for obj in objects:
            obj_name = obj['object']
            
            # Check for person
            if obj_name == 'person':
                analysis['has_person'] = True
            
            # Check clothing items
            if obj_name in self.clothing_items:
                analysis['clothing_items'].append(obj_name)
                if obj_name == 'tie':
                    analysis['professional_score'] += 20
                    analysis['appearance_notes'].append("Wearing tie (formal)")
                elif obj_name in ['backpack', 'suitcase']:
                    analysis['professional_score'] += 10
                    analysis['appearance_notes'].append(f"Has {obj_name} (prepared)")
            
            # Check work items
            if obj_name in self.work_items:
                analysis['work_items'].append(obj_name)
                if obj_name in ['laptop', 'keyboard', 'book']:
                    analysis['professional_score'] += 5
            
            # Check distractions
            if obj_name in self.distraction_items:
                analysis['distraction_items'].append(obj_name)
                analysis['professional_score'] -= 10
                analysis['appearance_notes'].append(f"Distraction: {obj_name}")
        
        # Determine appearance level
        score = analysis['professional_score']
        if score >= 80:
            analysis['appearance_level'] = 'Professional'
        elif score >= 60:
            analysis['appearance_level'] = 'Business Casual'
        elif score >= 40:
            analysis['appearance_level'] = 'Casual'
        else:
            analysis['appearance_level'] = 'Informal'
        
        return analysis


class SimpleObjectDetector:
    """Simple object detection using color and shape analysis"""
    
    def detect(self, frame):
        """Detect objects using simple methods"""
        analysis = {
            'objects': [],
            'has_person': True,  # Assume person is present
            'clothing_items': [],
            'work_items': [],
            'distraction_items': [],
            'professional_score': 50,
            'appearance_notes': [],
            'appearance_level': 'Unknown'
        }
        
        # Analyze clothing colors
        clothing_analysis = self.analyze_clothing_colors(frame)
        analysis.update(clothing_analysis)
        
        # Detect common objects by color/shape
        objects = self.detect_common_objects(frame)
        analysis['objects'] = objects
        
        return analysis
    
    def analyze_clothing_colors(self, frame):
        """Analyze clothing colors for professionalism"""
        height, width = frame.shape[:2]
        
        # Focus on torso area (middle of frame)
        torso_region = frame[height//3:2*height//3, width//4:3*width//4]
        
        # Convert to HSV
        hsv = cv2.cvtColor(torso_region, cv2.COLOR_BGR2HSV)
        
        # Analyze colors
        avg_saturation = np.mean(hsv[:, :, 1])
        avg_value = np.mean(hsv[:, :, 2])
        
        notes = []
        score = 50
        
        # Professional colors (low saturation, medium-high value)
        if avg_saturation < 50 and avg_value > 100:
            notes.append("Professional colors (neutral tones)")
            score += 20
            level = 'Professional'
        elif avg_saturation < 80 and avg_value > 80:
            notes.append("Business casual colors")
            score += 10
            level = 'Business Casual'
        elif avg_saturation > 100:
            notes.append("Bright/colorful clothing")
            score -= 10
            level = 'Casual'
        else:
            notes.append("Dark clothing")
            level = 'Casual'
        
        # Check for white/light colors (formal shirts)
        white_pixels = np.sum((hsv[:, :, 2] > 200) & (hsv[:, :, 1] < 30))
        total_pixels = torso_region.shape[0] * torso_region.shape[1]
        white_ratio = white_pixels / total_pixels
        
        if white_ratio > 0.3:
            notes.append("Light/white clothing (formal)")
            score += 15
            level = 'Professional'
        
        return {
            'professional_score': min(100, score),
            'appearance_notes': notes,
            'appearance_level': level
        }
    
    def detect_common_objects(self, frame):
        """Detect common objects by color/shape"""
        objects = []
        
        # Detect laptop (rectangular, dark)
        if self.detect_laptop(frame):
            objects.append({'object': 'laptop', 'confidence': 0.7, 'box': None})
        
        # Detect phone (small rectangle)
        if self.detect_phone(frame):
            objects.append({'object': 'cell phone', 'confidence': 0.6, 'box': None})
        
        # Detect cup/mug (circular)
        if self.detect_cup(frame):
            objects.append({'object': 'cup', 'confidence': 0.6, 'box': None})
        
        return objects
    
    def detect_laptop(self, frame):
        """Simple laptop detection"""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, 50, 150)
        
        # Look for rectangular shapes in lower part of frame
        height = frame.shape[0]
        lower_region = edges[height//2:, :]
        
        # Count edge pixels
        edge_density = np.sum(lower_region > 0) / lower_region.size
        
        return edge_density > 0.05
    
    def detect_phone(self, frame):
        """Simple phone detection"""
        # Look for small rectangular objects
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, 50, 150)
        
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        for contour in contours:
            area = cv2.contourArea(contour)
            if 1000 < area < 10000:  # Phone-sized
                x, y, w, h = cv2.boundingRect(contour)
                aspect_ratio = float(w) / h if h > 0 else 0
                if 0.4 < aspect_ratio < 0.7:  # Phone aspect ratio
                    return True
        
        return False
    
    def detect_cup(self, frame):
        """Simple cup detection"""
        # Look for circular shapes
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        blurred = cv2.GaussianBlur(gray, (9, 9), 2)
        
        circles = cv2.HoughCircles(
            blurred,
            cv2.HOUGH_GRADIENT,
            dp=1,
            minDist=50,
            param1=50,
            param2=30,
            minRadius=10,
            maxRadius=50
        )
        
        return circles is not None
