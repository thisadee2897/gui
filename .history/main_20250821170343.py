import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import json
import os
import threading
import time
import subprocess
import sys
import platform
from datetime import datetime

# Global flags for library availability
PYNPUT_AVAILABLE = False
PYAUTOGUI_AVAILABLE = False

def check_macos_trust_status():
    """Check if process is trusted for input monitoring - Improved detection"""
    if platform.system() != "Darwin":
        return True
    
    try:
        # Method 1: Check if we can access System Events 
        import subprocess
        result = subprocess.run([
            'osascript', '-e', 
            'tell application "System Events" to get application processes'
        ], capture_output=True, text=True, timeout=3)
        
        if result.returncode == 0:
            print("✅ macOS: Basic accessibility access confirmed")
            
            # Method 2: Try a more specific accessibility test
            try:
                test_result = subprocess.run([
                    'osascript', '-e',
                    'tell application "System Events" to get name of first application process whose frontmost is true'
                ], capture_output=True, text=True, timeout=3)
                
                if test_result.returncode == 0:
                    print("✅ macOS: Advanced accessibility test passed - Recording should work")
                    return True
                else:
                    print("🔍 macOS: Advanced accessibility test failed")
                    return False
            except:
                print("🔍 macOS: Could not perform advanced accessibility test")
                return True  # If basic test passed, assume it's OK
        else:
            print("🔍 macOS: Basic accessibility check failed")
            return False
            
    except Exception as e:
        print(f"🔍 macOS trust check error: {e}")
        # If we can't test, assume it might work (less conservative approach)
        return True

def check_macos_permissions():
    """Check if the app has required macOS permissions with multiple methods"""
    if platform.system() != "Darwin":
        return True
    
    try:
        # Method 1: Try AppleScript access
        result = subprocess.run([
            'osascript', '-e', 
            'tell application "System Events" to get application processes'
        ], capture_output=True, text=True, timeout=5)
        
        if result.returncode == 0:
            return True
            
        # Method 2: Check if we can access accessibility APIs directly
        try:
            import Quartz
            # Try to get the frontmost application
            info = Quartz.CGWindowListCopyWindowInfo(
                Quartz.kCGWindowListOptionOnScreenOnly,
                Quartz.kCGNullWindowID
            )
            return len(info) > 0
        except:
            pass
            
        # Method 3: Check using subprocess with system_profiler
        try:
            result = subprocess.run([
                'system_profiler', 'SPApplicationsDataType'
            ], capture_output=True, text=True, timeout=10)
            return result.returncode == 0
        except:
            pass
            
        return False
        
    except Exception as e:
        print(f"Permission check error: {e}")
        return False

def safe_import_pynput():
    """Safely import pynput with comprehensive error handling - macOS safety first"""
    global PYNPUT_AVAILABLE
    
    # For macOS, check everything BEFORE attempting import
    if platform.system() == "Darwin":
        print("macOS detected - performing safety checks before pynput import...")
        
        # Step 1: Check basic permissions
        if not check_macos_permissions():
            print("❌ macOS accessibility permissions not granted. Recording features disabled.")
            PYNPUT_AVAILABLE = False
            return False
        
        # Step 2: Check trust status - CRITICAL for preventing crashes
        trust_status = check_macos_trust_status()
        print(f"🔍 Trust status check result: {trust_status}")
        
        if not trust_status:
            print("❌ Process not trusted for input monitoring. Recording features COMPLETELY DISABLED.")
            print("   This prevents system crashes. The app will continue running safely.")
            print("   To enable recording: Add app to System Preferences → Security & Privacy → Accessibility")
            PYNPUT_AVAILABLE = False
            return False
        
        print("✅ macOS permissions and trust verified. Attempting pynput import...")
    
    # Only import pynput if all checks pass (or on non-macOS)
    try:
        import pynput
        from pynput import mouse, keyboard
        
        print("✅ pynput imported successfully")
        PYNPUT_AVAILABLE = True
        return True
        
    except ImportError as e:
        print(f"❌ pynput not available: {e}")
        PYNPUT_AVAILABLE = False
        return False
    except Exception as e:
        print(f"❌ Error importing pynput: {e}")
        print("   Recording features disabled to prevent crashes.")
        PYNPUT_AVAILABLE = False
        return False

def safe_import_pyautogui():
    """Safely import pyautogui with enhanced error handling for PyInstaller"""
    global PYAUTOGUI_AVAILABLE, pyautogui
    
    try:
        import pyautogui as pg
        # Configure pyautogui for macOS
        pg.FAILSAFE = True
        pg.PAUSE = 0.1
        PYAUTOGUI_AVAILABLE = True
        
        # Store in globals for later use
        globals()['pyautogui'] = pg
        print("✅ pyautogui imported successfully")
        return True
    except (ImportError, AssertionError) as e:
        print(f"⚠️ pyautogui not available: {e}")
        print("   Automation features will be limited, but the app will continue running.")
        PYAUTOGUI_AVAILABLE = False
        globals()['pyautogui'] = None
        return False
    except Exception as e:
        print(f"⚠️ Unexpected error importing pyautogui: {e}")
        print("   Automation features disabled to ensure app stability.")
        PYAUTOGUI_AVAILABLE = False
        globals()['pyautogui'] = None
        return False

# Perform safe imports
print("🔄 Starting safe library imports...")
safe_import_pynput()
safe_import_pyautogui()

print(f"📊 Import results: pynput={PYNPUT_AVAILABLE}, pyautogui={PYAUTOGUI_AVAILABLE}")

# NO additional imports or tests after this point to prevent crashes

class OHOAutoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("OHO Auto - RPA Automation Tool")
        self.root.geometry("1000x700")
        self.root.configure(bg="#f0f0f0")
        
        # Enhanced capability checking with strictest macOS requirements
        self.automation_ready = PYAUTOGUI_AVAILABLE
        
        # For macOS, be extremely strict about recording availability
        if platform.system() == "Darwin":
            # Triple-check: permissions, pynput availability, and trust status
            has_permission = check_macos_permissions()
            is_trusted = check_macos_trust_status() if PYNPUT_AVAILABLE else False
            
            self.recording_available = PYNPUT_AVAILABLE and has_permission and is_trusted
            
            if PYNPUT_AVAILABLE and has_permission and not is_trusted:
                print("Recording disabled: Process not trusted for input monitoring")
                print("However, you can try to enable it manually if permissions are correctly set")
        else:
            # Non-macOS systems
            self.recording_available = PYNPUT_AVAILABLE
        
        # Current task data
        self.current_task = {
            "name": "",
            "steps": [],
            "created": "",
            "modified": ""
        }
        
        # Recording state
        self.is_recording = False
        self.recorded_actions = []
        self.mouse_listener = None
        self.keyboard_listener = None
        self.recording_thread = None
        
        # Working directory and auto-save setup
        self.work_dir = os.path.expanduser("~/Documents/OHO_Auto_Tasks")
        if not os.path.exists(self.work_dir):
            os.makedirs(self.work_dir)
        
        # Auto-save file for current session
        self.auto_save_file = os.path.join(self.work_dir, "current_session.json")
        self.settings_file = os.path.join(self.work_dir, "app_settings.json")
            
        self.setup_ui()
        
        # Load previous session data AFTER UI is created
        self.load_session_data()
        
        # Check permissions on macOS
        self.check_permissions()
        
        # Setup auto-save timer (save every 30 seconds)
        self.setup_auto_save()
        
    def load_session_data(self):
        """Load previous session data including current task and settings"""
        try:
            # Load current task if exists
            if os.path.exists(self.auto_save_file):
                with open(self.auto_save_file, 'r', encoding='utf-8') as f:
                    session_data = json.load(f)
                    
                    # Restore current task
                    if 'current_task' in session_data:
                        self.current_task = session_data['current_task']
                        # Use print instead of log_message to prevent recursion during startup
                        print(f"🔄 Restored previous session: '{self.current_task.get('name', 'Untitled Task')}'")
                        
                    # Restore any other session data
                    if 'recorded_actions' in session_data:
                        self.recorded_actions = session_data['recorded_actions']
                        
            # Load app settings
            if os.path.exists(self.settings_file):
                with open(self.settings_file, 'r', encoding='utf-8') as f:
                    settings = json.load(f)
                    # Apply settings (window size, position, etc.)
                    self.apply_settings(settings)
                    
        except Exception as e:
            # Use print instead of log_message to prevent recursion during startup
            print(f"⚠️ Could not load previous session: {e}")
            # Initialize with default values if loading fails
            self.current_task = {
                "name": "",
                "steps": [],
                "created": "",
                "modified": ""
            }
            self.recorded_actions = []
    
    def apply_settings(self, settings):
        """Apply loaded settings to the app"""
        try:
            # Restore window geometry
            if 'window_geometry' in settings:
                self.root.geometry(settings['window_geometry'])
                
            # Restore last working directory
            if 'last_work_dir' in settings and os.path.exists(settings['last_work_dir']):
                self.work_dir = settings['last_work_dir']
                
        except Exception as e:
            # Use print instead of log_message to prevent recursion during startup
            print(f"⚠️ Could not apply settings: {e}")
    
    def save_session_data(self):
        """Save current session data for auto-restore"""
        # Prevent recursive calls
        if hasattr(self, '_saving_session'):
            return
        
        try:
            self._saving_session = True
            
            session_data = {
                'current_task': self.current_task,
                'recorded_actions': getattr(self, 'recorded_actions', []),
                'last_saved': datetime.now().isoformat(),
                'work_dir': self.work_dir
            }
            
            # Save session data
            with open(self.auto_save_file, 'w', encoding='utf-8') as f:
                json.dump(session_data, f, indent=2, ensure_ascii=False)
                
            # Save app settings
            try:
                settings = {
                    'window_geometry': self.root.geometry(),
                    'last_work_dir': self.work_dir,
                    'last_updated': datetime.now().isoformat()
                }
                
                with open(self.settings_file, 'w', encoding='utf-8') as f:
                    json.dump(settings, f, indent=2, ensure_ascii=False)
            except:
                pass  # If geometry access fails, skip settings save
                
        except Exception as e:
            # DON'T call log_message here to prevent recursion
            print(f"⚠️ Auto-save failed: {e}")
        finally:
            # Always reset the flag
            if hasattr(self, '_saving_session'):
                delattr(self, '_saving_session')
    
    def setup_auto_save(self):
        """Setup automatic saving every 30 seconds"""
        try:
            # Flag to prevent multiple auto-save setups
            if hasattr(self, '_auto_save_active'):
                return
            self._auto_save_active = True
            
            def auto_save_task():
                try:
                    self.save_session_data()
                except Exception as e:
                    print(f"⚠️ Auto-save task failed: {e}")
                # Schedule next auto-save
                try:
                    self.root.after(30000, auto_save_task)  # 30 seconds
                except:
                    pass
            
            # Start the auto-save cycle
            self.root.after(30000, auto_save_task)  # First save after 30 seconds
            
        except Exception as e:
            # DON'T call log_message here to prevent recursion  
            print(f"⚠️ Could not setup auto-save: {e}")
        
        # Setup auto-save timer (save every 30 seconds)
        self.setup_auto_save()
        
    def setup_ui(self):
        # Main menu bar
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="New Task", command=self.new_task)
        file_menu.add_command(label="Open Task", command=self.open_task)
        file_menu.add_command(label="Save Task", command=self.save_task)
        file_menu.add_separator()
        file_menu.add_command(label="Open Work Folder", command=self.open_work_folder)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        
        # Tools menu
        tools_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Tools", menu=tools_menu)
        tools_menu.add_command(label="Mouse Control", command=self.open_mouse_control)
        tools_menu.add_command(label="Screen Capture", command=self.capture_screen)
        
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # Task name section
        task_frame = ttk.LabelFrame(main_frame, text="Task Information", padding="10")
        task_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        task_frame.columnconfigure(1, weight=1)
        
        ttk.Label(task_frame, text="Task Name:").grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        self.task_name_var = tk.StringVar()
        # Set the loaded task name if exists
        if self.current_task.get("name"):
            self.task_name_var.set(self.current_task["name"])
        self.task_name_entry = ttk.Entry(task_frame, textvariable=self.task_name_var, font=("Arial", 12))
        self.task_name_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 10))
        
        # Bind to auto-save when user types
        self.task_name_var.trace_add('write', self.on_task_name_changed)
        
        ttk.Button(task_frame, text="Set Name", command=self.set_task_name).grid(row=0, column=2)
        
        # Recording controls
        recording_frame = ttk.LabelFrame(main_frame, text="Action Recording", padding="10")
        recording_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        self.record_button = ttk.Button(recording_frame, text="Start Recording", command=self.toggle_recording)
        self.record_button.pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(recording_frame, text="Clear Actions", command=self.clear_recorded_actions).pack(side=tk.LEFT, padx=(0, 10))
        
        # Force enable button for macOS when permissions seem to be set
        if platform.system() == "Darwin" and not self.recording_available:
            self.force_enable_button = ttk.Button(recording_frame, text="Force Enable", 
                                                command=self.force_enable_recording,
                                                style="Accent.TButton")
            self.force_enable_button.pack(side=tk.LEFT, padx=(0, 10))
        
        # Enhanced recording status display
        if self.recording_available:
            self.recording_status = ttk.Label(recording_frame, text="Status: Ready", foreground="green")
        else:
            if platform.system() == "Darwin":
                self.recording_status = ttk.Label(recording_frame, text="Status: Permissions Required", foreground="orange")
            else:
                self.recording_status = ttk.Label(recording_frame, text="Status: Recording Unavailable", foreground="red")
        self.recording_status.pack(side=tk.LEFT, padx=(10, 0))
        
        # Show permission hint for macOS
        if platform.system() == "Darwin" and not self.recording_available:
            permission_hint = ttk.Label(recording_frame, text="(Try 'Force Enable' if permissions are set)", 
                                      foreground="gray", font=("Arial", 9))
            permission_hint.pack(side=tk.LEFT, padx=(5, 0))
        
        # Steps management
        steps_frame = ttk.LabelFrame(main_frame, text="Automation Steps", padding="10")
        steps_frame.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 5))
        steps_frame.columnconfigure(0, weight=1)
        steps_frame.rowconfigure(1, weight=1)
        
        # Step controls
        step_controls = ttk.Frame(steps_frame)
        step_controls.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        step_controls.columnconfigure(1, weight=1)
        
        ttk.Button(step_controls, text="Add Step", command=self.add_step).grid(row=0, column=0, padx=(0, 5))
        ttk.Button(step_controls, text="Edit Step", command=self.edit_step).grid(row=0, column=1, padx=(0, 5))
        ttk.Button(step_controls, text="Delete Step", command=self.delete_step).grid(row=0, column=2, padx=(0, 5))
        ttk.Button(step_controls, text="Run Step", command=self.run_selected_step).grid(row=0, column=3)
        
        # Steps list
        self.steps_tree = ttk.Treeview(steps_frame, columns=("Type", "Description", "Parameters"), show="tree headings")
        self.steps_tree.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure treeview columns
        self.steps_tree.heading("#0", text="Step")
        self.steps_tree.heading("Type", text="Type")
        self.steps_tree.heading("Description", text="Description")
        self.steps_tree.heading("Parameters", text="Parameters")
        
        self.steps_tree.column("#0", width=50)
        self.steps_tree.column("Type", width=100)
        self.steps_tree.column("Description", width=200)
        self.steps_tree.column("Parameters", width=150)
        
        # Scrollbar for steps list
        steps_scrollbar = ttk.Scrollbar(steps_frame, orient=tk.VERTICAL, command=self.steps_tree.yview)
        steps_scrollbar.grid(row=1, column=1, sticky=(tk.N, tk.S))
        self.steps_tree.configure(yscrollcommand=steps_scrollbar.set)
        
        # Action log
        log_frame = ttk.LabelFrame(main_frame, text="Action Log", padding="10")
        log_frame.grid(row=2, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(5, 0))
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(1, weight=1)
        
        # Log controls
        log_controls = ttk.Frame(log_frame)
        log_controls.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Button(log_controls, text="Clear Log", command=self.clear_log).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(log_controls, text="Save Log", command=self.save_log).pack(side=tk.LEFT)
        
        # Log text area
        self.log_text = scrolledtext.ScrolledText(log_frame, width=40, height=20, font=("Consolas", 9))
        self.log_text.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Execution controls
        exec_frame = ttk.LabelFrame(main_frame, text="Execution", padding="10")
        exec_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))
        
        ttk.Button(exec_frame, text="Run All Steps", command=self.run_all_steps).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(exec_frame, text="Stop Execution", command=self.stop_execution).pack(side=tk.LEFT, padx=(0, 10))
        
        self.execution_status = ttk.Label(exec_frame, text="Ready", foreground="green")
        self.execution_status.pack(side=tk.LEFT, padx=(20, 0))
        
        # Initialize with empty task
        self.log_message("OHO Auto application started")
        
    def force_enable_recording(self):
        """Force enable recording even if trust check fails - for manual override"""
        try:
            response = messagebox.askyesno("Force Enable Recording", 
                                         "This will attempt to enable recording even though automatic detection failed.\n\n"
                                         "⚠️ Warning: This may cause the app to crash if permissions are not properly set.\n\n"
                                         "Make sure you have:\n"
                                         "1. Added this app to System Preferences → Security & Privacy → Accessibility\n"
                                         "2. Restarted the app after granting permissions\n\n"
                                         "Do you want to continue?")
            
            if response:
                # Force enable recording by setting flags manually
                self.recording_available = True
                
                # Update UI
                self.recording_status.config(text="Status: Force Enabled", foreground="blue")
                
                # Hide force enable button
                if hasattr(self, 'force_enable_button'):
                    self.force_enable_button.pack_forget()
                
                self.log_message("🔄 Recording force-enabled by user - testing pynput import...")
                
                # Try to test pynput import
                if safe_import_pynput():
                    self.log_message("✅ Force enable successful! Recording should now work.")
                    self.recording_status.config(text="Status: Ready", foreground="green")
                else:
                    self.log_message("❌ Force enable failed - pynput still not working")
                    self.recording_status.config(text="Status: Force Failed", foreground="red")
                    self.recording_available = False
                    messagebox.showerror("Force Enable Failed", 
                                       "Could not enable recording. Please check:\n\n"
                                       "1. App is in Accessibility preferences\n"
                                       "2. App has been restarted after permission change\n"
                                       "3. System permissions are properly granted")
                    
        except Exception as e:
            self.log_message(f"⚠️ Error in force enable: {e}")
            messagebox.showerror("Error", f"Failed to force enable recording: {e}")
        self.log_message(f"Work directory: {self.work_dir}")
        
        # Check capabilities
        if not self.recording_available:
            self.log_message("Warning: Recording features disabled (pynput not available)")
        if not self.automation_ready:
            self.log_message("Warning: Automation features limited (pyautogui not available)")
    
    def check_permissions(self):
        """Check and request necessary permissions on macOS"""
        import platform
        if platform.system() == "Darwin":  # macOS
            try:
                # Test accessibility permissions safely
                if PYNPUT_AVAILABLE:
                    try:
                        # Import only when needed and if available
                        from pynput import mouse
                        test_listener = mouse.Listener(on_click=lambda x, y, b, p: None)
                        test_listener.start()
                        time.sleep(0.1)
                        test_listener.stop()
                        self.log_message("Accessibility permissions verified")
                    except Exception as e:
                        self.log_message(f"Permission test failed: {e}")
                        # Don't crash - just log the issue
            except Exception as e:
                self.log_message(f"Permission check failed: {e}")
                messagebox.showwarning(
                    "Permissions Required", 
                    "This app requires Accessibility permissions to monitor input events.\n\n"
                    "Please go to System Preferences > Security & Privacy > Privacy > Accessibility "
                    "and add this application to the allowed list."
                )
                
    def log_message(self, message):
        """Add message to log with timestamp"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        formatted_message = f"[{timestamp}] {message}\n"
        self.log_text.insert(tk.END, formatted_message)
        self.log_text.see(tk.END)
        
    def set_task_name(self):
        """Set the current task name and auto-save"""
        try:
            name = self.task_name_var.get().strip()
            if name:
                self.current_task["name"] = name
                self.current_task["modified"] = datetime.now().isoformat()
                if not self.current_task["created"]:
                    self.current_task["created"] = self.current_task["modified"]
                
                # Auto-save immediately when task name changes
                self.save_session_data()
                self.log_message(f"✅ Task name set to: {name} (Auto-saved)")
            else:
                messagebox.showwarning("Warning", "Please enter a task name")
        except Exception as e:
            self.log_message(f"⚠️ Error setting task name: {e}")
            messagebox.showerror("Error", f"Failed to set task name: {e}")
            
    def on_task_name_changed(self, *args):
        """Auto-save when task name is changed by typing"""
        try:
            # Debounce: save after 2 seconds of no typing
            if hasattr(self, '_name_save_timer'):
                self.root.after_cancel(self._name_save_timer)
            
            def delayed_save():
                try:
                    name = self.task_name_var.get().strip()
                    if name:
                        self.current_task["name"] = name
                        self.current_task["modified"] = datetime.now().isoformat()
                        if not self.current_task["created"]:
                            self.current_task["created"] = self.current_task["modified"]
                        self.save_session_data()
                        self.log_message(f"💾 Auto-saved task name: {name}")
                except Exception as e:
                    self.log_message(f"⚠️ Auto-save error: {e}")
            
            self._name_save_timer = self.root.after(2000, delayed_save)  # 2 seconds delay
            
        except Exception as e:
            try:
                self.log_message(f"⚠️ Name change handler error: {e}")
            except:
                pass
            
    def new_task(self):
        """Create a new task"""
        if self.current_task["steps"] and messagebox.askyesno("Confirm", "Current task will be lost. Continue?"):
            return
            
        self.current_task = {
            "name": "",
            "steps": [],
            "created": "",
            "modified": ""
        }
        self.task_name_var.set("")
        self.clear_steps_list()
        self.log_message("New task created")
        
    def save_task(self):
        """Save current task to file"""
        if not self.current_task["name"]:
            messagebox.showwarning("Warning", "Please set a task name first")
            return
            
        filename = f"{self.current_task['name']}.json"
        filepath = os.path.join(self.work_dir, filename)
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(self.current_task, f, indent=2, ensure_ascii=False)
            self.log_message(f"Task saved to: {filepath}")
            messagebox.showinfo("Success", f"Task saved successfully to {filename}")
        except Exception as e:
            self.log_message(f"Error saving task: {e}")
            messagebox.showerror("Error", f"Failed to save task: {e}")
            
    def open_task(self):
        """Open existing task from file"""
        filepath = filedialog.askopenfilename(
            initialdir=self.work_dir,
            title="Open Task",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if filepath:
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    self.current_task = json.load(f)
                    
                self.task_name_var.set(self.current_task.get("name", ""))
                self.refresh_steps_list()
                self.log_message(f"Task loaded from: {filepath}")
                messagebox.showinfo("Success", "Task loaded successfully")
            except Exception as e:
                self.log_message(f"Error loading task: {e}")
                messagebox.showerror("Error", f"Failed to load task: {e}")
                
    def open_work_folder(self):
        """Open the work folder in file manager"""
        try:
            if os.name == 'nt':  # Windows
                os.startfile(self.work_dir)
            elif os.name == 'posix':  # macOS and Linux
                os.system(f'open "{self.work_dir}"')
            self.log_message(f"Opened work folder: {self.work_dir}")
        except Exception as e:
            self.log_message(f"Error opening work folder: {e}")
            messagebox.showerror("Error", f"Failed to open work folder: {e}")
            
    def toggle_recording(self):
        """Start or stop action recording with fallback options and ABSOLUTE crash protection"""
        try:
            if not self.recording_available:
                # Provide alternative options when recording is not available
                try:
                    response = messagebox.askyesno("Recording Unavailable", 
                                                 "Automatic recording is not available due to system restrictions.\n\n"
                                                 "Would you like to add steps manually instead?\n\n"
                                                 "Click 'Yes' to open the Add Step dialog,\n"
                                                 "or 'No' to check permissions.")
                    if response:
                        self.add_step()
                    else:
                        if platform.system() == "Darwin":
                            messagebox.showinfo("Permission Instructions", 
                                              "To enable recording on macOS:\n\n"
                                              "1. Open System Preferences\n"
                                              "2. Go to Security & Privacy → Privacy → Accessibility\n"
                                              "3. Add this app to the list\n"
                                              "4. Restart the application\n\n"
                                              "Note: The app needs to be trusted for input monitoring.")
                        else:
                            messagebox.showinfo("Requirements", 
                                              "Recording requires the 'pynput' module and proper system permissions.")
                except Exception as dialog_error:
                    try:
                        self.log_message(f"Dialog error in toggle_recording: {dialog_error}")
                        messagebox.showinfo("Recording Unavailable", 
                                           "Recording is not available. The app will continue running normally.")
                    except:
                        pass
                return
                
            # Actual recording toggle with protection
            if not self.is_recording:
                self.start_recording()
            else:
                self.stop_recording()
                
        except Exception as e:
            # ULTIMATE safety net - NEVER crash on toggle
            try:
                self.log_message(f"Critical error in toggle_recording: {e}")
                messagebox.showerror("Recording Toggle Error", 
                                   f"Failed to toggle recording: {e}\n\n"
                                   "The app will continue running normally.")
            except:
                # If even error display fails, just continue
                pass
            
    def start_recording(self):
        """Start recording mouse and keyboard actions with GUARANTEED no-crash safety"""
        try:
            # NEVER allow the app to close - always show dialog and continue
            if not self.recording_available:
                messagebox.showwarning("Recording Unavailable", 
                                     "Recording features are not available. Please check permissions.\n\n"
                                     "The app will continue running normally.")
                return
                
            # Comprehensive macOS safety checks with absolute error protection
            if platform.system() == "Darwin":
                try:
                    if not check_macos_permissions():
                        messagebox.showerror("Permission Required", 
                                           "This app needs Accessibility permissions to record actions.\n\n"
                                           "Please go to System Preferences → Security & Privacy → "
                                           "Privacy → Accessibility and add this app.\n\n"
                                           "After granting permissions, please restart the app.\n\n"
                                           "The app will continue running normally.")
                        return
                except Exception as perm_error:
                    # NEVER crash - just disable and inform
                    self.log_message(f"Permission check failed: {perm_error}")
                    messagebox.showerror("Permission Check Failed", 
                                       "Unable to check system permissions.\n\n"
                                       "Recording is disabled for safety.\n\n"
                                       "The app will continue running normally.")
                    return
                    
                # Ultra-safe trust check without ANY risk of crashes
                try:
                    self.log_message("Checking system trust status...")
                    
                    # Use our safer trust check function
                    trust_result = check_macos_trust_status()
                    self.log_message(f"Trust check result: {trust_result}")
                    
                    if not trust_result:
                        self.log_message("Process not trusted for input monitoring")
                        self.recording_available = False
                        self.recording_status.config(text="Status: Trust Required", foreground="orange")
                        
                        messagebox.showwarning("Recording Disabled", 
                                             "Recording is disabled because this app is not trusted for input monitoring.\n\n"
                                             "To enable recording:\n"
                                             "1. Open System Preferences → Security & Privacy → Privacy → Accessibility\n"
                                             "2. Add this app to the allowed list\n"
                                             "3. Restart the application\n\n"
                                             "The app will continue running - you can add steps manually.")
                        return
                    else:
                        self.log_message("Trust status verified - recording should be safe")
                        
                except Exception as trust_error:
                    self.log_message(f"Trust check error: {trust_error}")
                    # On ANY error, disable recording to prevent crashes
                    self.recording_available = False
                    self.recording_status.config(text="Status: Check Failed", foreground="red")
                    messagebox.showerror("Trust Check Failed", 
                                       f"Cannot verify system trust status: {trust_error}\n\n"
                                       "Recording has been disabled to prevent system issues.\n\n"
                                       "The app will continue running with manual step creation.")
                    return
        except Exception as outer_error:
            # ULTIMATE safety net - NEVER let the app crash
            self.log_message(f"Critical error in start_recording: {outer_error}")
            messagebox.showerror("Recording Error", 
                               f"A critical error occurred: {outer_error}\n\n"
                               "Recording is disabled for safety.\n\n"
                               "The app will continue running normally.")
            return
        try:
            # Set initial recording state
            self.is_recording = True
            self.recorded_actions = []
            self.record_button.config(text="Stop Recording")
            self.recording_status.config(text="Status: Recording...", foreground="red")
            
            # Simplified and safer listener creation with MAXIMUM error protection
            def safe_create_listeners():
                """Create listeners with maximum safety - prevent ALL crashes"""
                try:
                    if not PYNPUT_AVAILABLE:
                        raise Exception("pynput library not available")
                    
                    # Import safely with additional checks
                    try:
                        from pynput import mouse, keyboard
                    except Exception as import_err:
                        raise Exception(f"Failed to import pynput: {import_err}")
                    
                    # Create listeners with minimal risk
                    try:
                        mouse_listener = mouse.Listener(
                            on_click=self.on_mouse_click,
                            suppress=False
                        )
                        keyboard_listener = keyboard.Listener(
                            on_press=self.on_key_press,
                            suppress=False
                        )
                        
                        return mouse_listener, keyboard_listener
                    except Exception as listener_err:
                        raise Exception(f"Failed to create listeners: {listener_err}")
                    
                except Exception as e:
                    # Schedule safe error handling on main thread - NEVER crash
                    self.root.after(0, lambda: self._handle_recording_error(f"Listener creation failed: {e}"))
                    return None, None
            
            def start_listeners_safely():
                """Start listeners with comprehensive error handling - ABSOLUTE safety"""
                try:
                    # Create listeners first
                    mouse_listener, keyboard_listener = safe_create_listeners()
                    if mouse_listener is None or keyboard_listener is None:
                        self.root.after(0, lambda: self._handle_recording_error("Failed to create listeners"))
                        return
                    
                    # Store references safely
                    self.mouse_listener = mouse_listener
                    self.keyboard_listener = keyboard_listener
                    
                    # Start with maximum safety and error checking
                    try:
                        if self.is_recording:
                            self.mouse_listener.start()
                            time.sleep(0.2)  # Brief pause
                        
                        if self.is_recording:
                            self.keyboard_listener.start()
                            time.sleep(0.1)
                        
                        if self.is_recording:
                            self.root.after(0, lambda: self.log_message("Recording started successfully"))
                        
                    except Exception as start_error:
                        self._cleanup_listeners()
                        self.root.after(0, lambda: self._handle_recording_error(f"Failed to start listeners: {start_error}"))
                    
                except Exception as thread_error:
                    self._cleanup_listeners()
                    self.root.after(0, lambda: self._handle_recording_error(f"Listener setup error: {thread_error}"))
            
            # Start in background thread with ULTIMATE error protection
            try:
                self.recording_thread = threading.Thread(target=start_listeners_safely, daemon=True)
                self.recording_thread.start()
            except Exception as thread_creation_error:
                self._handle_recording_error(f"Failed to create recording thread: {thread_creation_error}")
            
        except Exception as main_error:
            # FINAL SAFETY NET - absolutely NEVER crash the app
            self._handle_recording_error(f"Critical recording setup error: {main_error}")
    
    
    def _cleanup_listeners(self):
        """Safely cleanup listeners"""
        try:
            if hasattr(self, 'mouse_listener') and self.mouse_listener:
                try:
                    self.mouse_listener.stop()
                except:
                    pass
                self.mouse_listener = None
            
            if hasattr(self, 'keyboard_listener') and self.keyboard_listener:
                try:
                    self.keyboard_listener.stop()
                except:
                    pass
                self.keyboard_listener = None
        except:
            pass
    
    def _handle_recording_error(self, error):
        """Handle recording errors safely without EVER crashing the app"""
        try:
            # Reset recording state safely with error protection
            try:
                self.is_recording = False
                self.record_button.config(text="Start Recording")
            except Exception as ui_error:
                # Even if UI update fails, log and continue
                try:
                    self.log_message(f"UI update error: {ui_error}")
                except:
                    pass  # If even logging fails, just continue
            
            # Update status based on error type with maximum safety
            try:
                error_msg = str(error)
                self.log_message(f"Recording error: {error_msg}")
                
                # Set appropriate status with error protection
                try:
                    if "permission" in error_msg.lower() or "accessibility" in error_msg.lower():
                        self.recording_status.config(text="Status: Permission Issue", foreground="orange")
                        self.recording_available = False
                    elif "trust" in error_msg.lower() or "not trusted" in error_msg.lower():
                        self.recording_status.config(text="Status: Not Trusted", foreground="orange")
                        self.recording_available = False
                    else:
                        self.recording_status.config(text="Status: Error", foreground="red")
                except Exception as status_error:
                    try:
                        self.log_message(f"Status update error: {status_error}")
                    except:
                        pass
                
            except Exception as msg_error:
                # If error processing fails, just continue
                pass
            
            # Show user-friendly message without scary error dialogs - NEVER crash here
            try:
                if platform.system() == "Darwin":
                    error_msg = str(error).lower()
                    if "permission" in error_msg or "accessibility" in error_msg:
                        messagebox.showinfo("Recording Disabled", 
                                           "Recording is not available due to permission restrictions.\n\n"
                                           "To enable recording:\n"
                                           "• Open System Preferences → Security & Privacy → Privacy → Accessibility\n"
                                           "• Add this app to the list\n"
                                           "• Restart the application\n\n"
                                           "The app will continue running normally.")
                    elif "trust" in error_msg:
                        messagebox.showinfo("Recording Disabled", 
                                           "Recording is disabled because this app is not trusted for input monitoring.\n\n"
                                           "The app will continue running with manual step creation available.")
                    else:
                        messagebox.showinfo("Recording Issue", 
                                           f"Recording could not be started: {error}\n\n"
                                           "You can still use the app to create automation steps manually.\n\n"
                                           "The app will continue running normally.")
                else:
                    messagebox.showinfo("Recording Issue", 
                                       f"Recording is not available: {error}\n\n"
                                       "You can still create automation steps manually.\n\n"
                                       "The app will continue running normally.")
            except Exception as dialog_error:
                # If even the dialog fails, just log and continue - NEVER crash
                try:
                    self.log_message(f"Dialog error: {dialog_error} - Original error: {error}")
                except:
                    pass  # Last resort - just continue silently
                    
        except Exception as handler_error:
            # ULTIMATE SAFETY NET - if error handling itself fails
            try:
                self.log_message(f"Error in error handler: {handler_error} - Original error: {error}")
                # Try to show at least some message to user
                try:
                    messagebox.showinfo("Recording Error", 
                                       "Recording could not be started due to a system error.\n\n"
                                       "The app will continue running normally.")
                except:
                    pass  # Give up on user notification but continue running
            except:
                # Absolute last resort - just continue and let the app run
                pass
        
    def stop_recording(self):
        """Stop recording actions with enhanced cleanup and ABSOLUTE crash protection"""
        try:
            if not self.recording_available:
                return
                
            try:
                self.is_recording = False
                self.record_button.config(text="Start Recording")
                self.recording_status.config(text="Status: Ready", foreground="green")
                
                # Use the new cleanup method safely
                self._cleanup_listeners()
                
                try:
                    action_count = len(self.recorded_actions) if hasattr(self, 'recorded_actions') else 0
                    self.log_message(f"Recording stopped. Captured {action_count} actions")
                    
                    # Add recorded actions as steps with protection and auto-save
                    if hasattr(self, 'recorded_actions') and self.recorded_actions:
                        added_count = 0
                        for action in self.recorded_actions:
                            try:
                                self.current_task["steps"].append(action)
                                added_count += 1
                            except Exception as step_error:
                                self.log_message(f"Error adding recorded step: {step_error}")
                        
                        if added_count > 0:
                            # Update modified timestamp and auto-save
                            self.current_task["modified"] = datetime.now().isoformat()
                            self.save_session_data()
                            self.log_message(f"✅ Added {added_count} recorded steps (Auto-saved)")
                        
                    self.refresh_steps_list()
                    
                except Exception as actions_error:
                    self.log_message(f"Error processing recorded actions: {actions_error}")
                
            except Exception as stop_error:
                self.log_message(f"Error stopping recording: {stop_error}")
                # Force cleanup even if there's an error
                try:
                    self._cleanup_listeners()
                except:
                    pass
                
        except Exception as main_stop_error:
            # ULTIMATE safety net - NEVER crash when stopping
            try:
                self.log_message(f"Critical error in stop_recording: {main_stop_error}")
                # Try to force cleanup
                try:
                    self._cleanup_listeners()
                except:
                    pass
                messagebox.showinfo("Recording Stop Error", 
                                   f"Error stopping recording: {main_stop_error}\n\n"
                                   "The app will continue running normally.")
            except:
                # Last resort - just continue
                pass
        
    def on_mouse_click(self, x, y, button, pressed):
        """Handle mouse click events during recording"""
        try:
            if pressed and self.is_recording and self.recording_available:
                action = {
                    "type": "mouse_click",
                    "description": f"Click {button.name} at ({x}, {y})",
                    "parameters": {
                        "x": x,
                        "y": y,
                        "button": button.name
                    }
                }
                # Thread-safe append
                self.recorded_actions.append(action)
        except Exception as e:
            # Schedule error logging on main thread
            self.root.after(0, lambda: self.log_message(f"Mouse click recording error: {e}"))
            
    def on_mouse_move(self, x, y):
        """Handle mouse move events during recording"""
        try:
            # Only record significant moves to avoid too many actions
            if self.is_recording and self.recording_available and len(self.recorded_actions) > 0:
                last_action = self.recorded_actions[-1]
                if (last_action.get("type") != "mouse_move" or 
                    abs(last_action["parameters"]["x"] - x) > 10 or
                    abs(last_action["parameters"]["y"] - y) > 10):
                    
                    action = {
                        "type": "mouse_move",
                        "description": f"Move mouse to ({x}, {y})",
                        "parameters": {
                            "x": x,
                            "y": y
                        }
                    }
                    # Thread-safe append
                    self.recorded_actions.append(action)
        except Exception as e:
            # Schedule error logging on main thread
            self.root.after(0, lambda: self.log_message(f"Mouse move recording error: {e}"))
                
    def on_key_press(self, key):
        """Handle keyboard events during recording"""
        try:
            if self.is_recording and self.recording_available:
                key_name = key.char if hasattr(key, 'char') and key.char else str(key)
                action = {
                    "type": "key_press",
                    "description": f"Press key: {key_name}",
                    "parameters": {
                        "key": key_name
                    }
                }
                # Thread-safe append
                self.recorded_actions.append(action)
        except Exception as e:
            # Schedule error logging on main thread
            self.root.after(0, lambda: self.log_message(f"Key press recording error: {e}"))
                
    def clear_recorded_actions(self):
        """Clear recorded actions"""
        self.recorded_actions = []
        self.log_message("Recorded actions cleared")
        
    def add_step(self):
        """Add a new automation step"""
        self.open_step_editor()
        
    def edit_step(self):
        """Edit selected step"""
        selection = self.steps_tree.selection()
        if selection:
            step_index = int(selection[0]) - 1
            if 0 <= step_index < len(self.current_task["steps"]):
                self.open_step_editor(step_index)
        else:
            messagebox.showwarning("Warning", "Please select a step to edit")
            
    def delete_step(self):
        """Delete selected step and auto-save"""
        try:
            selection = self.steps_tree.selection()
            if selection:
                step_index = int(selection[0]) - 1
                if 0 <= step_index < len(self.current_task["steps"]):
                    if messagebox.askyesno("Confirm", "Delete selected step?"):
                        deleted_step = self.current_task["steps"][step_index]
                        del self.current_task["steps"][step_index]
                        self.current_task["modified"] = datetime.now().isoformat()
                        
                        # Auto-save after deleting step
                        self.save_session_data()
                        self.refresh_steps_list()
                        self.log_message(f"✅ Step {step_index + 1} deleted (Auto-saved)")
            else:
                messagebox.showwarning("Warning", "Please select a step to delete")
        except Exception as e:
            self.log_message(f"⚠️ Error deleting step: {e}")
            messagebox.showerror("Error", f"Failed to delete step: {e}")
            
    def open_step_editor(self, step_index=None):
        """Open step editor window"""
        StepEditorWindow(self, step_index)
        
    def refresh_steps_list(self):
        """Refresh the steps list display"""
        self.clear_steps_list()
        for i, step in enumerate(self.current_task["steps"]):
            self.steps_tree.insert("", tk.END, iid=str(i+1), text=str(i+1),
                                 values=(step.get("type", ""), 
                                       step.get("description", ""),
                                       str(step.get("parameters", {}))))
                                       
    def clear_steps_list(self):
        """Clear the steps list"""
        for item in self.steps_tree.get_children():
            self.steps_tree.delete(item)
            
    def run_selected_step(self):
        """Run the selected step"""
        selection = self.steps_tree.selection()
        if selection:
            step_index = int(selection[0]) - 1
            if 0 <= step_index < len(self.current_task["steps"]):
                self.execute_step(self.current_task["steps"][step_index], step_index + 1)
        else:
            messagebox.showwarning("Warning", "Please select a step to run")
            
    def run_all_steps(self):
        """Run all steps in sequence"""
        if not self.current_task["steps"]:
            messagebox.showwarning("Warning", "No steps to execute")
            return
            
        self.execution_status.config(text="Running...", foreground="orange")
        threading.Thread(target=self._execute_all_steps, daemon=True).start()
        
    def _execute_all_steps(self):
        """Execute all steps in a separate thread"""
        try:
            for i, step in enumerate(self.current_task["steps"]):
                self.execute_step(step, i + 1)
                time.sleep(0.5)  # Small delay between steps
                
            self.execution_status.config(text="Completed", foreground="green")
            self.log_message("All steps executed successfully")
        except Exception as e:
            self.execution_status.config(text="Error", foreground="red")
            self.log_message(f"Execution error: {e}")
            
    def execute_step(self, step, step_number):
        """Execute a single step"""
        try:
            self.log_message(f"Executing step {step_number}: {step['description']}")
            
            step_type = step.get("type", "")
            params = step.get("parameters", {})
            
            if step_type == "mouse_click":
                if PYAUTOGUI_AVAILABLE and pyautogui is not None:
                    pyautogui.click(params["x"], params["y"])
                else:
                    self.log_message("⚠️ pyautogui not available - cannot perform mouse click")
            elif step_type == "mouse_move":
                if PYAUTOGUI_AVAILABLE and pyautogui is not None:
                    pyautogui.moveTo(params["x"], params["y"])
                else:
                    self.log_message("⚠️ pyautogui not available - cannot perform mouse move")
            elif step_type == "key_press":
                if PYAUTOGUI_AVAILABLE and pyautogui is not None:
                    pyautogui.press(params["key"])
                else:
                    self.log_message("⚠️ pyautogui not available - cannot perform key press")
            elif step_type == "delay":
                time.sleep(params.get("seconds", 1))
            elif step_type == "type_text":
                if PYAUTOGUI_AVAILABLE and pyautogui is not None:
                    pyautogui.typewrite(params.get("text", ""))
                else:
                    self.log_message("⚠️ pyautogui not available - cannot type text")
            else:
                self.log_message(f"Unknown step type: {step_type}")
                
        except Exception as e:
            self.log_message(f"Error executing step {step_number}: {e}")
            
    def stop_execution(self):
        """Stop execution (placeholder for future implementation)"""
        self.execution_status.config(text="Stopped", foreground="red")
        self.log_message("Execution stopped")
        
    def open_mouse_control(self):
        """Open mouse control window"""
        MouseControlWindow(self)
        
    def capture_screen(self):
        """Capture screenshot"""
        try:
            if PYAUTOGUI_AVAILABLE and pyautogui is not None:
                screenshot = pyautogui.screenshot()
                filepath = os.path.join(self.work_dir, f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png")
                screenshot.save(filepath)
                self.log_message(f"Screenshot saved: {filepath}")
                messagebox.showinfo("Success", f"Screenshot saved to {filepath}")
            else:
                self.log_message("⚠️ pyautogui not available - cannot capture screenshot")
                messagebox.showerror("Error", "Screenshot feature requires pyautogui library")
        except Exception as e:
            self.log_message(f"Error capturing screen: {e}")
            messagebox.showerror("Error", f"Failed to capture screen: {e}")
            
    def clear_log(self):
        """Clear the log text"""
        self.log_text.delete(1.0, tk.END)
        
    def save_log(self):
        """Save log to file"""
        log_content = self.log_text.get(1.0, tk.END)
        filepath = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if filepath:
            try:
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(log_content)
                messagebox.showinfo("Success", f"Log saved to {filepath}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save log: {e}")


class StepEditorWindow:
    def __init__(self, parent, step_index=None):
        self.parent = parent
        self.step_index = step_index
        
        self.window = tk.Toplevel(parent.root)
        self.window.title("Step Editor")
        self.window.geometry("400x300")
        self.window.grab_set()
        
        self.setup_ui()
        
        if step_index is not None:
            self.load_step_data()
            
    def setup_ui(self):
        main_frame = ttk.Frame(self.window, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Step type
        ttk.Label(main_frame, text="Step Type:").grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        self.step_type_var = tk.StringVar()
        step_type_combo = ttk.Combobox(main_frame, textvariable=self.step_type_var, 
                                     values=["mouse_click", "mouse_move", "key_press", "type_text", "delay"])
        step_type_combo.grid(row=0, column=1, sticky=(tk.W, tk.E), pady=(0, 5))
        
        # Description
        ttk.Label(main_frame, text="Description:").grid(row=1, column=0, sticky=tk.W, pady=(0, 5))
        self.description_var = tk.StringVar()
        ttk.Entry(main_frame, textvariable=self.description_var).grid(row=1, column=1, sticky=(tk.W, tk.E), pady=(0, 5))
        
        # Parameters
        ttk.Label(main_frame, text="Parameters (JSON):").grid(row=2, column=0, sticky=(tk.W, tk.N), pady=(0, 5))
        self.params_text = tk.Text(main_frame, height=8, width=30)
        self.params_text.grid(row=2, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, columnspan=2, pady=(10, 0))
        
        ttk.Button(button_frame, text="Save", command=self.save_step).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="Cancel", command=self.window.destroy).pack(side=tk.LEFT)
        
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
    def load_step_data(self):
        """Load existing step data for editing"""
        step = self.parent.current_task["steps"][self.step_index]
        self.step_type_var.set(step.get("type", ""))
        self.description_var.set(step.get("description", ""))
        self.params_text.insert(1.0, json.dumps(step.get("parameters", {}), indent=2))
        
    def save_step(self):
        """Save the step and auto-save session"""
        try:
            step_data = {
                "type": self.step_type_var.get(),
                "description": self.description_var.get(),
                "parameters": json.loads(self.params_text.get(1.0, tk.END))
            }
            
            if self.step_index is not None:
                self.parent.current_task["steps"][self.step_index] = step_data
                action = "updated"
            else:
                self.parent.current_task["steps"].append(step_data)
                action = "added"
            
            # Update modified timestamp
            self.parent.current_task["modified"] = datetime.now().isoformat()
            
            # Auto-save session immediately
            self.parent.save_session_data()
            
            self.parent.refresh_steps_list()
            self.parent.log_message(f"✅ Step {action}: {step_data['description']} (Auto-saved)")
            self.window.destroy()
            
        except json.JSONDecodeError:
            messagebox.showerror("Error", "Invalid JSON in parameters field")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save step: {e}")


class MouseControlWindow:
    def __init__(self, parent):
        self.parent = parent
        
        self.window = tk.Toplevel(parent.root)
        self.window.title("Mouse Control")
        self.window.geometry("300x200")
        
        self.setup_ui()
        
    def setup_ui(self):
        main_frame = ttk.Frame(self.window, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Current position
        self.position_label = ttk.Label(main_frame, text="Position: (0, 0)")
        self.position_label.pack(pady=(0, 10))
        
        # Update position
        self.update_position()
        
        # Control buttons
        ttk.Button(main_frame, text="Get Current Position", command=self.get_position).pack(pady=5)
        ttk.Button(main_frame, text="Click at Position", command=self.click_at_position).pack(pady=5)
        
        # Position input
        position_frame = ttk.Frame(main_frame)
        position_frame.pack(pady=10)
        
        ttk.Label(position_frame, text="X:").grid(row=0, column=0, padx=(0, 5))
        self.x_var = tk.StringVar()
        ttk.Entry(position_frame, textvariable=self.x_var, width=10).grid(row=0, column=1, padx=(0, 10))
        
        ttk.Label(position_frame, text="Y:").grid(row=0, column=2, padx=(0, 5))
        self.y_var = tk.StringVar()
        ttk.Entry(position_frame, textvariable=self.y_var, width=10).grid(row=0, column=3)
        
    def update_position(self):
        """Update current mouse position"""
        try:
            if PYAUTOGUI_AVAILABLE and pyautogui is not None:
                x, y = pyautogui.position()
                self.position_label.config(text=f"Position: ({x}, {y})")
            else:
                self.position_label.config(text="Position: (pyautogui not available)")
            self.window.after(100, self.update_position)
        except:
            pass
            
    def get_position(self):
        """Get current mouse position and set in input fields"""
        if PYAUTOGUI_AVAILABLE and pyautogui is not None:
            x, y = pyautogui.position()
            self.x_var.set(str(x))
            self.y_var.set(str(y))
        else:
            messagebox.showerror("Error", "pyautogui not available - cannot get mouse position")
        
    def click_at_position(self):
        """Click at specified position"""
        try:
            if PYAUTOGUI_AVAILABLE and pyautogui is not None:
                x = int(self.x_var.get())
                y = int(self.y_var.get())
                pyautogui.click(x, y)
                self.parent.log_message(f"Clicked at position ({x}, {y})")
            else:
                messagebox.showerror("Error", "pyautogui not available - cannot perform click")
        except ValueError:
            messagebox.showerror("Error", "Please enter valid coordinates")


# Add cleanup functionality to the main OHOAutoApp class
def cleanup_app(app):
    """Clean up resources when closing the app and save session data"""
    try:
        # Save session data before cleanup
        try:
            app.save_session_data()
            app.log_message("💾 Session data saved before exit")
        except Exception as save_error:
            try:
                app.log_message(f"⚠️ Could not save session data: {save_error}")
            except:
                pass
        
        # Stop any recording
        if app.is_recording:
            app.stop_recording()
        
        # Clean up listeners
        if hasattr(app, 'mouse_listener') and app.mouse_listener:
            try:
                app.mouse_listener.stop()
            except:
                pass
        
        if hasattr(app, 'keyboard_listener') and app.keyboard_listener:
            try:
                app.keyboard_listener.stop()
            except:
                pass
                
        app.log_message("✅ Application cleanup completed")
    except Exception as e:
        print(f"Cleanup error: {e}")


if __name__ == "__main__":
    # Global exception handler to prevent unexpected crashes
    def handle_exception(exc_type, exc_value, exc_traceback):
        if issubclass(exc_type, KeyboardInterrupt):
            sys.__excepthook__(exc_type, exc_value, exc_traceback)
            return
        
        error_msg = f"Unexpected error: {exc_type.__name__}: {exc_value}"
        print(f"\n{'='*60}")
        print("⚠️  UNEXPECTED ERROR CAUGHT")
        print(f"{'='*60}")
        print(error_msg)
        print(f"{'='*60}\n")
        
        # Try to show user-friendly message
        try:
            import tkinter.messagebox as mb
            mb.showerror("Application Error", 
                        f"An unexpected error occurred, but the app will continue running.\n\n"
                        f"Error: {exc_type.__name__}\n\n"
                        f"If this keeps happening, please restart the application.")
        except:
            pass
    
    # Set the global exception handler
    sys.excepthook = handle_exception
    
    # Early permission check on macOS
    if platform.system() == "Darwin":
        if not check_macos_permissions():
            print("\n" + "="*60)
            print("⚠️  MACOS PERMISSION REQUIRED")
            print("="*60)
            print("This app needs Accessibility permissions to function properly.")
            print("\nTo grant permissions:")
            print("1. Open System Preferences")
            print("2. Go to Security & Privacy → Privacy → Accessibility")
            print("3. Click the lock to make changes")
            print("4. Add this app to the list")
            print("\nThe app will continue running but some features may be disabled.")
            print("="*60 + "\n")
    
    try:
        root = tk.Tk()
        app = OHOAutoApp(root)
        
        # Set up cleanup when window is closed
        def on_closing():
            try:
                cleanup_app(app)
            except Exception as e:
                print(f"Cleanup error: {e}")
            finally:
                try:
                    root.destroy()
                except:
                    pass
        
        root.protocol("WM_DELETE_WINDOW", on_closing)
        
        # Additional error handling for main loop
        try:
            root.mainloop()
        except Exception as e:
            print(f"Main loop error: {e}")
            
    except Exception as e:
        print(f"Application startup error: {e}")
        try:
            import tkinter.messagebox as mb
            mb.showerror("Startup Error", 
                        f"Failed to start the application.\n\n"
                        f"Error: {e}\n\n"
                        f"Please check system permissions and try again.")
        except:
            pass
