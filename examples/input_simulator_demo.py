"""
Input Simulator Demo

Demonstrates how to use the InputSimulator to record and play back
mouse and keyboard actions.
"""
import time
import os
import sys
from pathlib import Path

# Add the project root to the Python path
project_root = str(Path(__file__).parent.parent)
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from app.core.input_simulator import get_input_simulator

def main():
    # Get the input simulator instance
    simulator = get_input_simulator()
    
    print("=== Input Simulator Demo ===")
    print("1. Record mouse and keyboard actions")
    print("2. Play back recorded actions")
    print("3. Save recording to file")
    print("4. Load recording from file")
    print("5. Exit")
    
    while True:
        choice = input("\nEnter your choice (1-5): ").strip()
        
        if choice == "1":
            # Record actions
            print("\n=== Recording Mode ===")
            print("Move your mouse and use the keyboard to record actions.")
            print("Press ESC to stop recording.")
            
            # Set up callbacks
            def on_recording_change(is_recording):
                status = "started" if is_recording else "stopped"
                print(f"\nRecording {status}")
                
            simulator.on_recording_change = on_recording_change
            
            # Start recording
            if simulator.start_recording():
                # Wait for recording to stop (user presses ESC)
                while simulator.is_recording:
                    time.sleep(0.1)
                
                print(f"Recorded {len(simulator.recorded_actions)} actions")
        
        elif choice == "2":
            # Play back recorded actions
            if not simulator.recorded_actions:
                print("No actions recorded. Please record some actions first.")
                continue
                
            print("\n=== Playback Mode ===")
            print("Playing back recorded actions...")
            
            # Set up callbacks
            def on_playback_change(is_playing):
                status = "started" if is_playing else "finished"
                print(f"\nPlayback {status}")
                
            simulator.on_playback_change = on_playback_change
            
            # Play back the recording
            simulator.play_actions()
            
            # Wait for playback to finish
            while simulator.is_playing:
                time.sleep(0.1)
        
        elif choice == "3":
            # Save recording to file
            if not simulator.recorded_actions:
                print("No actions recorded. Please record some actions first.")
                continue
                
            filename = input("Enter filename to save (e.g., recording.json): ").strip()
            if not filename:
                print("Filename cannot be empty")
                continue
                
            if not filename.endswith('.json'):
                filename += '.json'
                
            # Create recordings directory if it doesn't exist
            os.makedirs("recordings", exist_ok=True)
            filepath = os.path.join("recordings", filename)
            
            if simulator.save_recording(filepath):
                print(f"Recording saved to {filepath}")
            else:
                print("Failed to save recording")
        
        elif choice == "4":
            # Load recording from file
            filename = input("Enter filename to load (e.g., recording.json): ").strip()
            if not filename:
                print("Filename cannot be empty")
                continue
                
            filepath = os.path.join("recordings", filename)
            
            if not os.path.exists(filepath):
                print(f"File not found: {filepath}")
                continue
                
            actions = simulator.load_recording(filepath)
            if actions:
                print(f"Loaded {len(actions)} actions from {filepath}")
            else:
                print("Failed to load recording")
        
        elif choice == "5":
            # Exit
            print("Exiting...")
            break
            
        else:
            print("Invalid choice. Please enter a number between 1 and 5.")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nExiting...")
    except Exception as e:
        print(f"An error occurred: {e}")
    finally:
        # Make sure to clean up
        simulator = get_input_simulator()
        if simulator.is_recording:
            simulator.stop_recording()
        if simulator.is_playing:
            simulator.stop_playback()
