import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import cv2
from PIL import Image, ImageTk
import threading
from enhanced_detector import EnhancedSleepinessDetector
from object_detector import ObjectDetector
from datetime import datetime
import json
import os
import csv

class AttendanceSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Worker Attendance & Fatigue Monitoring System")
        self.root.geometry("1400x900")
        self.root.configure(bg='#1a1a2e')
        
        # Initialize detectors
        self.detector = EnhancedSleepinessDetector()
        self.object_detector = ObjectDetector()
        
        # Video capture
        self.cap = None
        self.is_running = False
        self.current_frame = None
        self.current_result = None
        
        # Worker data
        self.worker_id = None
        self.worker_name = None
        self.check_in_time = None
        self.is_checked_in = False
        
        # Statistics
        self.session_start = None
        self.frame_count = 0
        self.total_alerts = 0
        
        # Directories
        self.photos_dir = "attendance_photos"
        self.data_dir = "attendance_data"
        os.makedirs(self.photos_dir, exist_ok=True)
        os.makedirs(self.data_dir, exist_ok=True)
        
        # Setup GUI
        self.setup_gui()
        
        # Load worker database
        self.workers_db = self.load_workers_database()
    
    def setup_gui(self):
        """Setup the GUI layout"""
        # Header
        header_frame = tk.Frame(self.root, bg='#16213e', height=100)
        header_frame.pack(fill=tk.X, padx=10, pady=10)
        
        title_label = tk.Label(
            header_frame,
            text="⚙️ WORKER ATTENDANCE & FATIGUE MONITORING SYSTEM",
            font=('Arial', 22, 'bold'),
            bg='#16213e',
            fg='#00d4ff'
        )
        title_label.pack(pady=25)
        
        # Main content
        content_frame = tk.Frame(self.root, bg='#1a1a2e')
        content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Left panel - Video and controls
        left_panel = tk.Frame(content_frame, bg='#16213e', width=800)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        # Video feed
        video_label = tk.Label(left_panel, text="Live Camera Feed", font=('Arial', 14, 'bold'), bg='#16213e', fg='white')
        video_label.pack(pady=10)
        
        self.video_canvas = tk.Label(left_panel, bg='black')
        self.video_canvas.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)
        
        # Control buttons
        button_frame = tk.Frame(left_panel, bg='#16213e')
        button_frame.pack(pady=15)
        
        self.checkin_button = tk.Button(
            button_frame,
            text="✓ CHECK IN",
            command=self.check_in_worker,
            font=('Arial', 13, 'bold'),
            bg='#27ae60',
            fg='white',
            width=15,
            height=2
        )
        self.checkin_button.pack(side=tk.LEFT, padx=5)
        
        self.checkout_button = tk.Button(
            button_frame,
            text="✗ CHECK OUT",
            command=self.check_out_worker,
            font=('Arial', 13, 'bold'),
            bg='#e74c3c',
            fg='white',
            width=15,
            height=2,
            state=tk.DISABLED
        )
        self.checkout_button.pack(side=tk.LEFT, padx=5)
        
        self.capture_button = tk.Button(
            button_frame,
            text="📷 CAPTURE",
            command=self.manual_capture,
            font=('Arial', 13, 'bold'),
            bg='#3498db',
            fg='white',
            width=15,
            height=2
        )
        self.capture_button.pack(side=tk.LEFT, padx=5)
        
        # Right panel - Worker info and metrics
        right_panel = tk.Frame(content_frame, bg='#16213e', width=550)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, padx=5)
        
        # Worker Information
        worker_label = tk.Label(right_panel, text="Worker Information", font=('Arial', 14, 'bold'), bg='#16213e', fg='white')
        worker_label.pack(pady=10)
        
        self.worker_info_frame = tk.Frame(right_panel, bg='#0f3460', relief=tk.RAISED, borderwidth=2)
        self.worker_info_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.worker_id_label = tk.Label(
            self.worker_info_frame,
            text="Worker ID: Not Checked In",
            font=('Arial', 12, 'bold'),
            bg='#0f3460',
            fg='#00d4ff'
        )
        self.worker_id_label.pack(pady=5)
        
        self.worker_name_label = tk.Label(
            self.worker_info_frame,
            text="Name: ---",
            font=('Arial', 11),
            bg='#0f3460',
            fg='white'
        )
        self.worker_name_label.pack(pady=3)
        
        self.checkin_time_label = tk.Label(
            self.worker_info_frame,
            text="Check-in: ---",
            font=('Arial', 11),
            bg='#0f3460',
            fg='white'
        )
        self.checkin_time_label.pack(pady=3)
        
        self.duration_label = tk.Label(
            self.worker_info_frame,
            text="Duration: 00:00:00",
            font=('Arial', 11),
            bg='#0f3460',
            fg='white'
        )
        self.duration_label.pack(pady=3)
        
        # Status display
        status_label = tk.Label(right_panel, text="Current Status", font=('Arial', 14, 'bold'), bg='#16213e', fg='white')
        status_label.pack(pady=10)
        
        self.status_frame = tk.Frame(right_panel, bg='#0f3460', relief=tk.RAISED, borderwidth=2)
        self.status_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.status_text = tk.Label(
            self.status_frame,
            text="READY",
            font=('Arial', 18, 'bold'),
            bg='#0f3460',
            fg='#3498db',
            height=2
        )
        self.status_text.pack(pady=10)
        
        self.score_label = tk.Label(
            self.status_frame,
            text="Alertness: --",
            font=('Arial', 12),
            bg='#0f3460',
            fg='white'
        )
        self.score_label.pack(pady=5)
        
        # Metrics
        metrics_label = tk.Label(right_panel, text="Real-time Metrics", font=('Arial', 14, 'bold'), bg='#16213e', fg='white')
        metrics_label.pack(pady=10)
        
        self.metrics_frame = tk.Frame(right_panel, bg='#0f3460')
        self.metrics_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.create_metric_row("Eye Openness:", "ear_value")
        self.create_metric_row("Blink Rate:", "blink_rate_value")
        self.create_metric_row("Yawn Count:", "yawn_count_value")
        self.create_metric_row("Head Position:", "head_status_value")
        self.create_metric_row("Appearance:", "appearance_value")
        self.create_metric_row("Professional Score:", "prof_score_value")
        self.create_metric_row("Total Alerts:", "alerts_value")
        
        # Fatigue indicators
        indicators_label = tk.Label(right_panel, text="Fatigue Indicators", font=('Arial', 12, 'bold'), bg='#16213e', fg='white')
        indicators_label.pack(pady=5)
        
        self.indicators_text = tk.Text(
            right_panel,
            height=8,
            font=('Arial', 9),
            bg='#0f3460',
            fg='#ecf0f1',
            wrap=tk.WORD,
            relief=tk.FLAT
        )
        self.indicators_text.pack(fill=tk.X, padx=10, pady=5)

    def create_metric_row(self, label_text, value_name):
        """Create a metric row"""
        row = tk.Frame(self.metrics_frame, bg='#0f3460')
        row.pack(fill=tk.X, pady=5)
        
        label = tk.Label(
            row,
            text=label_text,
            font=('Arial', 10),
            bg='#0f3460',
            fg='#bdc3c7',
            anchor='w'
        )
        label.pack(side=tk.LEFT, padx=10)
        
        value = tk.Label(
            row,
            text="--",
            font=('Arial', 10, 'bold'),
            bg='#0f3460',
            fg='white',
            anchor='e'
        )
        value.pack(side=tk.RIGHT, padx=10)
        
        setattr(self, value_name, value)
    
    def load_workers_database(self):
        """Load workers database"""
        db_file = os.path.join(self.data_dir, "workers_database.json")
        if os.path.exists(db_file):
            with open(db_file, 'r') as f:
                return json.load(f)
        return {}
    
    def save_workers_database(self):
        """Save workers database"""
        db_file = os.path.join(self.data_dir, "workers_database.json")
        with open(db_file, 'w') as f:
            json.dump(self.workers_db, f, indent=2)
    
    def check_in_worker(self):
        """Check in worker"""
        # Get worker ID
        worker_id = simpledialog.askstring("Check In", "Enter Worker/Miner ID:")
        if not worker_id:
            return
        
        # Get worker name
        if worker_id in self.workers_db:
            worker_name = self.workers_db[worker_id]['name']
            use_existing = messagebox.askyesno(
                "Existing Worker",
                f"Found: {worker_name}\nUse this name?"
            )
            if not use_existing:
                worker_name = simpledialog.askstring("Worker Name", "Enter Worker Name:")
                if not worker_name:
                    return
        else:
            worker_name = simpledialog.askstring("Worker Name", "Enter Worker Name:")
            if not worker_name:
                return
        
        # Store worker info
        self.worker_id = worker_id
        self.worker_name = worker_name
        self.check_in_time = datetime.now()
        self.is_checked_in = True
        
        # Update database
        if worker_id not in self.workers_db:
            self.workers_db[worker_id] = {
                'name': worker_name,
                'total_checkins': 0
            }
        self.workers_db[worker_id]['total_checkins'] += 1
        self.workers_db[worker_id]['last_checkin'] = self.check_in_time.isoformat()
        self.save_workers_database()
        
        # Update UI
        self.worker_id_label.config(text=f"Worker ID: {worker_id}")
        self.worker_name_label.config(text=f"Name: {worker_name}")
        self.checkin_time_label.config(text=f"Check-in: {self.check_in_time.strftime('%H:%M:%S')}")
        
        self.checkin_button.config(state=tk.DISABLED)
        self.checkout_button.config(state=tk.NORMAL)
        
        # Start monitoring
        self.start_monitoring()
        
        # Capture check-in photo
        self.capture_photo("checkin")
        
        messagebox.showinfo("Success", f"Worker {worker_name} checked in successfully!")
    
    def check_out_worker(self):
        """Check out worker"""
        if not self.is_checked_in:
            return
        
        # Capture check-out photo
        self.capture_photo("checkout")
        
        # Calculate duration
        checkout_time = datetime.now()
        duration = checkout_time - self.check_in_time
        hours = duration.seconds // 3600
        minutes = (duration.seconds % 3600) // 60
        
        # Save attendance record
        self.save_attendance_record(checkout_time, duration)
        
        # Stop monitoring
        self.stop_monitoring()
        
        # Show summary
        summary = f"""
Worker: {self.worker_name}
ID: {self.worker_id}
Check-in: {self.check_in_time.strftime('%H:%M:%S')}
Check-out: {checkout_time.strftime('%H:%M:%S')}
Duration: {hours}h {minutes}m
Total Alerts: {self.total_alerts}
        """
        
        messagebox.showinfo("Check Out Complete", summary)
        
        # Reset
        self.worker_id = None
        self.worker_name = None
        self.check_in_time = None
        self.is_checked_in = False
        self.total_alerts = 0
        
        self.worker_id_label.config(text="Worker ID: Not Checked In")
        self.worker_name_label.config(text="Name: ---")
        self.checkin_time_label.config(text="Check-in: ---")
        self.duration_label.config(text="Duration: 00:00:00")
        
        self.checkin_button.config(state=tk.NORMAL)
        self.checkout_button.config(state=tk.DISABLED)
    
    def capture_photo(self, photo_type="manual"):
        """Capture and save photo"""
        if self.current_frame is None:
            messagebox.showerror("Error", "No camera feed available!")
            return
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        if self.worker_id:
            filename = f"{self.worker_id}_{self.worker_name}_{photo_type}_{timestamp}.jpg"
        else:
            filename = f"unknown_{photo_type}_{timestamp}.jpg"
        
        filepath = os.path.join(self.photos_dir, filename)
        
        # Save photo
        cv2.imwrite(filepath, self.current_frame)
        
        print(f"Photo saved: {filepath}")
        
        if photo_type == "manual":
            messagebox.showinfo("Success", f"Photo captured!\n{filename}")
    
    def manual_capture(self):
        """Manual photo capture"""
        self.capture_photo("manual")
    
    def save_attendance_record(self, checkout_time, duration):
        """Save attendance record to CSV"""
        csv_file = os.path.join(self.data_dir, "attendance_records.csv")
        
        # Check if file exists
        file_exists = os.path.exists(csv_file)
        
        with open(csv_file, 'a', newline='') as f:
            writer = csv.writer(f)
            
            # Write header if new file
            if not file_exists:
                writer.writerow([
                    'Date', 'Worker ID', 'Worker Name', 'Check-in Time',
                    'Check-out Time', 'Duration (hours)', 'Total Alerts',
                    'Status'
                ])
            
            # Write record
            date = self.check_in_time.strftime('%Y-%m-%d')
            checkin = self.check_in_time.strftime('%H:%M:%S')
            checkout = checkout_time.strftime('%H:%M:%S')
            duration_hours = duration.seconds / 3600
            
            status = "Normal" if self.total_alerts < 5 else "High Fatigue"
            
            writer.writerow([
                date, self.worker_id, self.worker_name, checkin,
                checkout, f"{duration_hours:.2f}", self.total_alerts, status
            ])
    
    def start_monitoring(self):
        """Start monitoring"""
        try:
            self.cap = cv2.VideoCapture(0)
            if not self.cap.isOpened():
                messagebox.showerror("Error", "Cannot access camera!")
                return
            
            self.is_running = True
            self.session_start = datetime.now()
            self.frame_count = 0
            
            # Start video thread
            self.video_thread = threading.Thread(target=self.update_frame, daemon=True)
            self.video_thread.start()
            
            # Start display thread
            self.update_thread = threading.Thread(target=self.update_display, daemon=True)
            self.update_thread.start()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to start monitoring: {str(e)}")
    
    def stop_monitoring(self):
        """Stop monitoring"""
        self.is_running = False
        
        if self.cap:
            self.cap.release()
    
    def update_frame(self):
        """Update video frame"""
        while self.is_running:
            ret, frame = self.cap.read()
            if not ret:
                break
            
            # Analyze frame for sleepiness
            result = self.detector.analyze_frame(frame)
            
            # Analyze frame for objects (every 30 frames)
            if self.frame_count % 30 == 0:
                object_result = self.object_detector.detect_objects(frame)
                if result:
                    result['objects'] = object_result
            
            if result:
                self.current_result = result
                
                # Draw overlay
                frame = self.draw_overlay(frame, result)
                
                # Auto-capture if critical state
                if result['state'] in ['drowsy', 'microsleep']:
                    if self.frame_count % 300 == 0:  # Every 10 seconds
                        self.capture_photo("alert")
            
            self.current_frame = frame
            self.frame_count += 1
    
    def draw_overlay(self, frame, result):
        """Draw overlay on frame"""
        x, y, w, h = result['face']
        
        # Draw face rectangle
        color = result['state_info']['color']
        cv2.rectangle(frame, (x, y), (x+w, y+h), color, 3)
        
        # Draw status
        status_text = result['state_info']['message']
        cv2.putText(frame, status_text, (x, y-10),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
        
        # Draw worker info if checked in
        if self.worker_id:
            cv2.putText(frame, f"ID: {self.worker_id}", (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            cv2.putText(frame, f"Name: {self.worker_name}", (10, 60),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Draw timestamp
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cv2.putText(frame, timestamp, (10, frame.shape[0]-20),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        return frame
    
    def update_display(self):
        """Update GUI display"""
        while self.is_running:
            if self.current_frame is not None:
                # Convert frame to PhotoImage
                frame_rgb = cv2.cvtColor(self.current_frame, cv2.COLOR_BGR2RGB)
                frame_resized = cv2.resize(frame_rgb, (750, 560))
                img = Image.fromarray(frame_resized)
                imgtk = ImageTk.PhotoImage(image=img)
                
                self.video_canvas.imgtk = imgtk
                self.video_canvas.configure(image=imgtk)
            
            if self.current_result:
                self.update_metrics(self.current_result)
            
            # Update duration
            if self.check_in_time:
                duration = datetime.now() - self.check_in_time
                hours = duration.seconds // 3600
                minutes = (duration.seconds % 3600) // 60
                seconds = duration.seconds % 60
                self.duration_label.config(text=f"Duration: {hours:02d}:{minutes:02d}:{seconds:02d}")
            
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
        self.score_label.config(text=f"Alertness: {result['score']}/100")
        
        # Update metrics
        self.ear_value.config(text=f"{result['ear']:.3f}")
        self.blink_rate_value.config(text=f"{result['blink_rate']:.1f}/min")
        self.yawn_count_value.config(text=str(self.detector.yawn_counter))
        
        head_status = "Tilted" if result['is_tilted'] else "Normal"
        self.head_status_value.config(text=head_status)
        
        # Update object detection
        if 'objects' in result:
            obj_data = result['objects']
            self.appearance_value.config(text=obj_data.get('appearance_level', 'Unknown'))
            self.prof_score_value.config(text=f"{obj_data.get('professional_score', 50)}/100")
        
        # Update alerts
        self.alerts_value.config(text=str(self.total_alerts))
        
        # Update indicators
        self.indicators_text.delete(1.0, tk.END)
        if result['indicators']:
            for indicator in result['indicators']:
                self.indicators_text.insert(tk.END, f"⚠ {indicator}\n")
        else:
            self.indicators_text.insert(tk.END, "✓ No fatigue indicators\n")
        
        # Alert if drowsy
        if result['state'] in ['drowsy', 'microsleep']:
            self.total_alerts += 1
            if self.total_alerts % 10 == 0:
                self.show_alert(state_info['message'])
    
    def rgb_to_hex(self, rgb):
        """Convert BGR to hex color"""
        return f'#{rgb[2]:02x}{rgb[1]:02x}{rgb[0]:02x}'
    
    def show_alert(self, message):
        """Show alert popup"""
        alert_window = tk.Toplevel(self.root)
        alert_window.title("⚠ FATIGUE ALERT")
        alert_window.geometry("450x250")
        alert_window.configure(bg='#e74c3c')
        
        label = tk.Label(
            alert_window,
            text=f"WORKER: {self.worker_name}\nID: {self.worker_id}\n\n{message}",
            font=('Arial', 14, 'bold'),
            bg='#e74c3c',
            fg='white',
            wraplength=400
        )
        label.pack(pady=40)
        
        button = tk.Button(
            alert_window,
            text="ACKNOWLEDGED",
            command=alert_window.destroy,
            font=('Arial', 12, 'bold'),
            bg='white',
            fg='#e74c3c',
            width=15
        )
        button.pack(pady=10)
        
        # Auto close after 5 seconds
        alert_window.after(5000, alert_window.destroy)
    
    def on_closing(self):
        """Handle window closing"""
        if self.is_running:
            self.stop_monitoring()
        self.root.destroy()

def main():
    root = tk.Tk()
    app = AttendanceSystem(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()

if __name__ == "__main__":
    main()
