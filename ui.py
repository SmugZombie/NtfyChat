"""
Terminal UI with colors and formatting for NTFY Chat
"""

import sys
from datetime import datetime
from typing import Optional

class ChatUI:
    # ANSI color codes for dark mode theme
    COLORS = {
        'reset': '\033[0m',
        'bold': '\033[1m',
        'dim': '\033[2m',
        'red': '\033[31m',
        'green': '\033[32m',
        'yellow': '\033[33m',
        'blue': '\033[34m',
        'magenta': '\033[35m',
        'cyan': '\033[36m',
        'white': '\033[37m',
        'bright_red': '\033[91m',
        'bright_green': '\033[92m',
        'bright_yellow': '\033[93m',
        'bright_blue': '\033[94m',
        'bright_magenta': '\033[95m',
        'bright_cyan': '\033[96m',
        'bright_white': '\033[97m',
        'gray': '\033[90m',
    }
    
    def __init__(self):
        self.input_prompt = "> "
    
    def colorize(self, text: str, color: str) -> str:
        """Apply color to text"""
        color_code = self.COLORS.get(color, self.COLORS['reset'])
        return f"{color_code}{text}{self.COLORS['reset']}"
    
    def print_info(self, message: str):
        """Print an info message"""
        print(f"{self.colorize('ℹ', 'cyan')} {message}")
    
    def print_success(self, message: str):
        """Print a success message"""
        print(f"{self.colorize('✓', 'green')} {message}")
    
    def print_error(self, message: str):
        """Print an error message"""
        print(f"{self.colorize('✗', 'red')} {message}")
    
    def print_warning(self, message: str):
        """Print a warning message"""
        print(f"{self.colorize('⚠', 'yellow')} {message}")
    
    def print_separator(self):
        """Print a visual separator"""
        print(self.colorize("─" * 60, 'gray'))
    
    def display_message(self, user: str, message: str, is_outgoing: bool = False, is_mention: bool = False):
        """Display a chat message"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        if is_outgoing:
            # Outgoing messages (our own)
            user_color = 'bright_cyan'
            message_color = 'white'
            prefix = self.colorize("→", 'bright_cyan')
        else:
            # Incoming messages
            if is_mention:
                user_color = 'bright_yellow'
                message_color = 'bright_white'
                prefix = self.colorize("⚡", 'bright_yellow')
            else:
                user_color = 'bright_blue'
                message_color = 'white'
                prefix = self.colorize("←", 'bright_blue')
        
        # Format: [timestamp] prefix <username> message
        formatted_user = self.colorize(f"<{user}>", user_color)
        formatted_message = self.colorize(message, message_color)
        formatted_time = self.colorize(f"[{timestamp}]", 'gray')
        
        print(f"{formatted_time} {prefix} {formatted_user} {formatted_message}")
    
    def get_input(self) -> str:
        """Get user input"""
        try:
            return input(self.colorize(self.input_prompt, 'bright_cyan')).strip()
        except (EOFError, KeyboardInterrupt):
            return ""
    
    def prompt(self, message: str) -> str:
        """Prompt user for input"""
        return input(self.colorize(message, 'bright_cyan'))
    
    def cleanup(self):
        """Cleanup UI resources"""
        # Reset terminal colors
        sys.stdout.write(self.COLORS['reset'])
        sys.stdout.flush()

