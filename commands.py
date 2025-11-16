"""
Command handler for IRC-like commands
"""

import sys
from typing import Optional

class CommandHandler:
    def __init__(self, client, config, ui, app):
        self.client = client
        self.config = config
        self.ui = ui
        self.app = app
        self.commands = {
            'help': self.cmd_help,
            'join': self.cmd_join,
            'leave': self.cmd_leave,
            'nick': self.cmd_nick,
            'users': self.cmd_users,
            'quit': self.cmd_quit,
            'exit': self.cmd_quit,
            'server': self.cmd_server,
            'room': self.cmd_room,
            'whoami': self.cmd_whoami,
            'key': self.cmd_key,
            'encrypt': self.cmd_key,  # Alias
        }
    
    def handle_command(self, command_string: str):
        """Handle a command string"""
        parts = command_string[1:].split(None, 1)  # Remove leading '/'
        if not parts:
            self.ui.print_error("Invalid command")
            return
        
        cmd = parts[0].lower()
        args = parts[1] if len(parts) > 1 else ""
        
        if cmd in self.commands:
            try:
                self.commands[cmd](args)
            except Exception as e:
                self.ui.print_error(f"Error executing command: {e}")
        else:
            self.ui.print_error(f"Unknown command: {cmd}. Type /help for available commands.")
    
    def cmd_help(self, args: str):
        """Show help message"""
        help_text = f"""
{self.ui.colorize('Available Commands:', 'bright_cyan')}

{self.ui.colorize('/join <room>', 'bright_white')}     - Join a chat room (NTFY topic)
{self.ui.colorize('/leave', 'bright_white')}            - Leave the current room
{self.ui.colorize('/nick <username>', 'bright_white')}  - Change your username
{self.ui.colorize('/whoami', 'bright_white')}          - Show your current username
{self.ui.colorize('/room', 'bright_white')}            - Show current room name
{self.ui.colorize('/users', 'bright_white')}          - List users (if supported)
{self.ui.colorize('/server [url]', 'bright_white')}   - Show or set NTFY server URL
{self.ui.colorize('/key [password]', 'bright_white')} - Set or remove encryption key
{self.ui.colorize('/help', 'bright_white')}            - Show this help message
{self.ui.colorize('/quit', 'bright_white')}            - Exit the application
{self.ui.colorize('/exit', 'bright_white')}            - Exit the application (alias)

{self.ui.colorize('Tips:', 'bright_yellow')}
- Room names are NTFY topics (alphanumeric, hyphens, underscores)
- Messages mentioning your username will be highlighted
- Type messages directly to send (no command prefix needed)
"""
        print(help_text)
    
    def cmd_join(self, args: str):
        """Join a room"""
        if not args or not args.strip():
            self.ui.print_error("Usage: /join <room>")
            return
        
        room = args.strip()
        # Validate room name (NTFY topic names are alphanumeric, hyphens, underscores)
        if not all(c.isalnum() or c in '-_' for c in room):
            self.ui.print_error("Invalid room name. Use alphanumeric characters, hyphens, or underscores.")
            return
        
        self.app.join_room(room)
    
    def cmd_leave(self, args: str):
        """Leave current room"""
        self.app.leave_room()
    
    def cmd_nick(self, args: str):
        """Change username"""
        if not args or not args.strip():
            self.ui.print_error("Usage: /nick <username>")
            return
        
        new_username = args.strip()
        try:
            old_username = self.config.get_username()
            self.config.set_username(new_username)
            self.client.username = new_username
            self.ui.print_success(f"Username changed from {self.ui.colorize(old_username, 'cyan')} to {self.ui.colorize(new_username, 'cyan')}")
        except ValueError as e:
            self.ui.print_error(str(e))
    
    def cmd_whoami(self, args: str):
        """Show current username"""
        username = self.config.get_username()
        server_url = self.config.get_server_url()
        room = self.app.current_room or "None"
        encryption_key = self.config.get_encryption_key()
        key_status = self.ui.colorize("Set", 'green') if encryption_key else self.ui.colorize("Not set", 'yellow')
        
        info = f"""
{self.ui.colorize('User Information:', 'bright_cyan')}
  Username: {self.ui.colorize(username, 'bright_white')}
  Server:   {self.ui.colorize(server_url, 'bright_white')}
  Room:     {self.ui.colorize(room, 'bright_white')}
  Encryption: {key_status}
"""
        print(info)
    
    def cmd_room(self, args: str):
        """Show current room"""
        if self.app.current_room:
            self.ui.print_info(f"Current room: {self.ui.colorize(self.app.current_room, 'cyan')}")
        else:
            self.ui.print_info("Not in any room. Use /join <room> to join one.")
    
    def cmd_users(self, args: str):
        """List users (placeholder - NTFY doesn't have built-in user lists)"""
        self.ui.print_info("NTFY topics don't maintain user lists.")
        self.ui.print_info("All users in the room will appear when they send messages.")
    
    def cmd_server(self, args: str):
        """Show or set NTFY server URL"""
        if args and args.strip():
            # Set server URL
            new_url = args.strip()
            try:
                old_url = self.config.get_server_url()
                self.config.set_server_url(new_url)
                self.client.server_url = new_url.rstrip('/')
                self.ui.print_success(f"Server URL changed from {self.ui.colorize(old_url, 'cyan')} to {self.ui.colorize(new_url, 'cyan')}")
                self.ui.print_warning("You may need to reconnect to your current room.")
            except Exception as e:
                self.ui.print_error(f"Failed to set server URL: {e}")
        else:
            # Show current server URL
            server_url = self.config.get_server_url()
            self.ui.print_info(f"NTFY Server: {self.ui.colorize(server_url, 'cyan')}")
    
    def cmd_key(self, args: str):
        """Set or remove encryption key"""
        if args and args.strip():
            new_key = args.strip()
            # Allow "clear" to remove encryption
            if new_key.lower() == 'clear':
                try:
                    self.config.set_encryption_key('')
                    self.client.encryption_key = None
                    self.ui.print_success("Encryption disabled. Messages will be sent in plain text.")
                except Exception as e:
                    self.ui.print_error(f"Failed to remove encryption key: {e}")
            else:
                # Set encryption key
                try:
                    old_key = self.config.get_encryption_key()
                    self.config.set_encryption_key(new_key)
                    self.client.encryption_key = new_key
                    if old_key:
                        self.ui.print_success(f"Encryption key updated. Messages will now be encrypted.")
                    else:
                        self.ui.print_success(f"Encryption key set. Messages will now be encrypted.")
                    self.ui.print_info("Note: All users in the room need the same key to communicate.")
                except Exception as e:
                    self.ui.print_error(f"Failed to set encryption key: {e}")
        else:
            # Show current encryption status
            encryption_key = self.config.get_encryption_key()
            if encryption_key:
                self.ui.print_info(f"Encryption: {self.ui.colorize('Enabled', 'green')}")
                self.ui.print_info("Use '/key clear' to disable encryption")
            else:
                self.ui.print_info(f"Encryption: {self.ui.colorize('Disabled', 'yellow')}")
                self.ui.print_info("Use '/key <password>' to enable encryption")
    
    def cmd_quit(self, args: str):
        """Quit the application"""
        self.app.quit()

