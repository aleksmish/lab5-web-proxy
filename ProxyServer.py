from socket import *
import sys

if len(sys.argv) <= 1:
    print('Usage : "python ProxyServer.py server_ip"\n[server_ip : It is the IP Address Of Proxy Server')
    sys.exit(2)
# Create a server socket, bind it to a port and start listening
tcpSerSock = socket(AF_INET, SOCK_STREAM)
tcpSerSock.bind((sys.argv[1], 4567))
tcpSerSock.listen(10)

while True:
    # Start receiving data from the client
    print('Ready to serve...')
    tcpCliSock, addr = tcpSerSock.accept()
    print('Received a connection from:', addr)
    message = tcpCliSock.recv(1024).decode()
    print(message)
    # Extract the filename from the given message
    filename = message.split()[1].partition("//")[2].replace("/", "_")
    print(filename)
    fileExist = "false"
    try:
        # Check whether the file exists in the cache
        f = open(filename, "r")
        outputdata = f.read()
        f.close()
        fileExist = "true"
        # ProxyServer finds a cache hit and generates a response message
        tcpCliSock.send("HTTP/1.0 200 OK\r\n".encode())
        tcpCliSock.send("Content-Type:text/html\r\n".encode())
        tcpCliSock.send(("Content-length:%d\r\n\r\n" % len(outputdata)).encode())
        for i in range(len(outputdata)):
            tcpCliSock.send(outputdata[i].encode())
        tcpCliSock.close()
        print('Read from cache')
    # Error handling for file not found in cache
    except IOError:
        if fileExist == "false":
            # Create a socket on the proxyserver
            c = socket(AF_INET, SOCK_STREAM)
            try:
                # Connect the socket to port 80
                host = message.split()[1].partition("//")[2].partition("/")[0]
                file = '/' + message.split()[1].partition("//")[2].partition("/")[2]
                port = 80
                c.connect((host, port))
                raw = "GET ".encode() + file.encode() + " HTTP/1.1\r\nHost: ".encode() + host.encode() + "\r\n\r\n".encode()
                c.sendall(raw)

                buff = c.recv(1024)
                c.close()
                tcpCliSock.send(buff)
                tcpCliSock.close()
                save_file = buff.split(b'\r\n\r\n')[1]

                tmpFile = open("./" + filename, "w")
                tmpFile.write(save_file.decode())
                tmpFile.close()
            except:
                print("Illegal request")
        else:
            # HTTP response message for file not found
            print("Network Error")
    # Close the client and the server sockets
    tcpCliSock.close()
tcpSerSock.close()
