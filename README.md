# ExamBROWSER

**A Secure Desktop-Based Examination Browser Built with Python**

ExamBROWSER is a Python-based desktop application designed to provide a controlled environment for conducting online examinations. It aims to minimize unauthorized activities during assessments by restricting access to external applications, browser navigation and other system-level interactions.

The application focuses on examination integrity, controlled navigation, usability and a simplified interface for students taking online assessments.

## Features

- **Secure Examination Environment:** Provides a dedicated environment for conducting examinations.
- **Application Lockdown:** Implements restrictions to minimize access to unauthorized applications and system functionality.
- **Controlled Navigation:** Restricts access to external websites and unwanted browser navigation.
- **Zoom Controls:** Provides zoom functionality for improved readability and accessibility.
- **Desktop Application:** Runs as a standalone desktop application.
- **Custom Interface:** Includes application branding, icons and a dedicated examination interface.

## Technology Stack

| Technology       | Purpose                              |
| ---------------- | ------------------------------------ |
| Python           | Core application development         |
| PyQt5            | Desktop graphical user interface     |
| PyInstaller      | Packaging the application            |
| Python Libraries | Supporting application functionality |

## Project Structure

```text
EXAM_BROWSER/
│
├── exam_browser.py       # Main application source code
├── Exam Browser.spec     # PyInstaller configuration
├── exam_browser.ico      # Application icon
├── logo.png              # Application logo
├── requirements.txt      # Python dependencies
├── README.md             # Project documentation
└── .gitignore            # Git ignored files
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/RohithNarayanan/ExamBROWSER.git
```

### 2. Navigate to the Project Directory

```bash
cd ExamBROWSER
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Virtual Environment

**Windows:**

```powershell
venv\Scripts\activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the Application

```bash
python exam_browser.py
```

## Building the Executable

The application can be packaged into a standalone Windows executable using PyInstaller.

```bash
pip install pyinstaller
```

Build using the existing specification file:

```bash
pyinstaller "Exam Browser.spec"
```

The generated executable will be available in the `dist/` directory.

## Purpose

ExamBROWSER aims to improve the reliability of digital examinations by providing a controlled testing environment. Its design emphasizes:

- **Accountability:** Encouraging responsible examination practices.
- **Rigidity:** Maintaining a structured examination environment.
- **Security:** Restricting unauthorized activities during assessments.
- **Feasibility:** Providing a practical desktop-based solution for examination deployment.

## Author

**Rohith Narayanan**

- GitHub: [@RohithNarayanan](https://github.com/RohithNarayanan)
