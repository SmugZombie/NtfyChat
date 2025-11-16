#!/usr/bin/env python3
"""
NTFY Chat - A CLI chat application using NTFY topics as chat rooms
"""

import sys
import signal
import threading
from config import Config
from ntfy_client import NtfyClient
from ui import ChatUI
from commands import CommandHandler

class NtfyChat:
    def __init__(self):
        self.config = Config()
        self.ui = ChatUI()
        self.client = None
        self.command_handler = None
        self.running = True
        self.current_room = None
        
    def setup_signal_handlers(self):
        """Handle graceful shutdown on SIGINT/SIGTERM"""
        def signal_handler(sig, frame):
            self.quit()
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
    
    def initialize(self):
        """Initialize the chat application"""
        username = self.config.get_username()
        if not username:
            self.ui.print_info("Welcome to NTFY Chat!")
            username = self.ui.prompt("Enter your username: ").strip()
            if not username:
                self.ui.print_error("Username cannot be empty!")
                sys.exit(1)
            self.config.set_username(username)
            self.ui.print_success(f"Username set to: {username}")
        
        self.ui.print_info(f"Logged in as: {self.ui.colorize(username, 'cyan')}")
        self.ui.print_info("Type /help for available commands")
        self.ui.print_separator()
        
        # Initialize NTFY client
        server_url = self.config.get_server_url()
        encryption_key = self.config.get_encryption_key()
        self.client = NtfyClient(server_url, username, self.on_message, encryption_key)
        self.command_handler = CommandHandler(self.client, self.config, self.ui, self)
    
    def on_message(self, message_data):
        """Callback for incoming messages"""
        try:
            user = message_data.get('user', 'Unknown')
            message = message_data.get('message', '')
            is_outgoing = message_data.get('is_outgoing', False)
            
            # Don't display our own messages (they're already shown when sent)
            if not is_outgoing:
                self.ui.display_message(user, message, is_mention=self.is_mention(message))
        except Exception as e:
            self.ui.print_error(f"Error processing message: {e}")
    
    def is_mention(self, message):
        """Check if message mentions the current user"""
        username = self.config.get_username().lower()
        return username in message.lower() and len(username) > 0
    
    def join_room(self, room_name):
        """Join a chat room (NTFY topic)"""
        if self.current_room:
            self.client.unsubscribe(self.current_room)
        
        self.current_room = room_name
        self.client.subscribe(room_name)
        self.ui.print_success(f"Joined room: {self.ui.colorize(room_name, 'cyan')}")
        self.ui.print_info("Type your messages and press Enter. Use /help for commands.")
        self.ui.print_separator()
    
    def leave_room(self):
        """Leave the current room"""
        if self.current_room:
            self.client.unsubscribe(self.current_room)
            self.ui.print_info(f"Left room: {self.current_room}")
            self.current_room = None
        else:
            self.ui.print_error("Not in any room. Use /join <room> to join one.")
    
    def send_message(self, message):
        """Send a message to the current room"""
        if not self.current_room:
            self.ui.print_error("Not in any room. Use /join <room> to join one.")
            return
        
        if not message.strip():
            return
        
        self.client.publish(self.current_room, message)
        # Display our own message immediately
        username = self.config.get_username()
        self.ui.display_message(username, message, is_outgoing=True)
    
    def run(self):
        """Main application loop"""
        self.setup_signal_handlers()
        self.initialize()
        
        try:
            while self.running:
                try:
                    user_input = self.ui.get_input()
                    if not user_input:
                        continue
                    
                    # Handle commands
                    if user_input.startswith('/'):
                        self.command_handler.handle_command(user_input)
                    else:
                        # Send message
                        self.send_message(user_input)
                except EOFError:
                    break
                except KeyboardInterrupt:
                    break
        finally:
            self.quit()
    
    def quit(self):
        """Cleanup and exit"""
        self.running = False
        if self.client:
            if self.current_room:
                self.client.unsubscribe(self.current_room)
            self.client.close()
        self.ui.cleanup()
        self.ui.print_info("\nGoodbye!")
        sys.exit(0)

def main():
    app = NtfyChat()
    app.run()

if __name__ == "__main__":
    main()

