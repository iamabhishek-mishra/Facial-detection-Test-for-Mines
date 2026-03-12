import tkinter as tk
from tkinter import ttk, messagebox
import cv2
from PIL import Image, ImageTk
import threading
from enhanced_detector import EnhancedSleepinessDetector
from object_detector import ObjectDetector
from datetime import datetime
import json
import os

class SleepinessMonitorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sleepiness & Fatigue Monitor")
        self.root.geometry("1200x800")
        self.root.configure(bg='#2c3e50')
        
        # Initialize detectors
        self.detector = EnhancedSleepinessDetector()
        self.object_detector = ObjectDetector()
        
        # Video capture
        self.cap = None
        self.is_running = False
        self.current_frame = None
        self.current_result = None
        
        # Statistics
        self.session_start = None
        self.total_blinks = 0
        self.total_yawns = 0
        self.alert_count = 0
        self.frame_count = 0
        
        # Setup GUI
        self.setup_gui()
        
        # Log file
        self.log_file = "sleepiness_log.json"
    
    def setup_gui(self):
        """Setup the GUI layout"""
        # Title
        title_frame = tk.Frame(self.root, bg='#34495e', height=80)
        title_frame.pack(fill=tk.X, padx=10, pady=10)
        
        title_label = tk.Label(
            title_frame,
            text="🎯 Sleepiness & Fatigue Detection System",
            font=('Arial', 24, 'bold'),
            bg='#34495e',
            fg='white'
        )
        title_label.pack(pady=20)
        
        # Main content area
        content_frame = tk.Frame(self.root, bg='#2c3e50')
        content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Left panel - Video feed
        left_panel = tk.Frame(content_frame, bg='#34495e', width=700)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        video_label = tk.Label(left_panel, text="Video Feed", font=('Arial', 14, 'bold'), bg='#34495e', fg='white')
        video_label.pack(pady=10)
        
        self.video_canvas = tk.Label(left_panel, bg='black')
        self.video_canvas.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)
        
        # Control buttons
        button_frame = tk.Frame(left_panel, bg='#34495e')
        button_frame.pack(pady=10)
        
        self.start_button = tk.Button(
            button_frame,
            text="▶ Start Monitoring",
            command=self.start_monitoring,
            font=('Arial', 12, 'bold'),
            bg='#27ae60',
            fg='white',
            width=15,
            height=2
        )
        self.start_button.pack(side=tk.LEFT, padx=5)
        
        self.stop_button = tk.Button(
            button_frame,
            text="⏸ Stop Monitoring",
            command=self.stop_monitoring,
            font=('Arial', 12, 'bold'),
            bg='#e74c3c',
            fg='white',
            width=15,
            height=2,
            state=tk.DISABLED
        )
        self.stop_button.pack(side=tk.LEFT, padx=5)
        
        # Right panel - Status and metrics
        right_panel = tk.Frame(content_frame, bg='#34495e', width=450)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, padx=5)
        
        # Status display
        status_label = tk.Label(right_panel, text="Current Status", font=('Arial', 14, 'bold'), bg='#34495e', fg='white')
        status_label.pack(pady=10)
        
        self.status_frame = tk.Frame(right_panel, bg='#2c3e50', relief=tk.RAISED, borderwidth=2)
        self.status_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.status_text = tk.Label(
            self.status_frame,
            text="READY",
            font=('Arial', 20, 'bold'),
            bg='#2c3e50',
            fg='#3498db',
            height=2
        )
        self.status_text.pack(pady=10)
        
        self.score_label = tk.Label(
            self.status_frame,
            text="Alertness Score: --",
            font=('Arial', 14),
            bg='#2c3e50',
            fg='white'
        )
        self.score_label.pack(pady=5)
        
        # Metrics display
        metrics_label = tk.Label(right_panel, text="Real-time Metrics", font=('Arial', 14, 'bold'), bg='#34495e', fg='white')
        metrics_label.pack(pady=10)
        
        self.metrics_frame = tk.Frame(right_panel, bg='#2c3e50')
        self.metrics_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.create_metric_row("Eye Aspect Ratio:", "ear_value")
        self.create_metric_row("Blink Rate (per min):", "blink_rate_value")
        self.create_metric_row("Total Blinks:", "blink_count_value")
        self.create_metric_row("Yawn Count:", "yawn_count_value")
        self.create_metric_row("Eyes Status:", "eyes_status_value")
        self.create_metric_row("Head Position:", "head_status_value")
        
        # Object Detection Section
        objects_label = tk.Label(right_panel, text="Object Detection", font=('Arial', 14, 'bold'), bg='#34495e', fg='white')
        objects_label.pack(pady=10)
        
        self.objects_frame = tk.Frame(right_panel, bg='#2c3e50')
        self.objects_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.create_metric_row("Appearance:", "appearance_value")
        self.create_metric_row("Professional Score:", "prof_score_value")
        
        # Detected objects list
        objects_list_label = tk.Label(right_panel, text="Detected Objects", font=('Arial', 12, 'bold'), bg='#34495e', fg='white')
        objects_list_label.pack(pady=5)
        
        self.objects_text = tk.Text(
            right_panel,
            height=6,
            font=('Arial', 9),
            bg='#2c3e50',
            fg='#ecf0f1',
            wrap=tk.WORD,
            relief=tk.FLAT
        )
        self.objects_text.pack(fill=tk.X, padx=10, pady=5)
        
        # Indicators display
        indicators_label = tk.Label(right_panel, text="Fatigue Indicators", font=('Arial', 14, 'bold'), bg='#34495e', fg='white')
        indicators_label.pack(pady=10)
        
        self.indicators_text = tk.Text(
            right_panel,
            height=8,
            font=('Arial', 10),
            bg='#2c3e50',
            fg='#ecf0f1',
            wrap=tk.WORD,
            relief=tk.FLAT
        )
        self.indicators_text.pack(fill=tk.X, padx=10, pady=5)
        
        # Session info
        session_label = tk.Label(right_panel, text="Session Info", font=('Arial', 12, 'bold'), bg='#34495e', fg='white')
        session_label.pack(pady=5)
        
        self.session_time_label = tk.Label(
            right_panel,
            text="Duration: 00:00:00",
            font=('Arial', 10),
            bg='#34495e',
            fg='white'
        )
        self.session_time_label.pack()

    def create_metric_row(self, label_text, value_name):
        """Create a metric row"""
        row = tk.Frame(self.metrics_frame, bg='#2c3e50')
        row.pack(fill=tk.X, pady=5)
        
        label = tk.Label(
            row,
            text=label_text,
            font=('Arial', 11),
            bg='#2c3e50',
            fg='#bdc3c7',
            anchor='w'
        )
        label.pack(side=tk.LEFT, padx=10)
        
        value = tk.Label(
            row,
            text="--",
            font=('Arial', 11, 'bold'),
            bg='#2c3e50',
            fg='white',
            anchor='e'
        )
        value.pack(side=tk.RIGHT, padx=10)
        
        setattr(self, value_name, value)
    
    def start_monitoring(self):
        """Start the monitoring"""
        try:
            self.cap = cv2.VideoCapture(0)
            if not self.cap.isOpened():
                messagebox.showerror("Error", "Cannot access camera!")
                return
            
            self.is_running = True
            self.session_start = datetime.now()
            self.total_blinks = 0
            self.total_yawns = 0
            self.alert_count = 0
            
            self.start_button.config(state=tk.DISABLED)
            self.stop_button.config(state=tk.NORMAL)
            
            # Start video thread
            self.video_thread = threading.Thread(target=self.update_frame, daemon=True)
            self.video_thread.start()
            
            # Start update thread
            self.update_thread = threading.Thread(target=self.update_display, daemon=True)
            self.update_thread.start()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to start monitoring: {str(e)}")
    
    def stop_monitoring(self):
        """Stop the monitoring"""
        self.is_running = False
        
        if self.cap:
            self.cap.release()
        
        self.start_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)
        
        # Save session log
        self.save_session_log()
    
    def update_frame(self):
        """Update video frame"""
        while self.is_running:
            ret, frame = self.cap.read()
            if not ret:
                break
            
            # Analyze frame for sleepiness
            result = self.detector.analyze_frame(frame)
            
            # Analyze frame for objects (every 30 frames to save CPU)
            if self.frame_count % 30 == 0:
                object_result = self.object_detector.detect_objects(frame)
                if hasattr(self, 'current_result') and self.current_result:
                    self.current_result['objects'] = object_result
            
            if result:
                self.current_result = result
                
                # Draw on frame
                frame = self.draw_overlay(frame, result)
            
            self.frame_count += 1
            
            self.current_frame = frame
    
    def draw_overlay(self, frame, result):
        """Draw overlay on frame"""
        x, y, w, h = result['face']
        
        # Draw face rectangle
        color = result['state_info']['color']
        cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
        
        # Draw status
        status_text = result['state_info']['message']
        cv2.putText(frame, status_text, (x, y-10),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
        
        # Draw EAR
        ear_text = f"EAR: {result['ear']:.3f}"
        cv2.putText(frame, ear_text, (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        # Draw score
        score_text = f"Score: {result['score']}"
        cv2.putText(frame, score_text, (10, 60),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        return frame
    
    def update_display(self):
        """Update GUI display"""
        while self.is_running:
            if self.current_frame is not None:
                # Convert frame to PhotoImage
                frame_rgb = cv2.cvtColor(self.current_frame, cv2.COLOR_BGR2RGB)
                frame_resized = cv2.resize(frame_rgb, (640, 480))
                img = Image.fromarray(frame_resized)
                imgtk = ImageTk.PhotoImage(image=img)
                
                self.video_canvas.imgtk = imgtk
                self.video_canvas.configure(image=imgtk)
            
            if self.current_result:
                self.update_metrics(self.current_result)
            
            # Update session time
            if self.session_start:
                duration = datetime.now() - self.session_start
                hours = duration.seconds // 3600
                minutes = (duration.seconds % 3600) // 60
                seconds = duration.seconds % 60
                self.session_time_label.config(text=f"Duration: {hours:02d}:{minutes:02d}:{seconds:02d}")
            
            self.root.update()
    
    def update_metrics(self, result):
        """Update metrics display"""
        # Update status
        state_info = result['state_info']
        self.status_text.config(
            text=state_info['message'],
            fg=self.rgb_to_hex(state_info['color'])
        )
        
        # Update score
        self.score_label.config(text=f"Alertness Score: {result['score']}/100")
        
        # Update metrics
        self.ear_value.config(text=f"{result['ear']:.3f}")
        self.blink_rate_value.config(text=f"{result['blink_rate']:.1f}")
        self.blink_count_value.config(text=str(result['blink_count']))
        self.yawn_count_value.config(text=str(self.detector.yawn_counter))
        
        eyes_status = "Open" if result['eyes_detected'] else "Closed"
        self.eyes_status_value.config(text=eyes_status)
        
        head_status = "Tilted" if result['is_tilted'] else "Normal"
        self.head_status_value.config(text=head_status)
        
        # Update object detection results
        if 'objects' in result:
            obj_data = result['objects']
            self.appearance_value.config(text=obj_data.get('appearance_level', 'Unknown'))
            self.prof_score_value.config(text=f"{obj_data.get('professional_score', 50)}/100")
            
            # Update objects list
            self.objects_text.delete(1.0, tk.END)
            
            # Show detected objects
            if obj_data.get('objects'):
                self.objects_text.insert(tk.END, "Detected:\n")
                for obj in obj_data['objects'][:5]:  # Show top 5
                    obj_name = obj.get('object', 'Unknown')
                    confidence = obj.get('confidence', 0)
                    self.objects_text.insert(tk.END, f"  • {obj_name} ({confidence*100:.0f}%)\n")
            
            # Show appearance notes
            if obj_data.get('appearance_notes'):
                self.objects_text.insert(tk.END, "\nNotes:\n")
                for note in obj_data['appearance_notes'][:3]:
                    self.objects_text.insert(tk.END, f"  • {note}\n")
            
            # Show work items
            if obj_data.get('work_items'):
                self.objects_text.insert(tk.END, f"\nWork items: {', '.join(obj_data['work_items'])}\n")
            
            # Show distractions
            if obj_data.get('distraction_items'):
                self.objects_text.insert(tk.END, f"\n⚠ Distractions: {', '.join(obj_data['distraction_items'])}\n")
        
        # Update indicators
        self.indicators_text.delete(1.0, tk.END)
        if result['indicators']:
            for indicator in result['indicators']:
                self.indicators_text.insert(tk.END, f"⚠ {indicator}\n")
        else:
            self.indicators_text.insert(tk.END, "✓ No fatigue indicators detected\n")
        
        # Alert if drowsy
        if result['state'] in ['drowsy', 'microsleep']:
            self.alert_count += 1
            if self.alert_count % 10 == 0:  # Alert every 10 frames
                self.show_alert(state_info['message'])
    
    def rgb_to_hex(self, rgb):
        """Convert BGR to hex color"""
        return f'#{rgb[2]:02x}{rgb[1]:02x}{rgb[0]:02x}'
    
    def show_alert(self, message):
        """Show alert popup"""
        alert_window = tk.Toplevel(self.root)
        alert_window.title("⚠ ALERT")
        alert_window.geometry("400x200")
        alert_window.configure(bg='#e74c3c')
        
        label = tk.Label(
            alert_window,
            text=message,
            font=('Arial', 16, 'bold'),
            bg='#e74c3c',
            fg='white',
            wraplength=350
        )
        label.pack(pady=40)
        
        button = tk.Button(
            alert_window,
            text="OK",
            command=alert_window.destroy,
            font=('Arial', 12),
            bg='white',
            fg='#e74c3c',
            width=10
        )
        button.pack(pady=10)
        
        # Auto close after 3 seconds
        alert_window.after(3000, alert_window.destroy)
    
    def save_session_log(self):
        """Save session log"""
        if not self.session_start:
            return
        
        duration = datetime.now() - self.session_start
        
        log_entry = {
            'timestamp': self.session_start.isoformat(),
            'duration_seconds': duration.seconds,
            'total_blinks': self.detector.blink_counter,
            'total_yawns': self.detector.yawn_counter,
            'alerts': self.alert_count
        }
        
        logs = []
        if os.path.exists(self.log_file):
            with open(self.log_file, 'r') as f:
                try:
                    logs = json.load(f)
                except:
                    logs = []
        
        logs.append(log_entry)
        
        with open(self.log_file, 'w') as f:
            json.dump(logs, f, indent=2)
    
    def on_closing(self):
        """Handle window closing"""
        if self.is_running:
            self.stop_monitoring()
        self.root.destroy()

def main():
    root = tk.Tk()
    app = SleepinessMonitorApp(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()

if __name__ == "__main__":
    main()
