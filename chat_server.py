import socket
import threading

# Server configuration
SERVER_HOST = '0.0.0.0'
SERVER_PORT = 12345
separator_token = "<SEP>"

# Initialize list/set of all connected client's sockets
client_sockets = set()
# Create a TCP socket
s = socket.socket()
# Make the port reusable
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
# Bind the socket to the address we specified
s.bind((SERVER_HOST, SERVER_PORT))
# Listen for upcoming connections
s.listen(5)
print(f"[*] Listening as {SERVER_HOST}:{SERVER_PORT}")

def listen_for_client(cs):
    """
    Function to keep listening for a message from `cs` socket
    """
    while True:
        try:
            # Keep listening for a message from `cs` socket
            msg = cs.recv(1024).decode()
        except Exception as e:
            # If there's any exception, remove the client and break
            print(f"[!] Error: {e}")
            client_sockets.remove(cs)
            break
        else:
            # If we received a message, replace the separator token
            # with ": " for displaying, and print the message
            msg = msg.replace(separator_token, ": ")
            print(msg)
        # Broadcast the message to all other clients
        for client_socket in client_sockets:
            client_socket.send(msg.encode())

while True:
    # Accept any new connection
    client_socket, client_address = s.accept()
    print(f"[+] {client_address} connected.")
    # Add the new connected client to the set of connected clients
    client_sockets.add(client_socket)
    # Start a new thread to keep listening for messages from this client
    t = threading.Thread(target=listen_for_client, args=(client_socket,))
    # Make the thread a daemon thread
    t.daemon = True
    # Start the thread
    t.start()

# Close the server socket
for cs in client_sockets:
    cs.close()
s.close()
