"""
Input Simulator Module

Provides low-level mouse and keyboard automation capabilities for testing.
"""
import time
import logging
import pyautogui
from pynput import mouse, keyboard
from typing import Dict, Any, Optional, List, Callable, Tuple
from dataclasses import dataclass, asdict, field
from enum import Enum, auto
import json
from pathlib import Path

# Configure logging
logger = logging.getLogger(__name__)

# Safety settings
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.1

class ActionType(Enum):
    """Types of input actions that can be recorded and played back."""
    MOVE = "move"
    CLICK = "click"
    RIGHT_CLICK = "right_click"
    DOUBLE_CLICK = "double_click"
    SCROLL = "scroll"
    TYPE = "type"
    PRESS = "press"
    HOTKEY = "hotkey"
    WAIT = "wait"

@dataclass
class InputAction:
    """Represents a single input action."""
    action_type: ActionType
    x: Optional[int] = None
    y: Optional[int] = None
    text: Optional[str] = None
    key: Optional[str] = None
    keys: Optional[List[str]] = None
    amount: Optional[int] = None
    duration: float = 0.5
    timestamp: float = field(default_factory=time.time)
    
    def to_dict(self) -> dict:
        """Convert action to dictionary for JSON serialization."""
        result = {"action": self.action_type.value, "timestamp": self.timestamp}
        if self.x is not None and self.y is not None:
            result.update({"x": self.x, "y": self.y})
        if self.text is not None:
            result["text"] = self.text
        if self.key is not None:
            result["key"] = self.key
        if self.keys is not None:
            result["keys"] = self.keys
        if self.amount is not None:
            result["amount"] = self.amount
        if self.duration != 0.5:
            result["duration"] = self.duration
        return result
    
    @classmethod
    def from_dict(cls, data: dict) -> 'InputAction':
        """Create action from dictionary."""
        return cls(
            action_type=ActionType(data["action"]),
            x=data.get("x"),
            y=data.get("y"),
            text=data.get("text"),
            key=data.get("key"),
            keys=data.get("keys"),
            amount=data.get("amount"),
            duration=data.get("duration", 0.5),
            timestamp=data.get("timestamp", time.time())
        )

