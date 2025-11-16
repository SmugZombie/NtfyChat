"""
NTFY client for subscribing to topics and publishing messages
"""

import json
import requests
import threading
from typing import Callable, Optional
from encryption import encrypt_message, decrypt_message

class NtfyClient:
    def __init__(self, server_url: str, username: str, message_callback: Callable, encryption_key: str = None):
        self.server_url = server_url.rstrip('/')
        self.username = username
        self.message_callback = message_callback
        self.subscriptions = {}  # topic -> (thread, stop_event)
        self.running = True
        self.encryption_key = encryption_key
        
    def subscribe(self, topic: str):
        """Subscribe to an NTFY topic"""
        if topic in self.subscriptions:
            return
        
        stop_event = threading.Event()
        
        def listen_to_topic():
            # Use the /json endpoint which returns one JSON object per line
            subscribe_url = f"{self.server_url}/{topic}/json"
            
            try:
                response = requests.get(subscribe_url, stream=True, timeout=None)
                response.raise_for_status()
                
                # Process JSON lines (one JSON object per line)
                for line in response.iter_lines(decode_unicode=True):
                    if not self.running or stop_event.is_set():
                        break
                    
                    if not line or not line.strip():
                        continue
                    
                    try:
                        # Each line is a JSON object from NTFY
                        ntfy_message = json.loads(line)
                        
                        # Check event type
                        event_type = ntfy_message.get('event')
                        if event_type == 'message':
                            # Extract the message content
                            # NTFY wraps our JSON in the 'message' field as a string
                            inner_message_str = ntfy_message.get('message', '')
                            
                            if inner_message_str:
                                try:
                                    # Parse our chat message format (JSON string)
                                    message_data = json.loads(inner_message_str)
                                    
                                    # Check if this is our own message
                                    message_user = message_data.get('user', '')
                                    is_outgoing = message_user == self.username
                                    
                                    # Try to decrypt the message if we have a key
                                    raw_message = message_data.get('message', '')
                                    decrypted_message = raw_message
                                    if self.encryption_key:
                                        decrypted_message = decrypt_message(raw_message, self.encryption_key)
                                    
                                    # Call callback with message data
                                    if self.message_callback and not stop_event.is_set():
                                        self.message_callback({
                                            'user': message_user,
                                            'message': decrypted_message,
                                            'is_outgoing': is_outgoing,
                                            'topic': topic
                                        })
                                except json.JSONDecodeError:
                                    # Inner message is not JSON, treat as plain text
                                    if not stop_event.is_set() and self.message_callback:
                                        self.message_callback({
                                            'user': 'Unknown',
                                            'message': inner_message_str,
                                            'is_outgoing': False,
                                            'topic': topic
                                        })
                        elif event_type == 'keepalive':
                            # Ignore keepalive messages
                            pass
                    except json.JSONDecodeError:
                        # Skip malformed JSON lines
                        pass
                    except Exception as e:
                        if not stop_event.is_set():
                            # Silently handle errors to avoid cluttering output
                            pass
            except requests.exceptions.RequestException as e:
                if self.running and not stop_event.is_set():
                    print(f"Error subscribing to {topic}: {e}")
            except Exception as e:
                if self.running and not stop_event.is_set():
                    print(f"Unexpected error in subscription: {e}")
        
        thread = threading.Thread(target=listen_to_topic, daemon=True)
        thread.start()
        self.subscriptions[topic] = (thread, stop_event)
    
    def unsubscribe(self, topic: str):
        """Unsubscribe from an NTFY topic"""
        if topic in self.subscriptions:
            _, stop_event = self.subscriptions[topic]
            stop_event.set()
            del self.subscriptions[topic]
    
    def publish(self, topic: str, message: str):
        """Publish a message to an NTFY topic"""
        publish_url = f"{self.server_url}/{topic}"
        
        # Encrypt the message if we have an encryption key
        message_to_send = message
        if self.encryption_key:
            message_to_send = encrypt_message(message, self.encryption_key)
        
        # Format message as JSON
        message_data = {
            'user': self.username,
            'message': message_to_send
        }
        
        headers = {
            'Content-Type': 'application/json',
            'X-Tags': 'chat,message',  # NTFY tags for filtering
        }
        
        try:
            response = requests.post(
                publish_url,
                data=json.dumps(message_data),
                headers=headers,
                timeout=10
            )
            response.raise_for_status()
        except requests.exceptions.RequestException as e:
            raise Exception(f"Failed to send message: {e}")
    
    def close(self):
        """Close all subscriptions"""
        self.running = False
        # Signal all stop events
        for topic, (_, stop_event) in list(self.subscriptions.items()):
            stop_event.set()
        self.subscriptions.clear()

