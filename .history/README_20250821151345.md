# OHO Auto - RPA Automation Tool

A comprehensive GUI-based automation tool built with Python that allows users to create, manage, and execute automation tasks. This application supports cross-platform operation (Windows and macOS) and provides powerful features for recording and replaying user actions.

## Features

### Core Functionality
1. **Task Naming**: Set custom names for automation tasks
2. **Step Management**: Add, edit, and delete automation steps
3. **Action Recording**: Record mouse clicks, movements, and keyboard inputs
4. **File Operations**: Open work folders and manage task files
5. **Mouse Control**: Precise mouse positioning and clicking
6. **Action Replay**: Execute recorded actions automatically

### User Interface
- **Modern GUI**: Built with Tkinter for cross-platform compatibility
- **Menu System**: File and Tools menus for easy navigation
- **Task Information Panel**: Set and display task names
- **Recording Controls**: Start/stop action recording with status indicators
- **Steps Management**: Tree view for organizing automation steps
- **Action Log**: Real-time logging of all activities
- **Execution Controls**: Run individual steps or entire sequences

### Automation Capabilities
- **Mouse Actions**: Click, move, drag operations
- **Keyboard Input**: Key presses and text typing
- **Delays**: Configurable wait times between actions
- **Screen Capture**: Take screenshots for reference
- **File Management**: Save/load automation tasks as JSON files

## Requirements

- Python 3.11 or higher
- Cross-platform support (Windows, macOS)
- Required packages (see requirements.txt):
  - pynput>=1.7.6
  - pyautogui>=0.9.54
  - Pillow>=10.0.0

## Installation

1. Clone or download the project
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the application:
   ```bash
   python main.py
   ```

## Usage

### Creating a New Task
1. Launch the application
2. Enter a task name in the "Task Name" field
3. Click "Set Name" to confirm

### Recording Actions
1. Click "Start Recording" to begin capturing actions
2. Perform the actions you want to automate (mouse clicks, movements, keyboard input)
3. Click "Stop Recording" to finish
4. Recorded actions will appear in the Steps list

### Managing Steps
- **Add Step**: Manually add automation steps
- **Edit Step**: Modify existing step parameters
- **Delete Step**: Remove unwanted steps
- **Run Step**: Execute a single step for testing

### Saving and Loading Tasks
- Use File → Save Task to save your automation sequence
- Use File → Open Task to load previously saved tasks
- Tasks are saved as JSON files in the work directory

### Execution
- **Run All Steps**: Execute the entire automation sequence
- **Stop Execution**: Halt running automation
- Monitor progress in the Action Log

### File Management
- Use File → Open Work Folder to access the tasks directory
- Tasks are automatically saved to ~/Documents/OHO_Auto_Tasks

## Step Types

The application supports various automation step types:

1. **mouse_click**: Click at specific coordinates
2. **mouse_move**: Move mouse to coordinates
3. **key_press**: Press keyboard keys
4. **type_text**: Type text strings
5. **delay**: Add wait times between actions

## Task File Format

Tasks are saved as JSON files with the following structure:
```json
{
  "name": "Task Name",
  "created": "2024-01-01T00:00:00",
  "modified": "2024-01-01T00:00:00",
  "steps": [
    {
      "type": "mouse_click",
      "description": "Click at (100, 200)",
      "parameters": {
        "x": 100,
        "y": 200,
        "button": "left"
      }
    }
  ]
}
```

## Development

The application is structured with:
- `main.py`: Main application file with all classes
- `requirements.txt`: Python dependencies
- `README.md`: This documentation

### Key Classes
- **OHOAutoApp**: Main application class
- **StepEditorWindow**: Dialog for editing automation steps
- **MouseControlWindow**: Mouse control utility

## License

This project is open source and available under the MIT License.

## Contributing

Contributions are welcome! Please feel free to submit pull requests or report issues.

## Support

For support and questions, please create an issue in the project repository.