class InputSimulator:
    """
    Handles recording and playback of mouse and keyboard inputs.
    """
    def __init__(self):
        self.is_recording = False
        self.is_playing = False
        self.recorded_actions = []
        self.playback_thread = None
        self.recording_thread = None
        self.mouse_listener = None
        self.keyboard_listener = None
        self.recording_start_time = 0
        
        # Callbacks
        self.on_action_callback = None
        self.on_recording_change = None
        self.on_playback_change = None
    
    # Action creation methods
    def create_move(self, x: int, y: int, duration: float = 0.5) -> InputAction:
        """Create a mouse move action."""
        return InputAction(ActionType.MOVE, x=x, y=y, duration=duration)
    
    def create_click(self, x: Optional[int] = None, y: Optional[int] = None, button: str = 'left') -> InputAction:
        """Create a mouse click action."""
        action_type = {
            'left': ActionType.CLICK,
            'right': ActionType.RIGHT_CLICK,
            'double': ActionType.DOUBLE_CLICK
        }.get(button, ActionType.CLICK)
        return InputAction(action_type, x=x, y=y)
    
    def create_scroll(self, amount: int) -> InputAction:
        """Create a scroll action."""
        return InputAction(ActionType.SCROLL, amount=amount)
    
    def create_type(self, text: str) -> InputAction:
        """Create a type action."""
        return InputAction(ActionType.TYPE, text=text)
    
    def create_press(self, key: str) -> InputAction:
        """Create a key press action."""
        return InputAction(ActionType.PRESS, key=key)
    
    def create_hotkey(self, *keys: str) -> InputAction:
        """Create a hotkey action."""
        return InputAction(ActionType.HOTKEY, keys=list(keys))
    
    def create_wait(self, seconds: float) -> InputAction:
        """Create a wait action."""
        return InputAction(ActionType.WAIT, duration=seconds)
    
    # Action execution
    def execute_action(self, action: Union[InputAction, dict]) -> bool:
        """Execute a single input action."""
        if isinstance(action, dict):
            action = InputAction.from_dict(action)
            
        try:
            if self.on_action_callback:
                self.on_action_callback(action)
                
            if action.action_type == ActionType.MOVE:
                if action.x is not None and action.y is not None:
                    pyautogui.moveTo(action.x, action.y, duration=action.duration)
                return True
                
            elif action.action_type == ActionType.CLICK:
                if action.x is not None and action.y is not None:
                    pyautogui.click(x=action.x, y=action.y)
                else:
                    pyautogui.click()
                return True
                
            elif action.action_type == ActionType.RIGHT_CLICK:
                if action.x is not None and action.y is not None:
                    pyautogui.rightClick(x=action.x, y=action.y)
                else:
                    pyautogui.rightClick()
                return True
                
            elif action.action_type == ActionType.DOUBLE_CLICK:
                if action.x is not None and action.y is not None:
                    pyautogui.doubleClick(x=action.x, y=action.y)
                else:
                    pyautogui.doubleClick()
                return True
                
            elif action.action_type == ActionType.SCROLL:
                pyautogui.scroll(action.amount)
                return True
                
            elif action.action_type == ActionType.TYPE:
                pyautogui.write(action.text)
                return True
                
            elif action.action_type == ActionType.PRESS:
                pyautogui.press(action.key)
                return True
                
            elif action.action_type == ActionType.HOTKEY:
                pyautogui.hotkey(*action.keys)
                return True
                
            elif action.action_type == ActionType.WAIT:
                time.sleep(action.duration)
                return True
                
        except Exception as e:
            logger.error(f"Error executing action {action.action_type}: {e}")
            return False
    
    # Recording functionality
    def start_recording(self):
        """Start recording mouse and keyboard actions."""
        if self.is_recording:
            return False
            
        self.is_recording = True
        self.recorded_actions = []
        self.recording_start_time = time.time()
        
        def on_move(x, y):
            if not self.is_recording:
                return False
            self._add_action(self.create_move(x, y))
            
        def on_click(x, y, button, pressed):
            if not self.is_recording or not pressed:
                return
                
            action = None
            if button == button.left:
                action = self.create_click(x, y, 'left')
            elif button == button.right:
                action = self.create_click(x, y, 'right')
                
            if action:
                self._add_action(action)
                
        def on_scroll(x, y, dx, dy):
            if not self.is_recording:
                return
            self._add_action(self.create_scroll(int(dy)))
            
        def on_press(key):
            if not self.is_recording:
                return True
                
            try:
                key_str = key.char
            except AttributeError:
                key_str = key.name
                
            self._add_action(self.create_press(key_str))
            
            # Stop listener if ESC is pressed
            if key == keyboard.Key.esc:
                self.stop_recording()
                return False
                
        # Start listeners
        self.mouse_listener = mouse.Listener(
            on_move=on_move,
            on_click=on_click,
            on_scroll=on_scroll
        )
        
        self.keyboard_listener = keyboard.Listener(
            on_press=on_press
        )
        
        self.mouse_listener.start()
        self.keyboard_listener.start()
        
        if self.on_recording_change:
            self.on_recording_change(True)
            
        return True
    
    def stop_recording(self) -> List[dict]:
        """Stop recording and return the recorded actions."""
        if not self.is_recording:
            return []
            
        self.is_recording = False
        
        if self.mouse_listener:
            self.mouse_listener.stop()
            self.mouse_listener = None
            
        if self.keyboard_listener:
            self.keyboard_listener.stop()
            self.keyboard_listener = None
            
        if self.on_recording_change:
            self.on_recording_change(False)
            
        return [action.to_dict() for action in self.recorded_actions]
    
    def _add_action(self, action: InputAction):
        """Add an action to the recording with timestamp."""
        action.timestamp = time.time() - self.recording_start_time
        self.recorded_actions.append(action)
        logger.debug(f"Recorded action: {action.action_type} at {action.timestamp:.2f}s")
    
    # Playback functionality
    def play_actions(self, actions: List[dict] = None, loop: bool = False, speed: float = 1.0):
        """Play back recorded actions."""
        if self.is_playing:
            return False
            
        actions_to_play = actions or [a.to_dict() for a in self.recorded_actions]
        if not actions_to_play:
            return False
            
        self.is_playing = True
        
        def playback_loop():
            try:
                while self.is_playing:
                    start_time = time.time()
                    last_action_time = 0
                    
                    for action_data in actions_to_play:
                        if not self.is_playing:
                            break
                            
                        # Calculate delay
                        current_time = time.time() - start_time
                        action_time = action_data.get("timestamp", 0) / speed
                        
                        # Wait until it's time for the next action
                        if action_time > current_time:
                            time.sleep((action_time - current_time) / speed)
                        
                        # Execute the action
                        self.execute_action(action_data)
                        last_action_time = action_time
                    
                    if not loop:
                        break
                        
            except Exception as e:
                logger.error(f"Error during playback: {e}")
            finally:
                self.is_playing = False
                if self.on_playback_change:
                    self.on_playback_change(False)
        
        # Start playback in a separate thread
        self.playback_thread = threading.Thread(target=playback_loop, daemon=True)
        self.playback_thread.start()
        
        if self.on_playback_change:
            self.on_playback_change(True)
            
        return True
    
    def stop_playback(self):
        """Stop the current playback."""
        self.is_playing = False
        if self.playback_thread:
            self.playback_thread.join()
            self.playback_thread = None
    
    # Save/load functionality
    def save_recording(self, filepath: str) -> bool:
        """Save recorded actions to a JSON file."""
        try:
            with open(filepath, 'w') as f:
                json.dump([a.to_dict() for a in self.recorded_actions], f, indent=2)
            return True
        except Exception as e:
            logger.error(f"Error saving recording: {e}")
            return False
    
    def load_recording(self, filepath: str) -> List[dict]:
        """Load recorded actions from a JSON file."""
        try:
            with open(filepath, 'r') as f:
                actions_data = json.load(f)
            self.recorded_actions = [InputAction.from_dict(a) for a in actions_data]
            return [a.to_dict() for a in self.recorded_actions]
        except Exception as e:
            logger.error(f"Error loading recording: {e}")
            return []

# Singleton instance
input_simulator = InputSimulator()

def get_input_simulator() -> InputSimulator:
    """Get the global input simulator instance."""
    return input_simulator
