# NTFY Chat

A fun, colorful CLI chat application that uses NTFY topics as chat rooms. Chat with others in real-time using the NTFY notification service!

## Features

- 🎨 **Beautiful Dark Mode UI** - Colorful terminal interface with dark mode styling
- 👤 **Persistent Usernames** - Your username is saved and persists across sessions
- 🏠 **Multiple Chat Rooms** - Join any NTFY topic as a chat room
- ⚡ **Real-time Messaging** - Instant message delivery using NTFY's real-time capabilities
- 🔔 **Mention Detection** - Get highlighted notifications when someone mentions you
- 🔐 **Optional Encryption** - Encrypt messages with a shared key for private conversations
- 🎯 **IRC-like Commands** - Familiar commands like `/join`, `/leave`, `/nick`, etc.
- ⚙️ **Configurable** - Use public ntfy.sh or your own NTFY server

## Installation

### Quick Install

Run the installer script:

```bash
chmod +x install.sh
./install.sh
```

The installer will:
- Check for Python 3.7+
- Install required dependencies
- Create a `ntfychat` command in `~/.local/bin`

**Note:** If `~/.local/bin` is not in your PATH, add this to your `~/.zshrc` or `~/.bashrc`:

```bash
export PATH="$HOME/.local/bin:$PATH"
```

Then reload your shell: `source ~/.zshrc`

### Manual Install

1. Install dependencies:
```bash
pip3 install -r requirements.txt
```

2. Make the script executable:
```bash
chmod +x ntfychat.py
```

3. Run directly:
```bash
python3 ntfychat.py
```

## Usage

### Starting the Application

```bash
ntfychat
```

On first run, you'll be prompted to enter a username. This will be saved for future sessions.

### Joining a Room

Join a chat room (NTFY topic) using:

```
/join general
```

Room names can contain alphanumeric characters, hyphens, and underscores.

### Sending Messages

Simply type your message and press Enter. No command prefix needed!

```
Hello everyone!
```

### Available Commands

- `/join <room>` - Join a chat room (NTFY topic)
- `/leave` - Leave the current room
- `/nick <username>` - Change your username
- `/whoami` - Show your current username and settings
- `/room` - Show the current room name
- `/users` - Show info about users (NTFY doesn't maintain user lists)
- `/server [url]` - Show or set the NTFY server URL (default: https://ntfy.sh)
- `/key [password]` - Set or remove encryption key (use `/key clear` to disable)
- `/help` - Show help message
- `/quit` or `/exit` - Exit the application

### Example Session

```
$ ntfychat
ℹ Welcome to NTFY Chat!
Enter your username: alice
✓ Username set to: alice
ℹ Logged in as: alice
ℹ Type /help for available commands
────────────────────────────────────────────────────────────
> /join general
✓ Joined room: general
ℹ Type your messages and press Enter. Use /help for commands.
────────────────────────────────────────────────────────────
[14:30:15] ← <bob> Hey everyone!
[14:30:20] → <alice> Hi bob!
[14:30:25] ← <bob> How are you alice?
[14:30:30] → <alice> Great, thanks!
> /quit
ℹ Goodbye!
```

## Configuration

Configuration is stored in `~/.ntfychat/config.json`. You can manually edit this file or use commands:

- Change username: `/nick newusername`
- Change server: `/server https://your-ntfy-server.com`
- Set encryption key: `/key <password>`
- Remove encryption: `/key clear`

## Encryption

NTFY Chat supports optional end-to-end encryption for private conversations:

- **Setting a Key**: Use `/key <password>` to enable encryption. All outbound messages will be encrypted.
- **Shared Keys**: All users in a room must use the same encryption key to communicate.
- **Mixed Mode**: If you have a key set but receive a plaintext message, you can still read it. If you receive an encrypted message without a key (or with the wrong key), it will appear as gibberish.
- **Changing Keys**: You can change or remove your encryption key at any time with `/key <new_password>` or `/key clear`.
- **Key Storage**: Encryption keys are stored in your config file (`~/.ntfychat/config.json`).

**Example:**
```
> /key secret123
✓ Encryption key set. Messages will now be encrypted.
ℹ Note: All users in the room need the same key to communicate.
> Hello!
[14:30:20] → <alice> Hello!  (encrypted)
```

## How It Works

- **NTFY Topics as Rooms**: Each chat room is an NTFY topic. Anyone subscribed to that topic receives messages.
- **Message Format**: Messages are sent as JSON with user and message fields, using NTFY tags for filtering.
- **Real-time Updates**: The app subscribes to NTFY topics using Server-Sent Events (SSE) for instant message delivery.
- **Username Persistence**: Your username is stored in the config file and used to identify your messages.

## Requirements

- Python 3.7 or higher
- Internet connection (for public ntfy.sh) or access to an NTFY server

## Dependencies

- `requests` - HTTP library for NTFY API calls
- `cryptography` - Encryption library for message encryption/decryption

## Troubleshooting

### "Command not found: ntfychat"

Make sure `~/.local/bin` is in your PATH. Add to your shell config:
```bash
export PATH="$HOME/.local/bin:$PATH"
```

### Connection Errors

- Check your internet connection
- Verify the NTFY server URL with `/server`
- Try a different room name
- Check if your firewall is blocking connections

### Messages Not Appearing

- Make sure you've joined a room with `/join <room>`
- Verify you're connected to the correct NTFY server
- Check that other users are using the same room name

## License

This project is open source. Feel free to modify and distribute as needed.

## Contributing

Contributions are welcome! Feel free to open issues or submit pull requests.

