#include <arpa/inet.h>
#include <err.h>
#include <netdb.h>
#include <netinet/in.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/time.h>
#include <sys/types.h>
#include <unistd.h>
#include <stdbool.h>

#define bailout(s) {perror(s); exit(1); }
#define timeinms(tv) ( (tv.tv_sec) * 1000.0 + (tv.tv_usec) / 1000.0 )

void print_address( const char *s, struct sockaddr *address, socklen_t addrlen ) {
    char addrbuffer[NI_MAXHOST];

    getnameinfo( address, addrlen, addrbuffer, NI_MAXHOST, 0, 0, NI_NUMERICHOST);
    printf("%s %s\n", s, addrbuffer);
}

struct Datagram {
	unsigned int size;
	char data[];
};

bool validate_message(char* data, unsigned int size) {
	for (unsigned int i = 0; i < size; i++) {
		if (data[i] != 'a') {
			return false;
		}
	}
	return true;
}

int main(int argc, char *argv[])
{
    int sock, s;
    struct sockaddr_in server;
    struct sockaddr_storage client;
    struct hostent *hp;
    unsigned int response;
	char buffer[1024 * 1024];

	if (argc > 2) {
		fprintf(stderr, "Usage: %s <port> \n", argv[0]);
		exit(1);
	}
	if (argc < 2) {
		printf("No port provided, using default port 8000\n");
		argv[1] = "8000";
	}

    /* Create socket. */
    sock = socket( AF_INET, SOCK_DGRAM, 0 );
    if (sock == -1)
        bailout("opening stream socket");

    server.sin_family = AF_INET;
    server.sin_port = htons(atoi(argv[1]));
    server.sin_addr.s_addr = INADDR_ANY;

    if ( (s=bind(sock, (struct sockaddr *)&server, sizeof(server))) < 0 ) {
		bailout("binding stream socket");
	}
	printf("Socket bound...\n");
fflush(stdout);
	while(1) {
		unsigned int response;
		char host[NI_MAXHOST], service[NI_MAXSERV];
		socklen_t client_len = sizeof(client);
		ssize_t bytes = recvfrom(sock, buffer, sizeof(buffer), 0, (struct sockaddr *)&client, &client_len);
		if (bytes < 0) {
			fprintf(stderr, "Failed to receive message\n");
			continue;
		}
		s = getnameinfo((struct sockaddr *)&client, client_len, host, NI_MAXHOST, service, NI_MAXSERV, NI_NUMERICSERV);
		if (s == 0) {
			printf("Received %ld bytes from %s:%s\n", bytes, host, service);
		} else {
			fprintf(stderr, "getnameinfo: %s\n", gai_strerror(s));
			continue;
		}

		struct Datagram* message = (struct Datagram*)buffer;

		if ( bytes != ntohl(message->size) ) {
			fprintf(stderr, "Received message size does not match datagram size\n");
			response = htonl(0);
		} else if (!validate_message(message->data, ntohl(message->size) - 4)) {
			fprintf(stderr, "Received message is not valid\n");
			response = htonl(0);
		} else {
			response = htonl(ntohl(message->size));
		}

		printf("Sending response: %u\n", ntohl(response));
		if(sendto(sock, &response, sizeof(response), 0, (struct sockaddr *)&client, client_len) < 0) {
			fprintf(stderr, "Failed to send response\n");
			continue;
		}
		fflush(stdout);
	}
    close(sock);
    exit(0);
}
